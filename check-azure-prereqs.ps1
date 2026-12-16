[CmdletBinding()]
param([switch]$ConfigOnly)

$ErrorActionPreference = "Stop"
Get-Command az, docker | Select-Object Name, Source
$config = docker compose -f "$PSScriptRoot/compose.yaml" config --format json
if ($LASTEXITCODE -ne 0) { throw "Docker Compose configuration failed." }
$services = ($config -join [Environment]::NewLine | ConvertFrom-Json).services
if (!$services.api.image -or $services.api.image -ne $services.ui.image) {
    throw "API and UI must share one image."
}
foreach ($name in "api", "ui") {
    $service = $services.$name
    $port = if ($name -eq "api") { 8000 } else { 8501 }
    $path = if ($name -eq "api") { "/health" } else { "/_stcore/health" }
    $url = "http://127.0.0.1:$port$path"
    $binding = $service.ports[0]
    if ($service.ports.Count -ne 1 -or $binding.host_ip -ne "127.0.0.1" -or
        $binding.target -ne $port -or $binding.published -ne "$port") {
        throw "Expected $name on loopback port $port only."
    }
    if (!(($service.healthcheck.test -join " ").Contains($url))) {
        throw "Expected $name health probe at $url"
    }
    Write-Host "$name configuration passed"
    if (!$ConfigOnly) {
        $response = Invoke-RestMethod -Uri $url -TimeoutSec 10
        if ($name -eq "api") { $response = $response.status }
        if ("$response".Trim() -ne "ok") { throw "$name health check failed" }
        Write-Host "$name health passed"
    }
}
if ($ConfigOnly) { return }
$result = Invoke-RestMethod -Uri "http://127.0.0.1:8000/mask/text" -Method Post -TimeoutSec 15 -ContentType "application/json" -Body '{"text":"Contact alex@example.com"}'
if ($result.masked -cne "Contact <EMAIL>" -or $result.counts.emails -ne 1) {
    throw "Synthetic email masking failed."
}
Write-Host "Synthetic email masking passed"
