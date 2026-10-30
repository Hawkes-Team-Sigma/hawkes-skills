@echo off
REM ============================================================================
REM  Example 1.3.3, a random sample of 10 store IDs from 1 to 325: Hawkes only.
REM  Data Tools > Random Samples in the Hawkes Statistics Calculator (local page, no login).
REM  Every picture is checked before it is kept; then the card is rebuilt.
REM
REM  This runs the chapter 1 launcher for one tool. To run every tool, use
REM  Capture Ch01 1.3.3 Random Sample (double-click me).bat.
REM ============================================================================
cd /d "%~dp0"
call "Capture Ch01 1.3.3 Random Sample (double-click me).bat" hawkes
