# Run the Windows test groups used by .github/workflows/ci.yml.
# This deliberately does not run the entire cross-platform suite on Windows.

$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

function Invoke-Uv {
    param([Parameter(Mandatory = $true)][string[]]$UvArgs)

    Write-Host ""
    Write-Host ("> uv " + ($UvArgs -join " ")) -ForegroundColor Cyan
    & uv @UvArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code $LASTEXITCODE"
    }
}

# Core server + development dependencies, matching the Windows CI job.
Invoke-Uv @("sync", "--extra", "dev", "--extra", "server")

# The changed local Ollama brain path.
Invoke-Uv @("run", "pytest", "tests/test_brain_providers.py", "-q", "--tb=short")

# Windows hardware, CLI, daemon and prerequisite tests.
Invoke-Uv @(
    "run", "pytest",
    "tests/hardware/test_hardware_profiles.py",
    "tests/cli/test_cli.py",
    "tests/cli/test_daemon_cmd.py",
    "tests/cli/test_daemon_state.py",
    "tests/core/test_utils.py",
    "tests/install/test_windows_prerequisites.py",
    "-q", "-m", "not live and not cloud"
)

# Voice, browser, Pilot, packaging and desktop-control tests need these extras.
Invoke-Uv @(
    "run",
    "--extra", "dev",
    "--extra", "server",
    "--extra", "browser",
    "--extra", "ultron-desktop",
    "pytest",
    "tests/deployment/test_packaging.py",
    "tests/server/test_browser_control_isolation.py",
    "tests/test_pc_browser_choice.py",
    "tests/test_pilot_mode.py",
    "tests/test_voice_id.py",
    "tests/test_desktop_enter_confirm.py",
    "tests/test_desktop_risky_keys.py",
    "-q", "-m", "not live and not cloud"
)

# GUI process ownership and cleanup.
Invoke-Uv @(
    "run", "pytest",
    "tests/cli/test_gui_cmd.py",
    "tests/cli/test_gui_lifecycle.py",
    "-q"
)

# File aliases, SSRF, capability/rate-limit, timezone and audio checks.
Invoke-Uv @("run", "pytest", "tests/security/test_file_policy.py", "tests/security/test_ssrf.py", "-q")
Invoke-Uv @("run", "pytest", "tests/security/test_capabilities.py", "tests/security/test_rate_limiter.py", "tests/security/test_optional_native_security.py", "-q")
Invoke-Uv @("run", "pytest", "tests/prompt/test_time_context.py", "tests/server/test_timezone_middleware.py", "-q")
Invoke-Uv @("run", "pytest", "tests/cli/test_digest_cmd.py", "tests/speech/test_voice_io.py", "-q")

# CLI startup smoke test.
Invoke-Uv @("run", "ultron", "--version")

Write-Host ""
Write-Host "All configured Windows Python test groups passed." -ForegroundColor Green
