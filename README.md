> **Configuration sur ce PC**
> Une autre instance utilise déjà les ports habituels. Le fichier .env de ce dossier utilise le tableau de bord sur http://localhost:8502, l'API sur http://localhost:8001/docs, Grafana sur http://localhost:3001 et Prometheus sur http://localhost:9091. MySQL utilise le port 3308.
# Projet DevOps — Sujet 3 : Infrastructure as Code et observabilité

## Démarrage rapide dans VS Code (Windows)

1. Installe Docker Desktop et démarre-le. Attends que Docker soit prêt.
2. Dans VS Code, ouvre le dossier `ventes-devops` (celui qui contient `compose.yaml`).
3. Ouvre **Terminal → Nouveau terminal** (PowerShell), puis lance :

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

Au premier lancement, le script crée `.env`, entraîne le modèle dans Docker et démarre les services. Le téléchargement des images peut prendre quelques minutes. Python n'est pas nécessaire sur Windows pour cette méthode.

Ouvre **http://localhost:8501** pour voir les prévisions. L'API est disponible sur http://localhost:8000/docs, Grafana sur http://localhost:3000 (utilisateur `admin`, mot de passe `GRAFANA_ADMIN_PASSWORD` dans `.env`), et Prometheus sur http://localhost:9090.

Pour arrêter les services :

```powershell
docker compose down
```

