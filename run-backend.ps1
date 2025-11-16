param(
    [string]$DatabaseUrl,
    [switch]$InstallDeps,
    [switch]$Background,
    [string]$BindHost = '127.0.0.1',
    [int]$Port = 8001,
    [switch]$Reload
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$launcher = Join-Path $root 'start-backend.ps1'

$previousEnv = @{
    HOST = $env:HOST
    PORT = $env:PORT
    DEBUG = $env:DEBUG
}

try {
    Set-Item -Path Env:HOST -Value $BindHost
    Set-Item -Path Env:PORT -Value ($Port.ToString())
    $debugValue = '0'
    if ($Reload.IsPresent) { $debugValue = '1' }
    Set-Item -Path Env:DEBUG -Value $debugValue

    $argsList = @()
    if ($DatabaseUrl) { $argsList += @('-DatabaseUrl', $DatabaseUrl) }
    if ($InstallDeps) { $argsList += '-InstallDeps' }
    if ($Background) { $argsList += '-Background' }

    Write-Host ("[backend] Launching on http://{0}:{1} (reload={2})" -f $BindHost, $Port, $Reload.IsPresent) -ForegroundColor Cyan
    & $launcher @argsList
}
finally {
    if ($previousEnv.HOST -ne $null) {
        Set-Item -Path Env:HOST -Value $previousEnv.HOST
    } else {
        Remove-Item Env:HOST -ErrorAction SilentlyContinue
    }
    if ($previousEnv.PORT -ne $null) {
        Set-Item -Path Env:PORT -Value $previousEnv.PORT
    } else {
        Remove-Item Env:PORT -ErrorAction SilentlyContinue
    }
    if ($previousEnv.DEBUG -ne $null) {
        Set-Item -Path Env:DEBUG -Value $previousEnv.DEBUG
    } else {
        Remove-Item Env:DEBUG -ErrorAction SilentlyContinue
    }
}
