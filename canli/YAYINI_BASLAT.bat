@echo off
chcp 65001 >nul
title Iller Savasi Canli Yayin
cd /d "%~dp0"
set PYTHONUTF8=1
where py >nul 2>nul && (py yayin.py & goto son)
where python >nul 2>nul && (python yayin.py & goto son)
echo Python bulunamadi. Claude'a soyle.
pause
:son
