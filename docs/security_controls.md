# Matrice de controles M26

| Controle | Preuve testee | Etat | Limite connue | Action suivante |
|---|---|---|---|---|
| Cle API / 401 | `tests/test_api.py::test_missing_api_key_returns_401` | Implemente | Cle unique et statique (`INDUSENSE_API_KEY`), partagee par tous les appelants : pas de cle par client, pas de rotation. | Introduire plusieurs cles/scopes et une procedure de rotation. |
| Validation / 422 | `tests/test_api.py::test_insufficient_readings_returns_422`, `tests/test_api.py::test_predict_invalid_machine_id_returns_422` | Implemente | Bornes physiques fixes (temperature/pression, historique >= 7 releves) ; pas de detection d'anomalie statistique sur des valeurs plausibles mais aberrantes. | Ajouter un controle de plausibilite/drift si le besoin metier le justifie. |
| Rate limit / 429 | `tests/test_security.py::test_rate_limit_blocks_after_limit` | Implemente | Etat du limiteur en memoire, par processus : ne tient pas en multi-instances ni apres redemarrage. | Migrer vers un store partage (Redis) en production. |
| Taille du corps / 413 | `tests/test_security.py::test_payload_too_large_returns_413` | Implemente | Controle declaratif (lit `Content-Length` annonce), pas un comptage effectif des octets recus : un client chunked/menteur peut le contourner. | Comptage effectif au niveau ASGI, et/ou limite posee au reverse-proxy. |
| Audit logging | Aucun test dedie actuellement. | Planifie v0 | Aucune trace structuree des acces/predictions ; le middleware `X-Request-ID` correle une requete a sa reponse mais n'est pas un journal d'audit. | Definir l'evenement structure (sans cle, sans payload, sans PII) et son test dedie. |

Ne jamais marquer un controle « implemente » sans test rejouable. Ne jamais
coller de cle ou de valeur de `.env` dans cette matrice.
