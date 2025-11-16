@echo off
setlocal
REM Prefer the Python launcher if available
where py >nul 2>nul
if %ERRORLEVEL%==0 (
	py -3 "%~dp0start_backend.py" %*
) else (
	python "%~dp0start_backend.py" %*
)
endlocal