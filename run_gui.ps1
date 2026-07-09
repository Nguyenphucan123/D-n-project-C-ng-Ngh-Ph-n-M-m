# Check if Docker Daemon is running
$dockerStatus = docker info 2>&1
if ($LastExitCode -ne 0) {
    Write-Host "==========================================================" -ForegroundColor Red
    Write-Host "LỖI: Docker Desktop chưa được bật!" -ForegroundColor Red
    Write-Host "Vui lòng mở Docker Desktop và đợi nó khởi động hoàn tất." -ForegroundColor Red
    Write-Host "==========================================================" -ForegroundColor Red
    Exit
}

# Check if XLaunch/VcXsrv is running
$vcxsrvProcess = Get-Process vcxsrv -ErrorAction SilentlyContinue
if (-not $vcxsrvProcess) {
    Write-Host "==========================================================" -ForegroundColor Yellow
    Write-Host "CẢNH BÁO: Không tìm thấy tiến trình XLaunch (vcxsrv.exe) đang chạy!" -ForegroundColor Yellow
    Write-Host "Hãy đảm bảo bạn đã mở XLaunch với các cài đặt sau:" -ForegroundColor Yellow
    Write-Host "  1. Chọn 'Multiple windows'" -ForegroundColor Yellow
    Write-Host "  2. Chọn 'Start no client'" -ForegroundColor Yellow
    Write-Host "  3. BẮT BUỘC TÍCH CHỌN 'Disable access control'" -ForegroundColor Yellow
    Write-Host "==========================================================" -ForegroundColor Yellow
    
    $confirm = Read-Host "Bạn đã bật XLaunch chưa? (y/n)"
    if ($confirm -ne "y") {
        Exit
    }
}

# Use host.docker.internal by default for Docker Desktop as it is the most stable method
$ipAddress = "host.docker.internal"

Write-Host "Đang cấu hình DISPLAY với IP máy chủ: $ipAddress:0.0" -ForegroundColor Green

# Set env DISPLAY_IP for docker-compose and write to .env file for persistence
$displayValue = "$ipAddress:0.0"
$env:DISPLAY_IP = $displayValue
"DISPLAY_IP=$displayValue" | Out-File -FilePath .env -Encoding utf8 -Force

# Run docker-compose
Write-Host "Đang khởi chạy container qua docker-compose..." -ForegroundColor Cyan
docker-compose down
docker-compose up --build
