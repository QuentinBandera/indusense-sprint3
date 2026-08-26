# Model Card — InduSense (modèle apprenant)

Les statuts autorisés sont `[mesuré]`, `[à produire]`, `[non mesuré]`,
`[à confirmer]` et `[benchmark externe]`. Toute ligne `[mesuré]` doit comporter
`preuve=chemin/relatif` vers un fichier local réel.

## 1. Niveau métier

- Finalité et utilisateurs : [à confirmer] Aider une équipe de maintenance à anticiper une panne sur les machines InduSense en estimant une probabilité de panne à partir des derniers relevés capteurs, via l'API `/predict-tabular` ; utilisateurs visés : opérateurs/mainteneurs. Périmètre à valider avec le métier.
- Décision assistée, hors périmètre et supervision humaine : [à confirmer] Le score est une aide à la décision (déclenchement d'une inspection) ; il ne déclenche aucun arrêt automatique de machine. Toute action reste validée par un opérateur humain.
- Coût des erreurs : [à produire] Aucun chiffrage du coût d'un faux négatif (panne ratée) ou d'un faux positif (inspection inutile) n'a encore été produit pour ce modèle apprenant.

## 2. Niveau technique / maintenance

- Artefact et version : [mesuré] `artifacts/models/rf.joblib` (RandomForestClassifier scikit-learn, `class_weight=balanced`), package_version=0.1.0, entraîné le 2026-06-29T08:04:33Z. preuve=artifacts/models/model_metadata.json
- Données, split temporel et empreinte : [à produire] Entraîné sur `data/raw` (échantillon starter — PAS le jeu complet) : 1896 lignes entraînables, panne_rate=10,55 % (mesuré, preuve=artifacts/models/model_metadata.json). Mais la commande `indusense train` ajuste le modèle sur 100 % de ces lignes : il n'existe aujourd'hui ni split temporel train/test, ni empreinte (hash) du jeu d'entraînement — aucune évaluation hold-out n'est produite par le pipeline actuel.
- Métriques et seuil : [à produire] Seuil de décision = 0,5 (valeur par défaut de `config.py`, confirmée dans la réponse de l'API), non calibré à partir d'une métrique. Aucune métrique (PR-AUC, F1, rappel) n'est calculée par le pipeline d'entraînement actuel.
- MLflow run_id : [à produire]
- Signature I/O : [mesuré] `TabularPredictionRequest{machine_id, readings[>=7]{timestamp, temperature in [-20,200], pressure_bar in (0,400]}}` -> `PredictionResponse{machine_id, proba_panne in [0,1], decision, model_version, threshold}`, vérifié en conditions réelles (curl + suite de tests). preuve=src/indusense/api/schemas.py
- Coût comparé CPU, RAM, GPU, durée, latence et taille : [non mesuré]
- Limites, drift, réévaluation et responsable : [à produire] Pas de suivi de drift de données (prévu modules 31-32), pas de cadence de réévaluation définie, pas de responsable nommé pour ce modèle apprenant.

## 3. Niveau conformité AI Act

- Finalité, personnes affectées et données utilisées : [à confirmer] Finalité de maintenance prédictive interne ; personnes affectées = équipe de maintenance (décision assistée uniquement) ; données utilisées = mesures capteurs (température, pression), aucune donnée personnelle identifiée.
- Risques, transparence, journalisation et supervision : [à confirmer] La décision reste systématiquement revue par un humain (aucune action automatique déclenchée) ; aucune journalisation d'audit dédiée n'existe encore (statut "Planifié v0" au module 26) ; risques et transparence restent à qualifier avec le référent conformité.
- Classification réglementaire : [à confirmer] à confirmer avec le référent conformité

## 4. Benchmark externe distinct

- Référence Marine — ne décrit pas mon modèle : [benchmark externe] XGBoost ; cible panne à 24 h ; seuil proche de 0,41 ; PR-AUC proche de 0,62 ; prévalence 16,6 %.
- Coût Marine — ne décrit pas mon modèle : [benchmark externe] frugal 202,6 s / 0,158 gCO2e ; lourd 612,8 s / 0,352 gCO2e.
