param([switch]$Reentrainer)

$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Installe Docker Desktop, puis relance ce script.'
}
$previousPreference = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
docker info --format '{{.ServerVersion}}' *> $null
$dockerExitCode = $LASTEXITCODE
$ErrorActionPreference = $previousPreference
if ($dockerExitCode -ne 0) {
    throw 'Démarre Docker Desktop et attends que Docker soit prêt.'
}
if (-not (Test-Path '.env')) {
    Copy-Item '.env.example' '.env'
    Write-Host 'Configuration locale créée : .env'
}

if ($Reentrainer -or -not (Test-Path 'models/model.pkl') -or -not (Test-Path '.runtime-trained')) {
    Write-Host 'Préparation du modèle dans Docker...'
    docker compose run --rm --build train
    if ($LASTEXITCODE -ne 0) { throw 'La préparation du modèle a échoué.' }
    New-Item -ItemType File -Path '.runtime-trained' -Force | Out-Null
}

Write-Host 'Démarrage des services...'
docker compose up --build -d
if ($LASTEXITCODE -ne 0) { throw 'Le démarrage a échoué. Consulte docker compose logs.' }
docker compose ps

function Get-ProjectPort {
    param([string]$SettingName, [int]$DefaultPort)
    $line = Get-Content -LiteralPath '.env' | Where-Object { $_ -match ('^' + $SettingName + '=([0-9]+)') } | Select-Object -First 1
    if ($line -match '=([0-9]+)') { return [int]$Matches[1] }
    return $DefaultPort
}
Write-Host ('Tableau de bord : http://localhost:{0}' -f (Get-ProjectPort 'DASHBOARD_PORT' 8501))
Write-Host ('API : http://localhost:{0}/docs' -f (Get-ProjectPort 'API_PORT' 8000))
Write-Host ('Grafana : http://localhost:{0}' -f (Get-ProjectPort 'GRAFANA_PORT' 3000))
Write-Host ('Prometheus : http://localhost:{0}' -f (Get-ProjectPort 'PROMETHEUS_PORT' 9090))