# Honcho auto-start: wait for the Docker Desktop daemon, then bring up the stack.
# Registered as a Windows Scheduled Task (logon trigger) via install_honcho_autostart.bat.
$ComposeDir = "C:\Users\mokga\honcho"
$LogFile    = "C:\Users\mokga\honcho\honcho_autostart.log"

function Log($msg) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "$ts $msg"
}

Log "Honcho autostart invoked."

# Wait for the Docker daemon (Docker Desktop may still be starting on logon).
$ready = $false
for ($i = 0; $i -lt 60; $i++) {
    try {
        $null = docker info 2>$null
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    } catch { }
    Start-Sleep -Seconds 5
}
if (-not $ready) { Log "Docker daemon did not become ready within timeout."; exit 1 }
Log "Docker daemon ready."

Set-Location $ComposeDir
docker compose up -d 2>&1 | ForEach-Object { Log $_ }
Log "docker compose up -d completed."
