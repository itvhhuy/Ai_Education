@echo off
chcp 65001 >nul
title Khởi động Hệ thống Giáo dục AI
color 0A

echo ===================================================
echo     HỆ THỐNG GIÁO DỤC AI - KHỞI ĐỘNG TỰ ĐỘNG
echo ===================================================
echo.

:: Kiểm tra xem Python đã được cài đặt chưa
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [LỖI] Không tìm thấy Python trên máy tính này!
    echo.
    echo Vui lòng cài đặt Python ^(phiên bản 3.9 trở lên^) và nhớ tick chọn "Add Python to PATH".
    echo Đang tự động mở trang web tải Python...
    start https://www.python.org/downloads/
    pause
    exit /b
)

:: Chuyển đến thư mục hiện tại của file bat
cd /d "%~dp0"

:: Kiểm tra thư mục venv, nếu chưa có thì tạo và cài đặt
if not exist "venv\" (
    echo [THÔNG BÁO] Đây là lần chạy đầu tiên. Đang cài đặt môi trường...
    echo Vui lòng đợi trong ít phút, quá trình này cần kết nối mạng.
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Đang cài đặt các thư viện cần thiết...
    pip install -r requirements.txt
    echo Cài đặt hoàn tất!
) else (
    echo [THÔNG BÁO] Đang nạp môi trường...
    call venv\Scripts\activate.bat
)

echo.
echo ===================================================
echo   [THÀNH CÔNG] Hệ thống đang khởi động...
echo   VUI LÒNG KHÔNG TẮT CỬA SỔ NÀY TRONG LÚC SỬ DỤNG
echo ===================================================
echo.

:: Mở sẵn trình duyệt
start http://127.0.0.1:5000

:: Chạy server
python app.py

pause
