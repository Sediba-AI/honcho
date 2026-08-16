Write-Host "=== 4. Vault A push landed on origin ==="
$A = "E:\Sediba_Full_Backup\consolidated_sepedi\leotsha_project"
Push-Location $A
$remoteTip = git ls-remote origin main 2>&1 | Select-Object -First 1
$localTip  = git rev-parse HEAD 2>&1
Write-Host "  local HEAD : $localTip"
Write-Host "  origin/main: $remoteTip"
if ($remoteTip -like "*$localTip*") { Write-Host "  MATCH ✅ push landed" } else { Write-Host "  MISMATCH ❌" }
Pop-Location

Write-Host "=== 5. Vault B clean + in sync ==="
$B = "C:\Users\mokga\Downloads\SEDIBA-TST\SEDIBA"
Push-Location $B
$status = git status -sb 2>&1 | Select-Object -First 1
$localB  = git rev-parse HEAD 2>&1
$origB   = (git ls-remote origin main 2>&1 | Select-Object -First 1).Split()[0]
Write-Host "  status     : $status"
Write-Host "  local/main : $localB"
Write-Host "  origin/main: $origB"
if ($localB -eq $origB) { Write-Host "  IN SYNC ✅" } else { Write-Host "  OUT OF SYNC ❌" }
Pop-Location

Write-Host "=== 6. stray clone relocated (not in Vault B) ==="
if (Test-Path "C:\Users\mokga\SEDIBA-VAULT-stray\GITHUB\SEDIBA-VAULT") { Write-Host "  stray moved to C:\Users\mokga\SEDIBA-VAULT-stray\ ✅" } else { Write-Host "  stray location unexpected" }
if (Test-Path "C:\Users\mokga\Downloads\SEDIBA-TST\SEDIBA\GITHUB") { Write-Host "  ❌ GITHUB still inside Vault B" } else { Write-Host "  Vault B has no nested GITHUB ✅" }

Write-Host "=== 7. PowerShell script syntax check ==="
foreach ($f in @("start_honcho.ps1","discover.ps1","discover_vaults.ps1","vault_status.ps1","register_task.ps1")) {
    $p = "C:\Users\mokga\honcho\$f"
    $errs = $null
    $null = [System.Management.Automation.PSParser]::Tokenize((Get-Content $p -Raw), [ref]$errs)
    if ($errs.Count -eq 0) { Write-Host "  $f : syntax OK ✅" } else { Write-Host "  $f : $($errs.Count) errors ❌" }
}
