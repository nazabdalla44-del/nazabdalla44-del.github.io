@echo off
title Naz portfolio upload (code sign-in)
cd /d "%~dp0"
set GIT="C:\Program Files\Git\cmd\git.exe"
set GCM_INTERACTIVE=always
echo Uploading Naz's portfolio to GitHub...
echo.
%GIT% add -A
%GIT% -c user.name="Naz Diyari" -c user.email=nazabdalla44-del@users.noreply.github.com commit -m "Update portfolio from laptop" >nul 2>&1
%GIT% -c credential.gitHubAuthModes=device -c credential.guiPrompt=false push origin HEAD:main
if %errorlevel%==0 (
  echo PUSHED OK> publish-log2.txt
  echo.
  echo ===== PUSHED OK - you can close this window =====
) else (
  echo FAILED %errorlevel%> publish-log2.txt
  echo.
  echo ===== FAILED =====
)
pause
