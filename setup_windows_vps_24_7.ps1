# =============================================================================
# AEVUM TOEIC 650+ STUDIO - WINDOWS VPS 24/7 AUTO-SETUP & PUBLIC IP DEPLOY
# Chay voi quyen Administrator tren Windows VPS de:
# 1) Cai dat dependencies Backend/Frontend & seed DB (neu chua co)
# 2) Build Next.js Production
# 3) Mo Windows Firewall cong 3020 (giu cong 8020 noi bo 127.0.0.1)
# 4) Dang ky Scheduled Task chay ngam 24/7 + tu bat lai khi VPS khoi dong lai
# =============================================================================
param(
    [int]$FrontendPort = 3020,
    [int]$BackendPort = 8020,
    [switch]$SkipInstall,
    [switch]$SkipBuild
)

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $ProjectDir "backend"
$FrontendDir = Join-Path $ProjectDir "frontend"

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "  AEVUM TOEIC 650+ STUDIO - WINDOWS VPS 24/7 SETUP" -ForegroundColor Yellow
Write-Host "==================================================================" -ForegroundColor Cyan

# 1. Kiem tra Python, Node, FFmpeg
$PyCmd = Get-Command py -ErrorAction SilentlyContinue
if (-not $PyCmd) { $PyCmd = Get-Command python -ErrorAction SilentlyContinue }
$NodeCmd = Get-Command node -ErrorAction SilentlyContinue
$NpmCmd = Get-Command npm -ErrorAction SilentlyContinue
if (-not $PyCmd -or -not $NodeCmd -or -not $NpmCmd) {
    throw "Thieu Python hoac Node.js! Hay cai Python 3.12+ va Node.js 20 LTS truoc."
}
$PyExe = $PyCmd.Source
Write-Host "[OK] Python: $PyExe | Node: $($NodeCmd.Source)" -ForegroundColor Green

# 2. Cai dependencies & Seed Database
if (-not $SkipInstall) {
    Write-Host "`n[1/5] Cai dat Python packages..." -ForegroundColor Cyan
    Push-Location $BackendDir
    & $PyExe -m pip install -r requirements.txt
    $DbPath = Join-Path $BackendDir "data\toeic650.db"
    if (-not (Test-Path $DbPath)) {
        Write-Host "  -> Chua co toeic650.db -> Dang seed 200 de TOEIC 2026 & 1.540 tu vung 120 ngay..." -ForegroundColor Yellow
        & $PyExe scripts\seed_toeic_bank.py
        & $PyExe scripts\seed_2026_upgrade.py
    } else {
        Write-Host "  -> Da co san $DbPath (giu nguyen du lieu hoc & SMTP)." -ForegroundColor Green
    }
    Write-Host "  -> Dong bo kho 24 chu de Giao tiep Cuoc song & IT (288 tu khoa / 864 mau cau)..." -ForegroundColor Yellow
    & $PyExe scripts\seed_communication_bank.py
    Write-Host "  -> Chuan hoa 12 chu de Tu vung & Mo rong 35 Speaking + 24 Writing..." -ForegroundColor Yellow
    & $PyExe scripts\seed_syllabus_upgrade.py
    Pop-Location

    Write-Host "`n[2/5] Cai dat Frontend npm packages..." -ForegroundColor Cyan
    Push-Location $FrontendDir
    npm install
    Pop-Location
}

# 3. Build Frontend Production
if (-not $SkipBuild) {
    Write-Host "`n[3/5] Build Next.js Production..." -ForegroundColor Cyan
    Push-Location $FrontendDir
    npm run build
    Pop-Location
}

# 4. Mo Windows Defender Firewall cong Frontend (3020) cho Public IP
Write-Host "`n[4/5] Cau hinh Windows Firewall mo cong TCP $FrontendPort (giu $BackendPort noi bo)..." -ForegroundColor Cyan
$RuleName = "Aevum-TOEIC-Frontend-$FrontendPort"
$ExistingRule = Get-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue
if ($ExistingRule) {
    Remove-NetFirewallRule -DisplayName $RuleName
}
New-NetFirewallRule -DisplayName $RuleName -Direction Inbound -Protocol TCP -LocalPort $FrontendPort -Action Allow | Out-Null
Write-Host "  -> Da mo Inbound TCP $FrontendPort thanh cong!" -ForegroundColor Green

# 5. Dang ky 2 Scheduled Task chay ngam 24/7 khi Windows khoi dong
Write-Host "`n[5/5] Dang ky 2 tac vu Windows chay ngam 24/7 (AtStartup + RestartOnFailure)..." -ForegroundColor Cyan
$TaskBackend = "AevumTOEIC-Backend"
$TaskFrontend = "AevumTOEIC-Frontend"

$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 999 `
    -RestartInterval (New-TimeSpan -Minutes 1) `
    -ExecutionTimeLimit ([TimeSpan]::Zero)

$Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

$ActionBe = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c cd /d `"$BackendDir`" && `"$PyExe`" -m uvicorn app:app --host 127.0.0.1 --port $BackendPort >> `"$BackendDir\data\backend.log`" 2>&1"
$ActionFe = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c cd /d `"$FrontendDir`" && npm run start >> `"$BackendDir\data\frontend.log`" 2>&1"

$Trigger = New-ScheduledTaskTrigger -AtStartup

Register-ScheduledTask -TaskName $TaskBackend -Action $ActionBe -Trigger $Trigger -Settings $Settings -Principal $Principal -Force | Out-Null
Register-ScheduledTask -TaskName $TaskFrontend -Action $ActionFe -Trigger $Trigger -Settings $Settings -Principal $Principal -Force | Out-Null

# Khoi dong ngay lap tuc ca 2 task
Start-ScheduledTask -TaskName $TaskBackend
Start-Sleep -Seconds 3
Start-ScheduledTask -TaskName $TaskFrontend

Write-Host "`n==================================================================" -ForegroundColor Cyan
Write-Host "  HOAN TAT SETUP WINDOWS VPS 24/7!" -ForegroundColor Green
Write-Host "  - Backend noi bo: http://127.0.0.1:$BackendPort" -ForegroundColor White
Write-Host "  - Frontend Public: http://<PUBLIC_IP_VPS>:$FrontendPort" -ForegroundColor Yellow
Write-Host "  - Luu y: Mo them cong TCP $FrontendPort tren Security Group/Firewall cua nha cung cap VPS!" -ForegroundColor Yellow
Write-Host "  - Vao /reminders cap nhat 'Link Web mo tren dien thoai' thanh http://<PUBLIC_IP_VPS>:$FrontendPort (hoac https://<DOMAIN>)" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
