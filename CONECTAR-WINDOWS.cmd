@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PYTHONUTF8=1"
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYLAUNCHER_ALWAYS_INSTALL="
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
set "selected="
set "rc=1"
pushd "%~dp0" || exit /b 1
if defined PYTHON_EXECUTABLE goto explicit

rem Use installed paths from the inventory. Never request a runtime by tag.
for /f "tokens=1,*" %%I in ('py.exe -0p 2^>^&1') do if not defined selected (
    set "candidate=%%J"
    call :probe
)
if defined selected goto start

rem Search PATH only. Skip Store aliases so probing cannot open an installer.
for %%N in (python3.12.exe python.exe python3.exe) do if not defined selected (
    for /f "delims=" %%P in ('where.exe $PATH:%%N 2^>nul') do if not defined selected (
        set "candidate=%%P"
        call :probe
    )
)
if defined selected goto start
goto missing

:explicit
set "candidate=%PYTHON_EXECUTABLE%"
call :probe
if defined selected goto start
echo PYTHON_EXECUTABLE no apunta a un Python 3.12 utilizable. 1>&2

:missing
echo Se necesita Python 3.12 con pip y venv. No se instalo Python. 1>&2
echo Consulta las rutas con py -0p o instala Python 3.12 desde python.org. 1>&2
echo En cmd, define la ruta completa con set "PYTHON_EXECUTABLE=RUTA_COMPLETA_A_PYTHON.EXE" 1>&2
echo Vuelve a ejecutar este archivo en esa ventana. Consulta WINDOWS.md. 1>&2
set "rc=2"
goto finish

:probe
if not defined candidate exit /b 0
set "candidate=%candidate:"=%"
if "%candidate:~0,1%"=="*" set "candidate=%candidate:~1%"
for /f "tokens=*" %%P in ("%candidate%") do set "candidate=%%P"
if "%candidate:~-2%"==" *" set "candidate=%candidate:~0,-2%"
if /i not "%candidate:~-4%"==".exe" exit /b 0
if not "%candidate:~1,2%"==":\" exit /b 0
if /i not "%candidate:\WindowsApps\=%"=="%candidate%" exit /b 0
if not exist "%candidate%" exit /b 0
"%candidate%" -I -S -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else 1)" >nul 2>&1
if "%errorlevel%"=="0" set "selected=%candidate%"
exit /b 0

:start
"%selected%" "INICIAR.py" --conector %*
set "rc=%errorlevel%"

:finish
popd
if not "%rc%"=="0" if "%~1"=="" pause
exit /b %rc%
