@echo off
REM ARKIES Animation Studio — Windows CMD Split Archive Reconstructor
setlocal enabledelayedexpansion
set "DIR=%~1"
if "%DIR%"=="" set "DIR=."
pushd "%DIR%"

set "OUT=ARKIES_Studio_v1.2.0.zip"
set "EXPECTED=7a423bcfd4142c0127850bfb0bf1b3c9f24cd45fd4d062677ab46e3ce37ba4ab"

if not exist "ARKIES_Studio_v1.2.0.part_000.bin" (
  echo ERROR: ARKIES_Studio_v1.2.0.part_000.bin not found in %CD%
  popd
  exit /b 1
)

echo Merging ARKIES_Studio_v1.2.0.part_*.bin into %OUT% ...
copy /b ARKIES_Studio_v1.2.0.part_000.bin + ARKIES_Studio_v1.2.0.part_001.bin + ARKIES_Studio_v1.2.0.part_002.bin + ARKIES_Studio_v1.2.0.part_003.bin + ARKIES_Studio_v1.2.0.part_004.bin + ARKIES_Studio_v1.2.0.part_005.bin + ARKIES_Studio_v1.2.0.part_006.bin + ARKIES_Studio_v1.2.0.part_007.bin + ARKIES_Studio_v1.2.0.part_008.bin + ARKIES_Studio_v1.2.0.part_009.bin + ARKIES_Studio_v1.2.0.part_010.bin + ARKIES_Studio_v1.2.0.part_011.bin + ARKIES_Studio_v1.2.0.part_012.bin + ARKIES_Studio_v1.2.0.part_013.bin "%OUT%" >nul

for /f "skip=1 tokens=*" %%H in ('certutil -hashfile "%OUT%" SHA256') do (
  if not defined ACTUAL set "ACTUAL=%%H"
)
set "ACTUAL=%ACTUAL: =%"
if /I "%ACTUAL%"=="%EXPECTED%" (
  echo VERIFIED OK: %OUT% (%ACTUAL%)
  popd
  exit /b 0
) else (
  echo CHECKSUM MISMATCH!
  echo   expected: %EXPECTED%
  echo   actual:   %ACTUAL%
  popd
  exit /b 2
)
