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