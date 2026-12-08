param(
    [switch]$Disable
)

$registryPath = "HKCU:\Software\Microsoft\Windows\Windows Error Reporting\LocalDumps\goalc.exe"
$dumpFolder = Join-Path $env:LOCALAPPDATA "ForgottenFrontier\CrashDumps"

if ($Disable) {
    if (Test-Path $registryPath) {
        Remove-Item -Path $registryPath -Recurse -Force
        Write-Host "Windows Error Reporting local dumps disabled for goalc.exe."
    }
    else {
        Write-Host "No per-process dump configuration was present."
    }
    exit 0
}

New-Item -Path $dumpFolder -ItemType Directory -Force | Out-Null
New-Item -Path $registryPath -Force | Out-Null
New-ItemProperty -Path $registryPath -Name DumpFolder -Value $dumpFolder -PropertyType ExpandString -Force | Out-Null
New-ItemProperty -Path $registryPath -Name DumpCount -Value 2 -PropertyType DWord -Force | Out-Null
New-ItemProperty -Path $registryPath -Name DumpType -Value 2 -PropertyType DWord -Force | Out-Null

Write-Host "Windows Error Reporting local full dumps enabled for goalc.exe."
Write-Host "Dump folder: $dumpFolder"
Write-Host "Maximum retained dumps: 2"
Write-Host "Disable later with: .\tools\configure_frontier_crash_dumps.ps1 -Disable"
