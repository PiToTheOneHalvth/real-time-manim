@echo off
REM Build real_time_manim\vulkan_core.dll with MSVC.
REM
REM   native\build_msvc.bat            -> ..\real_time_manim\vulkan_core.dll
REM   native\build_msvc.bat --dist     -> ..\dist\release\vulkan_core.dll
REM   native\build_msvc.bat --check    -> dumpbin the built DLL and assert its exports
REM
REM Portable on purpose: it finds vcvars64.bat through vswhere (any Visual
REM Studio edition), finds the Vulkan SDK through %VULKAN_SDK% or the newest
REM C:\VulkanSDK\<version>, and globs the sources so adding a .c file needs no
REM edit here.  build.ps1 stays the MinGW build.
setlocal EnableDelayedExpansion
cd /d "%~dp0"

set "MODE=build"
set "OUT=..\real_time_manim\vulkan_core.dll"
if /I "%~1"=="--check" set "MODE=check"
if /I "%~1"=="--dist" set "OUT=..\dist\release\vulkan_core.dll"

REM --- Visual Studio ---------------------------------------------------------
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
set "VCVARS="
if exist "%VSWHERE%" (
    for /f "usebackq delims=" %%i in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do (
        set "VCVARS=%%i\VC\Auxiliary\Build\vcvars64.bat"
    )
)
if not defined VCVARS (
    if exist "%ProgramFiles%\Microsoft Visual Studio\2022\Enterprise\VC\Auxiliary\Build\vcvars64.bat" (
        set "VCVARS=%ProgramFiles%\Microsoft Visual Studio\2022\Enterprise\VC\Auxiliary\Build\vcvars64.bat"
    )
)
if not defined VCVARS (
    echo [ERROR] vcvars64.bat not found. Install Visual Studio with the "Desktop development with C++" workload.
    exit /b 1
)
call "%VCVARS%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] vcvars64.bat failed
    exit /b 1
)

if "%MODE%"=="check" goto :check

REM --- Vulkan SDK ------------------------------------------------------------
set "VK=%VULKAN_SDK%"
if not defined VK (
    for /f "delims=" %%d in ('dir /b /ad /o-n "C:\VulkanSDK" 2^>nul') do (
        if not defined VK if exist "C:\VulkanSDK\%%d\Include\vulkan\vulkan.h" set "VK=C:\VulkanSDK\%%d"
    )
)
if not defined VK (
    echo [ERROR] Vulkan SDK not found. Install it or set VULKAN_SDK.
    exit /b 1
)
echo [msvc] Vulkan SDK: %VK%

if not exist "..\dist\release" mkdir "..\dist\release" >nul 2>&1

set "SRC="
rem platform_linux.c needs <xcb/xcb.h>; it is built by build_linux.sh, not here.
for %%f in (*.c) do (
    if /I not "%%f"=="platform_linux.c" set "SRC=!SRC! %%f"
)
for %%f in (draw\*.c) do set "SRC=!SRC! %%f"

echo [msvc] sources:!SRC!
cl /nologo /LD /O2 /DNDEBUG /I"%VK%\Include" !SRC! ^
   /Fe:"%OUT%" ^
   /link /LIBPATH:"%VK%\Lib" vulkan-1.lib user32.lib gdi32.lib
set "RC=%ERRORLEVEL%"
echo EXITCODE=%RC%
exit /b %RC%

:check
set "DLL=..\real_time_manim\vulkan_core.dll"
if not exist "%DLL%" (
    echo [ERROR] %DLL% does not exist
    exit /b 1
)
if not exist "%TEMP%" mkdir "%TEMP%" >nul 2>&1
dumpbin /nologo /exports "%DLL%" > "%TEMP%\rtm-exports.txt"
if errorlevel 1 (
    echo [ERROR] dumpbin failed
    exit /b 1
)
for %%s in (Vulkan_Init Vulkan_Tick Vulkan_Shutdown AddRect AddBezierPath SaveScreenshotRawBGRA) do (
    findstr /C:" %%s" "%TEMP%\rtm-exports.txt" >nul
    if errorlevel 1 (
        echo [ERROR] missing export: %%s
        exit /b 1
    )
    echo   ok %%s
)
echo [msvc] exports verified
exit /b 0