Pour consulter les journaux : `docker compose logs -f`. Pour réentraîner le modèle au prochain démarrage :

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1 -Reentrainer
```

Les tâches **Terminal → Exécuter une tâche** proposent aussi le démarrage, l'arrêt et les journaux.

## 1. Objectif

Construire une plateforme pédagogique de prévision des ventes, reproductible et surveillée :
- **FastAPI** expose les prévisions à 7 jours et les métriques Prometheus ;
- **Streamlit** affiche les prévisions par magasin ;
- **MySQL** journalise les prévisions (la prévision reste disponible si MySQL est indisponible) ;
- **Docker Compose** démarre les services ;
- **Terraform** décrit une infrastructure Docker locale ;
- **Kubernetes** déploie l'API, le tableau de bord, MySQL et Prometheus ;
- **Prometheus / Grafana** collectent les métriques et déclenchent une alerte ;
- **DVC / MLflow** assurent le suivi des données et des entraînements.

Les données sont entièrement simulées. Aucun client ni aucune donnée réelle ne sont utilisés.

## 2. Prérequis

Git, Python 3.12, Docker Desktop avec Compose v2. Pour les parties avancées : DVC, Terraform et Kubernetes (Minikube ou un cluster de test).

## 3. Démarrage local — Windows PowerShell

Depuis la racine du dépôt :

```powershell
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r scripts/requirements-train.txt
```

Générer les données et entraîner le modèle **avant de construire l'image API** :

```powershell
python scripts/generate_data.py
python scripts/train.py
```

Démarrer toute la plateforme :

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

Adresses :

| Service | Adresse |
|---|---|
| Tableau Streamlit | http://localhost:8501 |
| API FastAPI | http://localhost:8000 |
| Documentation API | http://localhost:8000/docs |
| Santé API | http://localhost:8000/health |
| Disponibilité modèle | http://localhost:8000/ready |
| Métriques API | http://localhost:8000/metrics |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (admin / valeur de `.env`) |
| MySQL | `127.0.0.1:3307`, base `sales` |

Dans le réseau Docker, l'API utilise `mysql:3306` et Prometheus utilise `api:8000`. `localhost` dans un conteneur désigne ce conteneur lui-même, pas un autre service.

Arrêt :

```powershell
docker compose down
```

Pour supprimer également les volumes persistants (perte des données MySQL et Grafana) : `docker compose down -v`.

## 4. Tests et démonstration de dérive

```powershell
pip install -r app/api/requirements.txt pytest
python -m pytest -q
python scripts/drift.py --save-reference
python scripts/generate_data.py --price-shock 1.3
python scripts/drift.py
```

La dernière commande doit détecter une dérive et retourner le code 1. Pour revenir aux données normales :

```powershell
python scripts/generate_data.py
python scripts/drift.py
```

Puis réentraîner le modèle si les données ont changé : `python scripts/train.py`.

## 5. DVC et MLflow

Le dépôt contient déjà `.dvc/config` et `dvc.yaml`. Les étapes du pipeline suivent les sorties ; ne relancez pas `dvc init` dans ce dépôt.

```powershell
pip install dvc
dvc status
dvc repro
```

Les données sont générées avec une graine fixe (`42`) et l'entraînement compare Ridge, Random Forest et Gradient Boosting dans MLflow. Les résultats sont écrits dans `metrics.json`, le meilleur modèle dans `models/model.pkl`, et les exécutions MLflow dans `mlflow.db` / `mlruns`.

**Important pour le travail en équipe :** aucun stockage distant DVC n'est configuré dans ce projet. `dvc pull` ne peut donc pas récupérer les artefacts depuis un autre ordinateur tant qu'un remote partagé n'a pas été configuré. Pour une reconstruction immédiate, regénérez les données et le modèle avec les commandes de la section 3. Ne mettez pas un chemin local personnel comme remote dans un dépôt partagé.

## 6. Terraform

Terraform provisionne un réseau Docker, un volume et un conteneur MySQL. Arrêtez d'abord le service MySQL de Compose pour éviter le conflit sur le port 3307.

```powershell
cd infra/terraform
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
terraform plan
```

Le deuxième `terraform plan` doit annoncer qu'aucune modification n'est nécessaire. Le fichier d'état `terraform.tfstate` contient l'état réel des ressources et peut contenir des informations sensibles : il est ignoré par Git et ne doit pas être publié. Pour supprimer les ressources créées par Terraform : `terraform destroy`.

## 7. Kubernetes

Construire les images après avoir entraîné le modèle :

```powershell
docker build -f app/api/Dockerfile -t devops-sujet3-api:local .
docker build -f app/dashboard/Dockerfile -t devops-sujet3-dashboard:local .
kubectl apply -k infra/kubernetes
kubectl -n ventes get pods,svc
kubectl -n ventes rollout status deployment/api
kubectl -n ventes rollout status deployment/dashboard
```

L'API est configurée avec deux réplicas et une sonde de disponibilité `/ready` qui vérifie que le modèle est présent. Les sondes de vie utilisent `/health`. Pour la démonstration de reprise :

```powershell
kubectl -n ventes get pods
kubectl -n ventes delete pod -l app=api
kubectl -n ventes get pods -w
```

Les images `:local` doivent être accessibles au cluster. Avec Minikube, construisez-les dans son démon Docker (`minikube docker-env`) ou chargez-les avec `minikube image load`.

## 8. Observabilité

Prometheus collecte `/metrics` sur l'API. Grafana est préconfiguré avec Prometheus comme source de données et un tableau de bord JSON versionné dans `monitoring/grafana/dashboards/ventes.json`. Une règle d'alerte surveille la disponibilité de l'API (`up{job="api"}`).

Les métriques applicatives incluent le trafic HTTP, la latence, le nombre de prévisions et la disponibilité du modèle. Pour démontrer l'alerte, arrêtez temporairement l'API et observez la cible Prometheus puis l'alerte Grafana.

## 9. CI et bonnes pratiques

Le workflow `.github/workflows/ci.yml` installe les dépendances, génère les données, entraîne le modèle, exécute les tests, valide Compose et construit les images. Le `.dockerignore` racine évite d'envoyer les environnements virtuels, caches et fichiers locaux dans le contexte Docker.

- Ne jamais committer `.env`, mots de passe réels, jetons ou clés.
- `.env.example` ne contient que des valeurs de démonstration à remplacer localement.
- Le Secret Kubernetes fourni est factice et sert uniquement à l'exercice ; `stringData` n'est pas un chiffrement. En production, utiliser un gestionnaire de secrets et le chiffrement des secrets Kubernetes au repos.
- Utiliser des branches et des pull requests relues, et conserver un historique de commits individuel.

## 10. Limites connues de la maquette

La base MySQL sert à journaliser les prévisions ; les données d'entraînement sont des données synthétiques CSV. Terraform gère ici le socle Docker local, tandis que Compose orchestre la plateforme applicative. Le stockage distant DVC, la haute disponibilité de MySQL, le TLS, le RBAC fin et la gestion de secrets de production restent à mettre en place pour un vrai environnement.
