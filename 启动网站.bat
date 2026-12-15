@echo off
chcp 65001 >nul
title 考研政治刷题网站
echo.
echo   ============================================
echo      2027 考研政治终极预测 4 套卷 · 刷题网站
echo   ============================================
echo.
echo   正在用默认浏览器打开 index.html ...
echo   （无需联网、无需服务器、无需登录）
echo.
start "" "%~dp0index.html"
echo   已打开。若浏览器未弹出，请手动双击本目录下的 index.html。
echo.
timeout /t 4 >nul
