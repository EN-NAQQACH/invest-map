param([switch]$Verifier)
$ErrorActionPreference = 'Stop'
$cli = Get-Command supabase.exe, supabase.cmd -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $cli) {
    $cli = Get-ChildItem -Path "$env:LOCALAPPDATA\npm-cache\_npx\*\node_modules\.bin\supabase.cmd" -File |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $cli) { throw 'CLI Supabase introuvable.' }
    $cliPath = $cli.FullName
} else {
    $cliPath = $cli.Source
}
$options = @()
if ($Verifier) { $options += '--check' }
& "$PSScriptRoot\.venv\Scripts\python.exe" -B "$PSScriptRoot\backend\activate_admin.py" $cliPath @options
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
