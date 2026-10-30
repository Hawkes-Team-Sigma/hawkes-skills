@echo off
REM ============================================================================
REM  Example 1.3.3, a random sample of 10 store IDs from 1 to 325: R only.
REM  Method 1 sample(1:325, 10, replace = TRUE), Method 2 sample(1:325, 10) in RStudio on posit.cloud. Sign in and open your project.
REM  Every picture is checked before it is kept; then the card is rebuilt.
REM
REM  This runs the chapter 1 launcher for one tool. To run every tool, use
REM  Capture Ch01 1.3.3 Random Sample (double-click me).bat.
REM ============================================================================
cd /d "%~dp0"
call "Capture Ch01 1.3.3 Random Sample (double-click me).bat" r
