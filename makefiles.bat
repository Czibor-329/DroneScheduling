@echo off
setlocal
set "TEMPLATE_DIR=%~dp0template"
set "TEXINPUTS=%TEMPLATE_DIR%//;%TEXINPUTS%"
set "BIBINPUTS=%TEMPLATE_DIR%;%BIBINPUTS%"
set "BSTINPUTS=%TEMPLATE_DIR%;%BSTINPUTS%"
cd /d "%~dp0src"
set "AUX_DIR=..\build"
set "OUTPUT_DIR=..\output"
set "JOBNAME=flood_solution"
set "BUILD_EXIT=0"
if not exist "%AUX_DIR%" mkdir "%AUX_DIR%"
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"
if /I "%~1"=="--version" goto select_version
if not "%~1"=="" goto custom
goto build

:select_version
if "%~2"=="" goto usage
if not "%~3"=="" goto usage
set "JOBNAME=main_v%~2"
set "VERSION_FILE=%OUTPUT_DIR%\%JOBNAME%.pdf"
if exist "%VERSION_FILE%" goto version_exists

:build
latexmk -xelatex -jobname="%JOBNAME%" -emulate-aux-dir -auxdir="%AUX_DIR%" -outdir="%OUTPUT_DIR%" -interaction=nonstopmode -halt-on-error -file-line-error main.tex
if errorlevel 1 goto failed
goto cleanup
:custom
latexmk -xelatex -emulate-aux-dir -auxdir="%AUX_DIR%" -outdir="%OUTPUT_DIR%" -interaction=nonstopmode -halt-on-error -file-line-error %*
set "BUILD_EXIT=%errorlevel%"
goto cleanup
:failed
set "BUILD_EXIT=%errorlevel%"
goto cleanup

:usage
echo Usage: makefiles.bat --version 1.1
set "BUILD_EXIT=2"
goto cleanup

:version_exists
echo Versioned PDF already exists: %VERSION_FILE%
set "BUILD_EXIT=2"

:cleanup
exit /b %BUILD_EXIT%
