.PHONY: check test dry-run run-smoke archive

PYTHON ?= python3
PYTEST ?= pytest

check:
	$(PYTHON) tests/check_repo.py

test:
	$(PYTEST) -q

dry-run:
	$(PYTHON) experiments/run_eval.py run --suite smoke --runtime local --out work/runs/dry.json --dry-run
	$(PYTHON) experiments/run_eval.py run --suite smoke --runtime slurm --out work/runs/dry_slurm.json --dry-run

run-smoke:
	$(PYTHON) experiments/run_eval.py run --suite smoke --runtime local --out work/runs/smoke.json

archive:
	@if [ -z "$(SRC)" ] || [ -z "$(REASON)" ]; then \
		echo 'Usage: make archive SRC=<path> REASON=<slug>' >&2; \
		exit 2; \
	fi
	$(PYTHON) tests/check_repo.py archive "$(SRC)" --reason "$(REASON)"
