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

Le job `orders_batch.py` lit les commandes du fichier `orders.jsonl`. Il réutilise les règles de validation de l’API, fournies dans l’archive `orders_app.zip`, puis affiche un bilan des commandes valides et des rejets.

```mermaid
flowchart TD
  C["Terminal du Codespace"] -->|spark-submit| M

  subgraph S["Cluster Spark"]
    M["Master"]
    W1["Worker 1"]
    W2["Worker 2"]

    M -->|alloue les ressources| W1
    M -->|alloue les ressources| W2
  end
```

### Lancer le traitement

Depuis le terminal du Codespace, avec le cluster démarré :

```bash
docker compose exec spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 --py-files /build/orders_app.zip /jobs/orders_batch.py --input /data/orders.jsonl --job-id tp2
```

Le résultat s’affiche dans le terminal sur la ligne `RESULT`. Lors de l’essai, Spark a traité **200 000 commandes**, dont **179 895 valides**. Le même résultat a été obtenu avec un seul worker actif.