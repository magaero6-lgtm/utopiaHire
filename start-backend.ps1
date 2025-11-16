param(
    [string]$DatabaseUrl,
    [switch]$InstallDeps,
    [switch]$Background
)

$ErrorActionPreference = 'Stop'

# Back-compat shim: forward to the unified Python launcher
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$launcher = Join-Path $root 'start_backend.py'

$argsList = @()
if ($DatabaseUrl) { $argsList += @('--database-url', $DatabaseUrl) }
if ($InstallDeps) { $argsList += '--install-deps' }
if ($Background) { $argsList += '--background' }

if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $launcher @argsList
} else {
    & python $launcher @argsList
}
