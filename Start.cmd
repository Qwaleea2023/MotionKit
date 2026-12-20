@echo off
setlocal DisableDelayedExpansion
set "MK_DIR=%~dp0"
set "MK_CLIP=%~1"
if defined RGBMOCAP_HOME if exist "%RGBMOCAP_HOME%\runtime\python.exe" goto launch
for %%G in ("%~dp0..\RGBMoCap" "%~dp0..\toyxyz_RGBMocap" "%~dp0RGBMoCap" "%~dp0..") do if exist "%%~fG\cli_boot.py" if exist "%%~fG\runtime\python.exe" set "RGBMOCAP_HOME=%%~fG"
if defined RGBMOCAP_HOME if exist "%RGBMOCAP_HOME%\runtime\python.exe" goto launch
powershell.exe -NoProfile -STA -Command "Add-Type -AssemblyName System.Windows.Forms; $f=New-Object System.Windows.Forms.OpenFileDialog; $f.Title='MotionKit - Select RGBMoCap.cmd from your installation'; $f.Filter='RGB MoCap launcher|RGBMoCap.cmd'; if($f.ShowDialog() -ne 'OK'){exit 0}; $env:RGBMOCAP_HOME=Split-Path -LiteralPath $f.FileName; $py=Join-Path $env:RGBMOCAP_HOME 'runtime\python.exe'; if(!(Test-Path -LiteralPath $py)){Write-Host 'Please run install.cmd in the RGB MoCap folder.';exit 1}; & $py -I -X utf8 -B (Join-Path $env:MK_DIR 'window.py') $env:MK_CLIP; exit $LASTEXITCODE"
if errorlevel 1 goto failed
exit /b 0
:launch
"%RGBMOCAP_HOME%\runtime\python.exe" -I -X utf8 -B "%MK_DIR%window.py" "%MK_CLIP%"
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check README.md for installation steps.
pause
exit /b 1
