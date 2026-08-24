# Strategie de versioning — InduSense

| Objet | Source de verite | Identifiant/version | Stockage | Preuve de restauration |
|---|---|---|---|---|
| Code | Historique Git | Hash de commit (`git rev-parse HEAD`) | Git (GitHub) | `git checkout <sha>` puis `uv run pytest -q` vert sur ce commit |
| Donnees | Pointeur `.dvc` versionne dans Git | Empreinte md5 du fichier (dans `*.dvc`) | DVC, remote `localstore` (`../dvc-store`, hors depot) | `dvc pull` puis `dvc status` -> "up to date" |
| Modele | `artifacts/models/rf.joblib` + `model_metadata.json` | Empreinte md5 DVC + `package_version`/`created_at`/`random_seed` dans les metadata | DVC (aujourd'hui) ; registry MLflow prevu pour le cycle de vie (Staging/Production) | `dvc pull` restaure l'artefact ; `model_metadata.json` permet de verifier qu'il correspond au run attendu |
| Secrets | `.env` local | Jamais dans Git | `.env` gitignore en local, GitHub Actions secrets en CI | `git status --short` ne montre jamais `.env` ; `git check-ignore .env` renvoie `.env` |

## Questions a trancher

1. **Quel commit produit quel modele ?** Le commit qui modifie `src/indusense/models/` ou les donnees gold, associe au `package_version` et a l'empreinte md5 du gold enregistres dans `model_metadata.json` au moment de l'entrainement (`uv run indusense train`).
2. **Quelle empreinte identifie le Gold utilise ?** L'empreinte md5 stockee dans `data/gold/gold_dataset.csv.dvc` : si le CSV change d'un octet, cette empreinte change et `dvc status` le signale.
3. **Comment rejouer un run sans modifier `uv.lock` ?** Toujours utiliser `uv sync --frozen` (jamais `uv add`/`uv sync` sans `--frozen`) : l'environnement est reconstruit a l'identique depuis le lock deja resolu, sans jamais le muter.
4. **Comment restaurer code, donnees et modele ensemble ?** `git checkout <sha>` restaure le code (et les pointeurs `.dvc` a cet instant), puis `dvc pull` restaure les fichiers lourds correspondants (donnees + modele) depuis le remote `localstore`.
