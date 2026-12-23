param(
    [ValidateSet("docker", "kubernetes")]
    [string]$Target = "docker"
)

$ErrorActionPreference = "Stop"
Set-Location (Resolve-Path (Join-Path $PSScriptRoot ".."))

if ($Target -eq "docker") {
    docker compose up --build -d
    docker compose ps
    exit 0
}

python scripts/generate_data.py
python scripts/train.py
docker build -f app/api/Dockerfile -t devops-sujet3-api:local .
docker build -f app/dashboard/Dockerfile -t devops-sujet3-dashboard:local .
kubectl apply -k infra/kubernetes
kubectl -n ventes rollout status deployment/api
kubectl -n ventes rollout status deployment/dashboard
