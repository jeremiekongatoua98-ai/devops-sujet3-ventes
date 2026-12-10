# Plateforme de tableau de bord des ventes

> **État du projet : démarrage.** Ce dépôt contient actuellement l’arborescence de départ. Les services et leurs commandes de lancement restent à construire et à documenter avec le groupe.

## Objectif

Construire une plateforme de tableau de bord des ventes qui prédit les ventes de la semaine suivante. Le projet doit pouvoir être reconstruit sur une autre machine et surveiller ses services, afin de détecter une panne ou une dérive avant que les utilisateurs ne la constatent.

## Architecture prévue

- **Tableau de bord** : application Streamlit.
- **API de prévision et base de données** : à préciser avec le groupe.
- **Démarrage local** : Docker Compose.
- **Infrastructure** : Terraform avec le fournisseur Docker, puis déploiement Kubernetes avec sondes de santé.
- **Observabilité** : Prometheus et Grafana, avec une alerte lorsqu’un Pod est arrêté.
- **Données et modèles** : DVC pour versionner les données et MLflow pour suivre et comparer les modèles.

Cette architecture décrit l’objectif du sujet. Elle ne signifie pas que ces composants sont déjà configurés dans le dépôt.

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
README.md
```

## Reconstruction

Les prérequis, variables d’environnement et commandes exactes seront ajoutés après la mise en place de Docker Compose, de l’API, de la base et de la récupération des données. Les instructions finales devront permettre de reconstruire la plateforme depuis un clone propre du dépôt.

## Sécurité

Ne placez aucun mot de passe, jeton ou autre secret dans le dépôt. Les variables nécessaires seront documentées avec des valeurs d’exemple dans un fichier `.env.example`, sans vraie valeur secrète.
