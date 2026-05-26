#!/bin/bash
# Bridge: run Windows Python from WSL, connected to Intan RHX TCP
WIN_PYTHON="C:\\Users\\JasonGao\\AppData\\Local\\Programs\\Python\\Python312\\python.exe"
cmd.exe /c "cd /d C:\\Users\\JasonGao && $WIN_PYTHON $*"
