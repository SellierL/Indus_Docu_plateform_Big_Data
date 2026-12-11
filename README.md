# orders-pipeline - Léa Sellier

## 1. Objectif et responsable

Ce projet est une API qui reçoit des commandes, vérifie leurs données et enregistre celles qui respectent les règles de validation.

En cas de problème, contacter **[nom ou contact du responsable]**.

## 2. Sources, destinations, fréquence

Les clients envoient leurs commandes au format JSON à l’adresse `POST /orders`. L’API traite chaque commande dès sa réception. Elle conserve les commandes acceptées en mémoire et écrit ses journaux au format JSON.

## 3. Contrat de données et règles qualité

Une commande identifie le client et contient au moins une ligne de produit. Chaque ligne précise la référence du produit, la quantité commandée et le prix unitaire. Si la devise est absente, l’API utilise l’euro (`EUR`).

L’API rejette une commande si elle est vide, si l’une de ses lignes contient une quantité inférieure à `1` ou un prix négatif, ou si la devise est incompatible. Les devises acceptées sont `EUR`, `USD` et `XOF`.

Le [contrat de données](docs/index.md) détaille les champs attendus et donne un exemple de commande.

## 4. Lancer, tester, déployer

Pour démarrer l’API, ouvrir le dépôt dans **GitHub Codespaces** et lancer cette commande depuis la racine du projet.

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Une fois l’API démarrée, ouvrir le port **8000** depuis l’onglet **Ports** et ajouter `/docs` à l’adresse fournie par GitHub. Swagger permet alors d’envoyer une commande et de lire la réponse directement dans le navigateur.

Dans un deuxième terminal du Codespace, exécuter les tests et vérifier que la documentation se construit correctement.

```bash
python -m pytest
mkdocs build --strict
```

Pour feuilleter la documentation dans le navigateur, lancer `mkdocs serve -a 0.0.0.0:8001`, puis ouvrir le port **8001** depuis l’onglet **Ports**.

## 5. Exploitation

Pour vérifier l’état de l’API, appeler `GET /health` dans Swagger. Une réponse `200 OK` avec `"paused": false` indique que le pipeline est actif.

Si une commande reçoit un `503` avec le message `pipeline en pause`, reprendre le traitement avec `POST /admin/pause/false`. Vérifier ensuite que `GET /health` indique `"paused": false`, puis renvoyer la commande.

Le [schéma d’architecture et les étapes d’exploitation](docs/architecture.md) décrivent le parcours d’une commande et la procédure de reprise.