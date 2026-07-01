@echo off
chcp 65001 >nul
echo ========================================
echo    Сборка Калькулятора для Windows 11
echo ========================================
echo.

:: Ищем Python
set PYTHON=
for %%P in (
    "%LocalAppData%\Python\bin\python.exe"
    "%LocalAppData%\Programs\Python\Python314\python.exe"
    "%LocalAppData%\Programs\Python\Python313\python.exe"
    "%LocalAppData%\Programs\Python\Python312\python.exe"
    "%LocalAppData%\Programs\Python\Python311\python.exe"
    "python.exe"
) do (
    if exist %%P (
        if not defined PYTHON set PYTHON=%%P
    )
)

if not defined PYTHON (
    where python >nul 2>&1
    if %errorlevel% equ 0 set PYTHON=python
)

if not defined PYTHON (
    echo [ОШИБКА] Python не найден.
    echo Скачайте Python с https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [i] Используется: %PYTHON%
echo.

echo [1/3] Устанавливаю PyInstaller...
%PYTHON% -m pip install pyinstaller --quiet
if %errorlevel% neq 0 (
    echo [ОШИБКА] Не удалось установить PyInstaller.
    pause
    exit /b 1
)

echo [2/3] Собираю .exe...
%PYTHON% -m PyInstaller --onedir --windowed --name calculator --clean --noconfirm calculator.py
if %errorlevel% neq 0 (
    echo [ОШИБКА] Сборка не удалась.
    pause
    exit /b 1
)

echo.
echo [3/3] Готово!
echo.
echo  Файл:     dist\calculator\calculator.exe
echo  Папка:    dist\calculator\
echo.
echo  Следующий шаг — скомпилировать installer\setup.iss в Inno Setup:
echo  https://jrsoftware.org/isdl.php
echo.
pause
