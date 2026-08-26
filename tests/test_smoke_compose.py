# [PÉDAGOGIE] ============================================================================
# [PÉDAGOGIE] FICHIER — tests/test_smoke_compose.py
# [PÉDAGOGIE] MODULE  — Sprint 3 — tests comme contrats exécutables
# [PÉDAGOGIE] RÔLE    — Décrire un invariant observable avec Arrange, Act, Assert et prévenir les
# [PÉDAGOGIE]           régressions.
# [PÉDAGOGIE] THÉORIE — un test porte sur un comportement, pas sur l'implémentation accidentelle
# [PÉDAGOGIE]           • les fixtures contrôlent l'entrée et rendent l'échec reproductible
# [PÉDAGOGIE]           • les cas limites protègent les frontières où les incidents apparaissent
# [PÉDAGOGIE] À VOIR  — Le nom du test, son entrée et son assertion doivent expliquer précisément
# [PÉDAGOGIE]           la garantie couverte.
# [PÉDAGOGIE] PIÈGE   — Un test qui dépend du réseau, de l'heure ou d'un ordre implicite peut
# [PÉDAGOGIE]           devenir instable.
# [PÉDAGOGIE] GARDE   — Toutes les lignes marquées [PÉDAGOGIE] sont des commentaires : elles
# [PÉDAGOGIE]           guident la lecture sans changer l'exécution.
# [PÉDAGOGIE] ============================================================================

"""Smoke test M28 : la stack compose repond-elle reellement ?"""

# [PÉDAGOGIE] DÉPENDANCE — __future__ : apporte une dépendance explicitement visible au lecteur.
from __future__ import annotations

import json
import os
from pathlib import Path

import requests

BASE_URL = "http://localhost:8000"


# [PÉDAGOGIE] BLOC `test_api_health_and_auth_contract` — ce test transforme un comportement
# [PÉDAGOGIE] attendu en contrat de non-régression.
# [PÉDAGOGIE] CONTRAT — entrées : aucun argument explicite ; preuve : la dernière assertion est
# [PÉDAGOGIE] l'oracle : son échec doit pointer la garantie cassée.
def test_api_health_and_auth_contract() -> None:
    """Prouver /health=200, /ready=200, prediction sans cle=401, prediction valide=200."""
    health = requests.get(f"{BASE_URL}/health", timeout=5)
    assert health.status_code == 200

    ready = requests.get(f"{BASE_URL}/ready", timeout=5)
    assert ready.status_code == 200

    payload = json.loads(Path("payload.json").read_text(encoding="utf-8"))

    without_key = requests.post(f"{BASE_URL}/predict-tabular", json=payload, timeout=5)
    assert without_key.status_code == 401

    api_key = os.environ.get("INDUSENSE_API_KEY", "dev-key")
    with_key = requests.post(
        f"{BASE_URL}/predict-tabular",
        json=payload,
        headers={"X-API-Key": api_key},
        timeout=5,
    )
    assert with_key.status_code == 200
    assert "proba_panne" in with_key.json()
