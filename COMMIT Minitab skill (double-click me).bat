@echo off
REM ============================================================================
REM  Commit the Minitab capture skill update from the 2026-08-22 session.
REM  Double-click me.
REM
REM  The message is in _commit_msg_minitab_skill.txt beside this file.
REM ============================================================================
setlocal
cd /d "%~dp0"
if not exist ".git" (
  echo   *** No .git here: & cd & pause & exit /b 1
)

REM  CLEAR A STALE LOCK. An assistant "git add" from a Linux sandbox died
REM  partway ("unable to unlink .git/objects/../tmp_obj_.."), leaving
REM  .git\index.lock behind. While it exists EVERY git add and commit fails
REM  with "Another git process seems to be running". Safe to delete when no
REM  git process is actually running.
if exist ".git\index.lock" (
  echo   Removing a stale .git\index.lock...
  del /q ".git\index.lock"
)
for /d %%D in (".git\objects\*") do (
  if exist "%%D\tmp_obj_*" del /q "%%D\tmp_obj_*" >nul 2>&1
)

git add "plugins/hawkes-skills/skills/hawkes-tech-capture-minitab/SKILL.md"
git add "plugins/hawkes-skills/.claude-plugin/plugin.json"
git add "_commit_msg_minitab_skill.txt"
git add "COMMIT Minitab skill (double-click me).bat"

echo.
echo   Staged:
git --no-pager diff --cached --name-only
echo.

git --no-pager diff --cached --quiet
if %ERRORLEVEL%==0 (
  echo   *** Nothing staged -- already committed?
  pause & exit /b 1
)

git commit -F "_commit_msg_minitab_skill.txt"

echo.
echo ============================================================================
git --no-pager log --oneline -1
echo ============================================================================
echo.
pause
