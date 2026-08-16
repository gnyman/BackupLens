SHELL := /bin/bash
PYTHON ?= python3
BUILD_VENV := .build-venv
BUILD_PYTHON := $(BUILD_VENV)/bin/python

.PHONY: help bootstrap check app package clean

help:
	@echo "BackupLens macOS packaging"
	@echo "  make package    Build BackupLens.app and a native-architecture ZIP"
	@echo "  make app        Build BackupLens.app only"
	@echo "  make check      Validate the macOS build prerequisites"
	@echo "  make clean      Remove generated build output"

bootstrap:
	@command -v uv >/dev/null || { echo "error: uv is required (brew install uv)"; exit 1; }
	@if [[ ! -x "$(BUILD_PYTHON)" ]]; then \
		uv venv --python "$(PYTHON)" "$(BUILD_VENV)"; \
	fi
	@uv pip install --python "$(BUILD_PYTHON)" -r requirements-build.txt

check: bootstrap
	@"$(BUILD_PYTHON)" scripts/check_macos_build.py

app: check
	@BUILD_PYTHON="$(BUILD_PYTHON)" scripts/build_macos.sh app

package: check
	@BUILD_PYTHON="$(BUILD_PYTHON)" scripts/build_macos.sh package

clean:
	@rm -rf build dist .build-venv
