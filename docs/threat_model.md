# Threat model InduSense — M26

## Actifs a proteger

- Le modele entraine (`artifacts/models/rf.joblib` + `model_metadata.json`) : propriete intellectuelle, base de toute prediction.
- Les donnees capteurs et incidents (temperature, pression, releves d'incidents) : donnees industrielles sensibles pour l'entreprise.
- La cle API (`INDUSENSE_API_KEY`) : seul mecanisme d'authentification actuel.
- La disponibilite du service `/predict-tabular` (et `/predict-image`) pour les utilisateurs legitimes (equipe maintenance).

## Frontieres de confiance

- **Internet/client <-> API FastAPI** : frontiere non fiable par defaut ; tout appelant est anonyme jusqu'a validation de `X-API-Key`.
- **API <-> disque local** : le modele et ses metadonnees sont lus au demarrage (`lifespan`), jamais reecrits par une requete.
- **API <-> pipeline de donnees** (`build_dataset`, `add_temporal_features`, hors API, modules 23/29) : les CSV bruts sont une frontiere distincte, alimentee hors ligne, pas par une requete HTTP.

## Menaces STRIDE

| Menace | Scenario concret | Impact | Controle existant | Risque residuel | Action |
|---|---|---|---|---|---|
| Usurpation (Spoofing) | Un client sans cle API (ou avec une cle devinee) appelle `/predict-tabular` en se faisant passer pour un service autorise. | Acces non autorise au modele et a ses predictions. | `require_api_key` -> 401 si absente/invalide (preuve : `tests/test_api.py::test_missing_api_key_returns_401`). | Cle unique et statique, partagee par tous les appelants : pas de cle par client, pas de rotation. | Introduire plusieurs cles/scopes et une procedure de rotation. |
| Alteration (Tampering) | Un payload avec des valeurs hors bornes physiques (temperature/pression) ou un historique insuffisant pollue le calcul de features. | Prediction faussee ou erreur silencieuse. | Validation Pydantic stricte (bornes, `min_length=7`) -> 422 (preuve : `tests/test_api.py::test_insufficient_readings_returns_422`, `test_predict_invalid_machine_id_returns_422`). | Bornes physiques fixes ; pas de detection d'anomalie statistique (ex. capteur qui derive dans les bornes autorisees). | Ajouter un controle de plausibilite/drift si le besoin metier le justifie (rejoint le module 31). |
| Repudiation (deni d'action) | Un appelant nie avoir declenche une prediction ou une alerte ; aucune trace exploitable pour enqueter. | Impossible de reconstituer qui a fait quoi, quand. | Aucun aujourd'hui : le middleware `X-Request-ID` correle une requete a sa reponse, mais n'est pas un journal d'audit persistant. | Aucune journalisation structuree des acces/predictions. | Audit logging **Planifie v0** (evenement structure, sans cle/payload/PII, + test dedie). |
| Fuite d'information (Information disclosure) | Un message d'erreur, un log applicatif ou une reponse renvoie la cle API, le payload complet ou des donnees capteurs sensibles. | Fuite de secrets ou de donnees industrielles. | Reponses d'erreur volontairement generiques (401/422/413/429 ne renvoient pas le payload) ; aucune cle ni payload loggue par defaut dans le code actuel. | Pas de test automatique verrouillant la non-fuite dans les logs applicatifs (mentionne comme extension TD avance, non joue ici). | Ajouter le test de non-divulgation des logs (`tests/test_logs_no_sensitive_data.py`, TD avance du module 26). |
| Deni de service (Denial of service) | Un client (ou un attaquant) inonde l'API de requetes, ou envoie un corps de requete enorme. | API indisponible pour les utilisateurs legitimes, cout d'infrastructure. | `rate_limit_dependency` -> 429 au-dela de 60 req/min/IP (preuve : `tests/test_security.py::test_rate_limit_blocks_after_limit`) ; `limit_body_size` -> 413 au-dela de 64 Ko (preuve : `tests/test_security.py::test_payload_too_large_returns_413`). | Rate limit en memoire, par processus : ne tient pas en multi-instances ni apres redemarrage ; limite de taille declarative (lit `Content-Length` annonce, pas un comptage effectif des octets recus). | Migrer l'etat du rate limit vers un store partage (Redis) en prod ; ajouter un comptage effectif au niveau ASGI ou une limite au reverse-proxy. |
| Elevation de privilege | Un appelant authentifie tente d'obtenir un acces plus large que celui prevu (ex. un futur endpoint d'administration). | Acces a des fonctions non prevues pour ce role. | Hors perimetre actuel : une seule cle API statique, pas de notion de role. | Aucun modele de role n'existe encore. | A traiter si des roles/permissions differencies sont introduits (hors socle M26). |

## Hors perimetre et hypotheses

- Le pipeline d'ingestion des donnees brutes (CSV capteurs/incidents) n'est pas expose par HTTP : son empoisonnement eventuel est traite comme un risque data (modules 23/29), pas comme une menace API.
- On suppose que le reseau entre le client et l'API est deja proteg par TLS en production (hors socle pedagogique local, ou l'API tourne en HTTP simple sur `localhost`).
- L'audit logging, le multi-cle/scopes et le rate limit partage (Redis) sont des ameliorations identifiees mais **non implementees** dans ce socle M26 : elles restent des actions suivantes, jamais presentees comme acquises.
