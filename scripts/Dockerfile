# Image d'entraînement : mêmes versions pour toute l'équipe, sans rien installer sur le poste.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /work
COPY requirements-train.txt .
RUN pip install --no-cache-dir -r requirements-train.txt
