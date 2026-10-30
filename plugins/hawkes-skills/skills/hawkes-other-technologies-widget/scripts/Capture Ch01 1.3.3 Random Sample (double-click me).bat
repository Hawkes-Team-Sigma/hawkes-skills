@echo off
REM ============================================================================
REM  Example 1.3.3 (a simple random sample of 10 store IDs from 1 to 325).
REM  Double-click me. Captures every tool that has a script so far, then
REM  rebuilds ..\ch01\Example_1.3.3_other_technologies_inline.html.
REM
REM    Hawkes   hawkes_stattool_shots_ch01.py   Data Tools > Random Samples (local page)
REM    Desmos   desmos_live_shots.py + convert   Method 1 random, Method 2 shuffle (desmos_live_ch01.csv)
REM    Excel    excel_random_ch01.py             Method 1 RANDBETWEEN, Method 2 TAKE/SORTBY
REM    Minitab  minitab_random_ch01.py           Method 1 Integer, Method 2 Sample From Columns
REM    Rguroo   rguroo_auto\rguroo_random_ch01.py  Random Selection, Replace With / Without (sign in)
REM    SPSS     spss_random_ch01.py             Method 1 Compute TRUNC(RV.UNIFORM), Method 2 Select Cases (closes SPSS)
REM    JMP      jmp_random_ch01.py              Method 1 Random Integer formula, Method 2 Tables Subset (JSL, runs on open)
REM    R        r_capture.py r_ch01.csv         Method 1 sample(..., replace = TRUE), Method 2 sample(...) (sign in, open project)
REM
REM  Every picture is CHECKED before it is kept (whole numbers 1 to 325; the
REM  no-repeat methods must give 10 different IDs). A failed tool keeps its old
REM  pictures; the run goes on to the next tool and the summary names it.
REM
REM  Run one tool only:   "Capture Ch01 1.3.3 Random Sample (double-click me).bat" excel
REM  (hawkes, desmos, excel, minitab, rguroo, spss, jmp, r). With no word, all eight run.
REM
REM  Every tool on the card is scripted.
REM ============================================================================
cd /d "%~dp0"

call _python.bat
if not defined PY goto nopython

set ONLY=%~1
set FAILED=
set LOG=capture_ch01_run_log.txt
echo Run %date% %time% > %LOG%

%PY% -m pip install --quiet playwright pillow pywin32 imageio-ffmpeg
%PY% -m playwright install chromium

if "%ONLY%"=="" goto hawkes
if /i "%ONLY%"=="hawkes" goto hawkes
if /i "%ONLY%"=="desmos" goto desmos
if /i "%ONLY%"=="excel" goto excel
if /i "%ONLY%"=="minitab" goto minitab
if /i "%ONLY%"=="rguroo" goto rguroo
if /i "%ONLY%"=="spss" goto spss
if /i "%ONLY%"=="jmp" goto jmp
if /i "%ONLY%"=="r" goto rlang
echo Unknown tool "%ONLY%". Use hawkes, desmos, excel, minitab, rguroo, spss, jmp or r.
pause
exit /b 1

:hawkes
echo.
echo [Hawkes] Data Tools ^> Random Samples...
%PY% -u hawkes_stattool_shots_ch01.py >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% Hawkes
if not "%ONLY%"=="" goto build

:desmos
echo.
echo [Desmos] recording the shuffle session...
%PY% -u desmos_live_shots.py desmos_live_ch01.csv >> %LOG% 2>&1
if errorlevel 1 (set FAILED=%FAILED% Desmos) else (%PY% -u convert_live_videos.py "ex_1_3_3*" --force --hold 2.5 >> %LOG% 2>&1)
if not "%ONLY%"=="" goto build

:excel
echo.
echo [Excel] Method 1 and Method 2 (Excel opens and closes by itself)...
%PY% -u excel_random_ch01.py >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% Excel
if not "%ONLY%"=="" goto build

:minitab
echo.
if not exist ".minitab_profile" (
    echo [Minitab] No saved login. Sign in in the browser that opens, then press Enter here.
    %PY% -u minitab_capture.py --login
)
echo [Minitab] Method 1 and Method 2 (Minitab web)...
%PY% -u minitab_random_ch01.py >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% Minitab
if not "%ONLY%"=="" goto build

:rguroo
echo.
echo [Rguroo] A browser opens: SIGN IN to Rguroo there (it waits up to 5 minutes).
echo          If the StoreIDs dataset is missing, it is made by pasting 1 to 325.
%PY% -u rguroo_auto\rguroo_random_ch01.py >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% Rguroo
if not "%ONLY%"=="" goto build

:spss
echo.
echo [SPSS] Desktop SPSS opens and drives itself (any open SPSS is closed first).
%PY% -m pip install --quiet pywinauto
%PY% -u spss_random_ch01.py >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% SPSS
if not "%ONLY%"=="" goto build

:jmp
echo.
echo [JMP] JMP opens and runs the script by itself (waits up to 5 minutes).
%PY% -u jmp_random_ch01.py >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% JMP
if not "%ONLY%"=="" goto build

:rlang
echo.
echo [R] A browser opens on posit.cloud: SIGN IN and OPEN your RStudio project (waits up to 5 minutes).
%PY% -u r_capture.py r_ch01.csv --headed < NUL >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% R

:build
echo.
echo Rebuilding the 1.3.3 card...
%PY% -u build_ch01_otech.py >> %LOG% 2>&1
if errorlevel 1 set FAILED=%FAILED% Build

echo.
if "%FAILED%"=="" (
    echo All done. Every picture was checked before it was kept.
) else (
    echo FAILED:%FAILED%  - those pictures were NOT replaced. Details in %LOG%.
)
echo The whole run is saved in %LOG%.
pause
exit /b 0

:nopython
echo No working Python found. Install python.org Python 3, then run this again.
pause
exit /b 1
