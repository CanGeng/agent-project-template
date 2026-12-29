#!/usr/bin/env python3
"""Automated repository governance auditor and safe archive helper.

Subcommands:
  audit (default)               Validate DAG, stdlib-only core, 10+10 density, line caps,
                                naming rules, /tmp writes, .env absence, and --dry-run flags.
  archive <path> --reason <str> Safely move an obsolete file/dir into work/archive/.
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import os
import re
import shutil
import sys
import tomllib
from pathlib import Path
from typing import Any

STDLIB_NAMES = set(getattr(sys, "stdlib_module_names", ())) | {"__future__"}
TMP_PATH_RE = re.compile(r"(?:^|\s)/tmp(?:/|\b)")


def load_audit_config(repo_root: Path) -> dict[str, Any]:
    pyproject = repo_root / "pyproject.toml"
    if not pyproject.exists():
        raise FileNotFoundError(f"Missing pyproject.toml in {repo_root}")
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    cfg = data.get("tool", {}).get("repo_audit", {})
    if not isinstance(cfg, dict):
        raise ValueError("[tool.repo_audit] must be a TOML table")
    return cfg


def _module_name_for_file(repo_root: Path, py_file: Path) -> str:
    rel = py_file.relative_to(repo_root)
    parts = list(rel.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _package_parts_for_file(repo_root: Path, py_file: Path) -> list[str]:
    rel = py_file.relative_to(repo_root)
    parts = list(rel.with_suffix("").parts)
    return parts[:-1]


def _resolve_import_targets(
    node: ast.AST,
    pkg_parts: list[str],
) -> list[str]:
    targets: list[str] = []
    if isinstance(node, ast.Import):
        for alias in node.names:
            targets.append(alias.name)
    elif isinstance(node, ast.ImportFrom):
        if node.level and node.level > 0:
            up = node.level - 1
            base = pkg_parts[: len(pkg_parts) - up] if up <= len(pkg_parts) else []
            if node.module:
                targets.append(".".join(base + node.module.split(".")))
            else:
                for alias in node.names:
                    targets.append(".".join(base + [alias.name]))
        elif node.module:
            targets.append(node.module)
    return [t for t in targets if t]


def _match_layer(module_name: str, layers: list[str]) -> str | None:
    best: str | None = None
    for layer in layers:
        if module_name == layer or module_name.startswith(layer + "."):
            if best is None or len(layer) > len(best):
                best = layer
    return best


def _collect_docstring_node_ids(tree: ast.AST) -> set[int]:
    doc_ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and isinstance(node.body[0], ast.Expr):
                val = node.body[0].value
                if isinstance(val, ast.Constant) and isinstance(val.value, str):
                    doc_ids.add(id(val))
    return doc_ids


def _iter_repo_files(repo_root: Path, ignore_dirs: set[str], ignore_files: set[str]):
    for root, dirs, files in os.walk(repo_root):
        dirs[:] = sorted(d for d in dirs if d not in ignore_dirs)
        cur = Path(root)
        visible_files = sorted(f for f in files if f not in ignore_files)
        yield cur, dirs, visible_files


def audit_repo(repo_root: Path) -> list[str]:
    """Return a list of governance violation strings (empty list means clean)."""
    repo_root = repo_root.resolve()
    cfg = load_audit_config(repo_root)
    violations: list[str] = []

    max_lines = int(cfg.get("max_file_lines", 800))
    max_files = int(cfg.get("max_files_per_dir", 10))
    max_subdirs = int(cfg.get("max_subdirs_per_dir", 10))
    ignore_dirs = set(cfg.get("ignore_dirs", []))
    ignore_files = set(cfg.get("ignore_files", []))
    generated_files = {p.replace("\\", "/") for p in cfg.get("generated_files", [])}
    dag: dict[str, list[str]] = {k: list(v) for k, v in (cfg.get("dag") or {}).items()}
    stdlib_only_layers = set(cfg.get("stdlib_only_layers", []))
    require_dry_run_dir = cfg.get("require_dry_run_dir", "experiments")
    forbid_tmp_dirs = list(cfg.get("forbid_tmp_write_dirs", ["src", "experiments"]))
    forbidden_res = [re.compile(p) for p in cfg.get("forbidden_name_patterns", [])]
    layers = sorted(dag.keys())

    # 1. Forbid .env at repository root
    if (repo_root / ".env").exists():
        violations.append("[SECRET] .env file exists at repo root; remove or move outside repo.")

    # 2. Walk directories for 10+10 density, forbidden names, and collect Python files
    py_files: list[Path] = []
    for cur, dirs, files in _iter_repo_files(repo_root, ignore_dirs, ignore_files):
        rel_dir = cur.relative_to(repo_root).as_posix()
        if len(dirs) > max_subdirs:
            violations.append(
                f"[DENSITY] {rel_dir}: {len(dirs)} subdirs exceeds limit {max_subdirs} ({dirs})"
            )
        if len(files) > max_files:
            violations.append(
                f"[DENSITY] {rel_dir}: {len(files)} files exceeds limit {max_files} ({files})"
            )
        for name in files:
            for pat in forbidden_res:
                if pat.search(name):
                    rel_f = (cur / name).relative_to(repo_root).as_posix()
                    violations.append(f"[NAMING] {rel_f}: matches forbidden pattern {pat.pattern!r}")
                    break
            if name.endswith(".py"):
                py_files.append(cur / name)

    # 3. Inspect Python files for line cap, AST DAG, stdlib-only core, /tmp literals, and --dry-run
    for py_file in py_files:
        rel_path = py_file.relative_to(repo_root).as_posix()
        if rel_path in generated_files:
            continue

        source = py_file.read_text(encoding="utf-8")
        lines = source.splitlines()
        if len(lines) > max_lines:
            violations.append(f"[LINES] {rel_path}: {len(lines)} lines exceeds limit {max_lines}")

        try:
            tree = ast.parse(source, filename=rel_path)
        except SyntaxError as exc:
            violations.append(f"[SYNTAX] {rel_path}:{exc.lineno}: {exc.msg}")
            continue

        # DAG and stdlib-only checks
        mod_name = _module_name_for_file(repo_root, py_file)
        pkg_parts = _package_parts_for_file(repo_root, py_file)
        src_layer = _match_layer(mod_name, layers)
        if src_layer is not None:
            allowed_layers = set(dag[src_layer])
            for node in ast.walk(tree):
                if not isinstance(node, (ast.Import, ast.ImportFrom)):
                    continue
                for target in _resolve_import_targets(node, pkg_parts):
                    top = target.split(".")[0]
                    tgt_layer = _match_layer(target, layers)
                    if src_layer in stdlib_only_layers:
                        if tgt_layer == src_layer:
                            continue
                        if top not in STDLIB_NAMES:
                            violations.append(
                                f"[STDLIB] {rel_path}:{node.lineno}: layer {src_layer!r} "
                                f"imports non-stdlib module {target!r}"
                            )
                    if tgt_layer is not None and tgt_layer not in allowed_layers:
                        violations.append(
                            f"[DAG] {rel_path}:{node.lineno}: {src_layer!r} -> {tgt_layer!r} "
                            f"forbidden ({target!r})"
                        )

        # Hardcoded /tmp path literal check (outside docstrings unless '# allow-tmp')
        if any(rel_path == d or rel_path.startswith(d + "/") for d in forbid_tmp_dirs):
            doc_ids = _collect_docstring_node_ids(tree)
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    if id(node) in doc_ids:
                        continue
                    lineno = getattr(node, "lineno", 1)
                    line_txt = lines[lineno - 1] if 1 <= lineno <= len(lines) else ""
                    if "# allow-tmp" in line_txt:
                        continue
                    if TMP_PATH_RE.search(node.value):
                        violations.append(
                            f"[TMP] {rel_path}:{lineno}: hardcoded /tmp path {node.value!r}"
                        )

        # Mandatory --dry-run in composition root scripts
        if (
            require_dry_run_dir
            and rel_path.startswith(require_dry_run_dir.rstrip("/") + "/")
            and py_file.name != "__init__.py"
            and rel_path.count("/") == require_dry_run_dir.rstrip("/").count("/") + 1
        ):
            if "--dry-run" not in source:
                violations.append(
                    f"[DRY-RUN] {rel_path}: entrypoint script must support '--dry-run'"
                )

    return violations


def archive_path(repo_root: Path, src_arg: str, reason: str) -> Path:
    repo_root = repo_root.resolve()
    src = Path(src_arg)
    if not src.is_absolute():
        src = repo_root / src
    src = src.resolve()
    if not src.exists():
        raise FileNotFoundError(f"Source path does not exist: {src}")

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", reason.strip()).strip("_") or "cleanup"
    stamp = dt.date.today().isoformat()
    dest_dir = repo_root / "work" / "archive" / f"{stamp}_{slug}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if dest.exists():
        raise FileExistsError(f"Archive target already exists: {dest}")
    shutil.move(str(src), str(dest))
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd")

    p_audit = sub.add_parser("audit", help="Run repository governance audit.")
    p_audit.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])

    p_arch = sub.add_parser("archive", help="Move an obsolete file/dir to work/archive/.")
    p_arch.add_argument("src", help="Path to archive (relative to repo root or absolute).")
    p_arch.add_argument("--reason", required=True, help="Short slug describing why it is archived.")
    p_arch.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])

    args = parser.parse_args(argv)
    cmd = args.cmd or "audit"
    root = getattr(args, "root", Path(__file__).resolve().parents[1])

    if cmd == "archive":
        dest = archive_path(root, args.src, args.reason)
        print(f"Archived to {dest}")
        return 0

    violations = audit_repo(root)
    if violations:
        print(f"Repo audit FAILED ({len(violations)} violation(s)):", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        return 1
    print("Repo audit PASSED (0 violations).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
