# Recount your commits, redraw every picture that shows them, and publish to main.
# Needs: Python with fonttools, and the GitHub CLI signed in (gh auth login). Run: .\scripts\refresh.ps1
# Each step's exit code is checked; git's progress messages on stderr are not errors.
$root = Split-Path $PSScriptRoot
Set-Location $root

function Invoke-Step([scriptblock]$step) {
    & $step
    if ($LASTEXITCODE) { throw "Stopped: $step failed." }
}

Invoke-Step { git switch main }
Invoke-Step { git pull --ff-only }

# Shared-account commits to claim, kept in a local file that is never committed (it names a private repo).
$claims = Join-Path $root '.claims'
if (Test-Path $claims) { $env:PROFILE_CLAIMS = (Get-Content $claims -Raw).Trim() }
else { Write-Warning 'No .claims file: shared-account commits will not be counted.' }

$env:PROFILE_ACTIVITY_TOKEN = gh auth token
if ($LASTEXITCODE) { throw 'Sign in first: gh auth login' }
try {
    Invoke-Step { python scripts/generate_activity.py }
    Push-Location scripts
    try { Invoke-Step { python wizarding.py } } finally { Pop-Location }
} finally {
    Remove-Item Env:PROFILE_ACTIVITY_TOKEN -ErrorAction SilentlyContinue
}

Invoke-Step { git add assets }
git diff --cached --quiet
if ($LASTEXITCODE -eq 0) { Write-Host 'Nothing changed since the last refresh.'; exit 0 }
Invoke-Step { git commit -q -m 'Refresh the profile numbers' }
Invoke-Step { git push -q }
Write-Host 'Refreshed and published.'
