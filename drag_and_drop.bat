@echo off
chcp 65001 >nul
title 视频转GIF - 免安装版
echo =========================================
echo 请将你的 视频文件 直接拖拽到这个黑框里，然后按回车！
echo (默认截取前 3 秒，帧率 10，宽度 480)
echo =========================================
echo.
set /p INPUT="拖入视频文件: "

if not exist "%INPUT%" (
    echo 文件不存在，请重试！
    pause
    exit /b
)

echo 正在转换，请稍候...
"%~dp0ffmpeg.exe" -y -ss 0 -t 3 -i "%INPUT%" -vf "fps=10,scale=480:-1:flags=lanczos" -c:v gif "%~dpn1_GIF.gif"

if %errorlevel% equ 0 (
    echo.
    echo ✅ 转换成功！GIF 已保存在原视频同一目录下。
) else (
    echo.
    echo ❌ 转换失败，请检查视频格式。
)
echo.
pause
