# Architecture

```mermaid
flowchart LR
  C[Clients] -->|POST /orders| A[API]
  A -->|commandes valides| S[(Stockage en mémoire)]
  A -->|journaux JSON| L[Journaux]
```

## Exploitation

### Démarrer l’API

Depuis la racine du projet, lancer la commande suivante et laisser le serveur tourner

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Vérifier la santé de l’API

Dans le Codespace, ouvrir le port **8000** depuis l’onglet **Ports**, puis ajouter `/docs` à l’adresse ouverte. Dans Swagger, ouvrir **GET /health**, puis cliquer sur **Try it out** et **Execute**.

La réponse attendue est **200 OK**. Le champ `paused` vaut `false` quand le pipeline est actif et `true` quand il est en pause

### Réagir à une réponse 503

Si **POST /orders** renvoie **503** avec le message `pipeline en pause`, ouvrir **POST /admin/pause/{state}** dans Swagger. Cliquer sur **Try it out**, choisir `false` pour `state`, puis cliquer sur **Execute**.

Relancer **GET /health** pour vérifier que `paused` vaut `false`, puis renvoyer la commande avec **POST /orders**. Une commande valide reçoit le code **201**

## Traitement batch

Le job `orders_batch.py` lit les commandes dans `data/orders.jsonl`. Les workers appliquent les règles de `clean_order()`, fournies dans l’archive `orders_app.zip`. Le job affiche ensuite le nombre de commandes valides et les rejets par motif.

```mermaid
flowchart TD
  C["Terminal du Codespace"] -->|spark-submit| D

  subgraph S["Cluster Spark sous Docker Compose"]
    D["Driver : orders_batch.py"]
    M["Master Spark"]
    W1["Worker 1"]
    W2["Worker 2"]

    D -->|demande de ressources| M
    M -->|alloue les ressources| W1
    M -->|alloue les ressources| W2
    D -->|envoie les tâches aux exécuteurs| W1
    D -->|envoie les tâches aux exécuteurs| W2
  end
```

Dans ce TP, le driver et le master s’exécutent dans le même conteneur. Le driver organise le calcul et le master attribue les ressources disponibles sur les workers.

### Soumettre le job

Depuis le terminal du Codespace, à la racine du dépôt, lancer la commande suivante une fois le cluster démarré et les fichiers préparés.

```bash
docker compose exec spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 --py-files /build/orders_app.zip /jobs/orders_batch.py --input /data/orders.jsonl --job-id tp2
```

La ligne `RESULT` affiche le bilan dans le terminal. Lors de l’essai sur le cluster, le job a traité **200 000 commandes**, dont **179 895 valides**. Les **20 105 rejets** se répartissent entre **9 988 devises non supportées** et **10 117 commandes sans ligne**. Le résultat est resté identique avec un seul worker actif.

L’exécution est aussi visible dans **Completed Applications** sur l’interface du master Spark, accessible depuis le port **8080** du Codespace.