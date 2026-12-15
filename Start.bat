@echo off
rem ============================================================
rem  Start.bat - startet die LF8 Skript-Zentrale (gui\gui_start.py)
rem  Doppelklick genuegt. Fehlt psutil, wird es installiert.
rem ============================================================
title LF8 Skript-Zentrale
cd /d "%~dp0"

rem --- Python suchen: zuerst den Launcher "py", sonst "python" ---
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo Python wurde nicht gefunden. Bitte von https://www.python.org installieren.
    pause
    exit /b 1
)

rem --- psutil pruefen und bei Bedarf installieren ---
%PY% -c "import psutil" >nul 2>nul
if errorlevel 1 (
    echo psutil fehlt und wird jetzt installiert ...
    %PY% -m pip install --user psutil
    if errorlevel 1 (
        echo Installation von psutil fehlgeschlagen.
        pause
        exit /b 1
    )
)

rem --- tkinter pruefen (gehoert normalerweise zu Python dazu) ---
%PY% -c "import tkinter" >nul 2>nul
if errorlevel 1 (
    echo tkinter fehlt. Python neu installieren und "tcl/tk and IDLE" anhaken.
    pause
    exit /b 1
)

rem --- GUI ohne Konsolenfenster starten (pyw), sonst mit python ---
where pyw >nul 2>nul
if errorlevel 1 (
    %PY% gui\gui_start.py
) else (
    start "" pyw -3 gui\gui_start.py
)
exit /b 0
