@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo   快捷文件夹打开器 - 打包工具
echo ========================================
echo.

REM 检查PyInstaller是否安装
python -c "import PyInstaller" 2>nul
if %errorlevel% neq 0 (
    echo [!] 未检测到PyInstaller，正在安装...
    pip install pyinstaller
    echo.
)

echo [*] 开始打包...
echo.

REM 使用spec文件打包
pyinstaller --clean "快捷文件夹.spec"

if %errorlevel% equ 0 (
    echo.
    echo [OK] 打包完成！
    echo 可执行文件: dist\快捷文件夹.exe
    echo.
) else (
    echo.
    echo [ERROR] 打包失败，请检查错误。
)

echo.
pause
