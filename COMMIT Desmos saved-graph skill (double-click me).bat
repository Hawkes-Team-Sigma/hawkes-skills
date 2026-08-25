@echo off
REM ============================================================================
REM  Commit the Desmos + Other Technologies skill updates from the ch2
REM  saved-graph session (2026-08-25). Double-click me.
REM
REM  The message is in _commit_msg_desmos_savedgraph.txt beside this file.
REM
REM  NOTE: this repo uses a PR workflow (see CONTRIBUTING.md) -- please push this
REM  on a BRANCH and open a pull request rather than pushing straight to main.
REM  Suggested branch name:  desmos-savedgraph-ch2
REM ============================================================================
setlocal
cd /d "%~dp0"
if not exist ".git" (
  echo   *** No .git here: & cd & pause & exit /b 1
)

REM  Clear a stale lock left by an assistant "git add" from a Linux sandbox.
if exist ".git\index.lock" (
  echo   Removing a stale .git\index.lock...
  del /q ".git\index.lock"
)
for /d %%D in (".git\objects\*") do (
  if exist "%%D\tmp_obj_*" del /q "%%D\tmp_obj_*" >nul 2>&1
)

set "D=plugins/hawkes-skills/skills/hawkes-tech-capture-desmos"

git add "%D%/SKILL.md"
git add "%D%/scripts/make_desmos_templates.py"
git add "%D%/scripts/dump_desmos_graph.py"
git add "%D%/scripts/probe_histmode.py"
git add "%D%/scripts/spec_savedgraph_example.csv"
git add "plugins/hawkes-skills/skills/hawkes-other-technologies-widget/SKILL.md"
git add "_commit_msg_desmos_savedgraph.txt"
git add "COMMIT Desmos saved-graph skill (double-click me).bat"

echo.
echo   Staged:
git --no-pager diff --cached --name-only
echo.
echo   ^^ __pycache__ should NOT be in that list.
echo.
pause

git --no-pager diff --cached --quiet
if %ERRORLEVEL%==0 (
  echo   *** Nothing staged -- already committed?
  pause & exit /b 1
)

git commit -F "_commit_msg_desmos_savedgraph.txt"

echo.
echo ============================================================================
git --no-pager log --oneline -1
echo ============================================================================
echo.
echo   Now push it on a BRANCH and open a PR:
echo       git switch -c desmos-savedgraph-ch2
echo       git push -u origin desmos-savedgraph-ch2
echo.
pause
