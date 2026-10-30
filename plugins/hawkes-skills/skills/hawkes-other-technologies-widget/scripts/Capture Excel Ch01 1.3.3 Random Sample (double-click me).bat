@echo off
REM ============================================================================
REM  Example 1.3.3, a random sample of 10 store IDs from 1 to 325: Excel only.
REM  Method 1 RANDBETWEEN (with replacement), Method 2 TAKE/SORTBY/RANDARRAY (without). Excel opens and closes by itself.
REM  Every picture is checked before it is kept; then the card is rebuilt.
REM
REM  This runs the chapter 1 launcher for one tool. To run every tool, use
REM  Capture Ch01 1.3.3 Random Sample (double-click me).bat.
REM ============================================================================
cd /d "%~dp0"
call "Capture Ch01 1.3.3 Random Sample (double-click me).bat" excel
