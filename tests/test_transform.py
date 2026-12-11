"""Tests unitaires des règles métier (app/transform.py)."""

import pytest

from app.transform import InvalidOrder, clean_order


def test_cas_nominal():
    commande = {
        "order_id": "A1",
        "customer_id": "C1",
        "currency": "EUR",
        "items": [{"sku": "S", "qty": 2, "unit_price": 5.0}],
    }

    assert clean_order(commande).total == 10.0

def test_devise_inconnue_rejetee():
    commande = {
        "order_id": "A1",
        "customer_id": "C1",
        "currency": "GBP",
        "items": [{"sku": "S", "qty": 2, "unit_price": 5.0}],
    }

    with pytest.raises(InvalidOrder, match="devise non supportée : GBP"):
        clean_order(commande)


def test_quantite_nulle_rejetee():
    commande = {
        "order_id": "A1",
        "customer_id": "C1",
        "currency": "EUR",
        "items": [{"sku": "S", "qty": 0, "unit_price": 5.0}],
    }

    with pytest.raises(InvalidOrder, match="quantité ou prix invalide"):
        clean_order(commande)