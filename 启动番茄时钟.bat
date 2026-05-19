@echo off
chcp 65001 >nul
title 番茄时钟
py "%~dp0main.py"
if errorlevel 1 (
    python "%~dp0main.py"
)
if errorlevel 1 (
    echo.
    echo 未找到 Python，请先安装 Python：https://www.python.org/downloads/
    pause
)
