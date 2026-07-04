#!/usr/bin/env bash
# Bridge: run Windows Python from WSL, connected to Intan RHX TCP.
set -euo pipefail

WIN_PYTHON="${WIN_PYTHON:-python}"
WIN_WORKDIR="${WIN_WORKDIR:-%CD%}"

cmd.exe /c "cd /d ${WIN_WORKDIR} && ${WIN_PYTHON} $*"
