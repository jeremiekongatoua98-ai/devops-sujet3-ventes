# Plateforme de tableau de bord des ventes

> **État : configuration de départ.** L’arborescence, Compose et les variables d’exemple sont préparés. Les conteneurs de l’API et du tableau de bord nécessitent encore le code et les Dockerfiles de leurs responsables.

## Objectif

Construire un tableau de bord des ventes avec une prévision pour la semaine suivante. La plateforme doit pouvoir être reconstruite sur une autre machine et surveillée pour repérer une panne ou une dérive avant qu’elle ne gêne les utilisateurs.

## Choix techniques proposés

- **Tableau de bord :** Streamlit, dans `app/dashboard/`.
- **API de prévision :** FastAPI, dans `app/api/`.
- **Base :** serveur MySQL `8.4.13`, lancé en conteneur Docker.
- **Démarrage local :** Docker Compose lance le tableau de bord, l’API et MySQL.
- **Données et modèles :** DVC et MLflow, à configurer avec le responsable de cette partie.
- **Infrastructure et observabilité :** Terraform, Kubernetes, Prometheus et Grafana, à configurer avec les responsables concernés.

Ces choix définissent le contrat de départ du groupe. Ils devront rester alignés avec le code effectivement livré par les membres.

## Organisation du dépôt

```text
app/
  api/
  dashboard/
data/
infra/
  kubernetes/
  terraform/
monitoring/
  grafana/
  prometheus/
scripts/
.env.example
.gitignore
compose.yaml
README.md
```

## Prérequis

- Git pour récupérer le dépôt.
- Docker Desktop avec Docker Compose v2.
- MySQL Workbench est facultatif : il sert à se connecter au serveur MySQL lancé par Compose.

## Configuration locale

Dans PowerShell, depuis la racine du dépôt :

```powershell
Copy-Item .env.example .env
```

Le fichier `.env.example` contient des valeurs de démonstration. Le fichier local `.env` ne doit pas être ajouté à Git. N’y mettez aucun secret réel destiné à un service partagé ou de production.

## Démarrer la plateforme

Ces commandes seront utilisables quand les responsables de l’application auront ajouté `app/api/Dockerfile`, `app/dashboard/Dockerfile` et le code de démarrage correspondant :

```powershell
docker compose config
docker compose up --build
```

- Tableau de bord : http://localhost:8501
- API : http://localhost:8000
- MySQL Workbench : hôte `127.0.0.1`, port `3307`, base `sales`, utilisateur `sales_app`. Le mot de passe local est défini dans `.env`.

Dans Compose, l’API se connecte à MySQL avec l’hôte `mysql` et le port interne `3306`. Elle ne doit pas utiliser `localhost` pour joindre le conteneur de base.

Pour arrêter les conteneurs sans supprimer les données de la base :

```powershell
docker compose down
```

## Variables définies

| Variable | Rôle | Valeur d’exemple |
|---|---|---|
| `MYSQL_ROOT_PASSWORD` | Mot de passe local du compte administrateur MySQL | défini dans `.env.example` |
| `MYSQL_DATABASE` | Nom de la base créée au premier démarrage | `sales` |
| `MYSQL_USER` | Compte utilisé par l’API | `sales_app` |
| `MYSQL_PASSWORD` | Mot de passe local du compte API | défini dans `.env.example` |
| `MYSQL_HOST_PORT` | Port MySQL accessible depuis l’ordinateur | `3307` |
| `API_PORT` | Port de l’API accessible depuis l’ordinateur | `8000` |
| `DASHBOARD_PORT` | Port du tableau de bord accessible depuis l’ordinateur | `8501` |

## Sécurité

Ne poussez jamais le fichier `.env`, un mot de passe ou un jeton dans Git. Seul `.env.example`, avec des valeurs de démonstration, est versionné.
