# orders-pipeline

<!-- TP1 : complétez chaque section à partir du code (app/main.py, app/transform.py) et de Swagger (/docs). -->

## Contrat de données

L’API reçoit une commande au format JSON. Le champ **items** contient les lignes de la commande. Par exemple, **items[].qty** désigne la quantité d’un produit sur une ligne.

| Champ | Type | Règle ou valeur par défaut |
| --- | --- | --- |
| **order_id** | Texte | Obligatoire. Identifiant de la commande |
| **customer_id** | Texte | Obligatoire. Identifiant du client |
| **currency** | Texte | Facultatif. Vaut **EUR** si le champ est absent. Les devises acceptées sont **EUR**, **USD** et **XOF** |
| **items** | Liste d’objets | Obligatoire. La commande doit contenir au moins une ligne |
| **items[].sku** | Texte | Obligatoire. Référence du produit |
| **items[].qty** | Entier | Obligatoire. La quantité minimale est **1** |
| **items[].unit_price** | Nombre décimal | Obligatoire. Le prix unitaire peut être égal à **0** |

## Exemple de requête - retour 201

Cette commande `curl`, générée par Swagger, envoie une commande au format JSON à l’API via `POST /orders`. Le client **CUST-42** commande deux exemplaires du produit **SKU-001** à 19,90 € l’unité. L’API doit répondre **201** avec un total de **39,80 €** et un nombre de lignes égal à **1**.

```bash
curl -X 'POST' \
  'https://super-space-guide-r44pxx4qqjvw3pqvx-8000.app.github.dev/orders' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "order_id": "ORD-1001",
  "customer_id": "CUST-42",
  "currency": "EUR",
  "items": [
    {
      "sku": "SKU-001",
      "qty": 2,
      "unit_price": 19.9
    }
  ]
}'
```

## Exemple de commande rejetée - retour 422

Cette requête reprend la commande précédente avec une liste `items` vide. Le JSON est valide, mais la commande doit contenir au moins une ligne.

```bash
curl -X 'POST' \
  'https://super-space-guide-r44pxx4qqjvw3pqvx-8000.app.github.dev/orders' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "order_id": "ORD-1001",
    "customer_id": "CUST-42",
    "currency": "EUR",
    "items": []
  }'
```

Lorsque le pipeline est actif, l’API renvoie le code HTTP **422** et indique le motif du rejet.

```json
{
  "detail": "commande sans ligne"
}
```

## Exemple de commande avec le pipeline en pause - retour 503

Dans Swagger, mettre le pipeline en pause avec `POST /admin/pause/true`, puis renvoyer la commande valide du premier exemple avec `POST /orders`.

L’API répond **503 - Service indisponible**. La commande est valide, mais le pipeline est en pause.

```json
{
  "detail": "pipeline en pause"
}
```

Pour reprendre le traitement après le test, exécuter `POST /admin/pause/false` dans Swagger.

## Réponses

| Code | Signification |
| --- | --- |
| **201** | La commande est acceptée et enregistrée en mémoire. La réponse contient notamment le total et le nombre de lignes |
| **422** | Les données envoyées sont invalides. Le champ **detail** indique l’erreur, par exemple si le champ **items** est absent ou si la liste est vide |
| **503** | Le pipeline est en pause. Même une commande valide est refusée avec le message `pipeline en pause` |

## Règles de rejet

<!-- Une ligne par règle. Source : fonction clean_order() dans app/transform.py -->

- La liste **items** est vide. Le motif est `commande sans ligne`
- Une ligne contient une quantité inférieure ou égale à zéro, ou un prix unitaire négatif. Le motif est `quantité ou prix invalide`
- La devise, une fois convertie en majuscules, ne fait pas partie des devises acceptées (**EUR**, **USD**, **XOF**). Par exemple, `"eur"` est accepté et `"GBP"` est rejeté avec le motif `devise non supportée : GBP`