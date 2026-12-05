# SMART ENVIRONMENT CHAD

## Présentation

SMART ENVIRONMENT CHAD est une plateforme web publique de collecte, d'analyse et
de suivi des données environnementales au Tchad, notamment sur l'eau potable,
l'assainissement et l'hygiène. Ce projet de fin d'études en génie informatique
est réalisé à l'INSTA.

## Fonctionnalités

- Tableau de bord public avec historique et projection de tendance jusqu'en 2030.
- Import de fichiers CSV, Excel et JSON, nettoyage avec rapport, calcul
  d'indicateurs et export PDF, réservés aux utilisateurs connectés.
- Interface en français, arabe et anglais.
- Rapports PDF disponibles en français ou en anglais.

## Sources de données et limites

Les données JMP de l'OMS et de l'UNICEF sont obtenues via la Banque mondiale et
l'UN SDG API. Les deux sources servent les mêmes estimations JMP sur les années
communes : elles ne constituent pas une confirmation indépendante.

Les valeurs sont des estimations modélisées, et non des mesures annuelles. Les
sources ne fournissent pas d'intervalle d'incertitude. La projection affichée est
une projection de tendance, pas une prévision ; les valeurs JMP sont déjà
lissées par un modèle et l'incertitude réelle est donc sous-estimée par
l'intervalle affiché.

La base unifiée contient les niveaux national, urbain et rural, sans données
sous-nationales. Les détails et limites des sources sont décrits dans
`docs/DATA_SOURCES.md`.

## Installation sous Windows

Dans PowerShell, depuis la racine du projet :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

requirements.txt contient seulement les dépendances d'exécution.

## Lancement

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

La base SQLite est construite automatiquement lors de sa première utilisation
si elle est absente. Pour la reconstruire manuellement :

```powershell
.\.venv\Scripts\python.exe tools\build_dataset.py
```

## Tests

```powershell
.\.venv\Scripts\pytest.exe
.\.venv\Scripts\pytest.exe -m e2e
.\.venv\Scripts\python.exe tools\capture_screenshots.py
```

Les tests ne doivent pas utiliser le réseau ni dépendre du jeu de données généré.

## Déploiement

Les étapes de mise en ligne sont décrites dans [`docs/DEPLOIEMENT.md`](docs/DEPLOIEMENT.md).

## Configuration de la connexion

Créez `.streamlit/secrets.toml` à partir de
`.streamlit/secrets.toml.example`. Ce fichier contient des secrets et ne doit
jamais être commité. Les fournisseurs prévus sont Google puis Microsoft.

Dans la configuration OIDC, l'adresse de redirection doit se terminer par
`/oauth2callback`.

Pour essayer les pages protégées sur sa propre machine sans configurer de fournisseur, définir la variable d'environnement SMART_ALLOW_DEV_BYPASS à 1 (PowerShell : `$env:SMART_ALLOW_DEV_BYPASS = "1"` avant de lancer Streamlit) et ouvrir l'application via localhost. Le contournement n'agit que si les deux conditions sont réunies ; il ne doit jamais être activé sur un serveur. Le contournement est refusé si la requête porte un en-tête de reverse proxy (X-Forwarded-For, X-Forwarded-Host, X-Real-IP, Forwarded). Le contrôle de l'adresse n'est qu'une protection supplémentaire : la vraie protection est de ne jamais définir la variable sur un serveur.

## Architecture

- `config/` — thème centralisé.
- `app.py` — routeur de navigation avec `st.navigation`.
- `data/` — données brutes, traitées et échantillons ; les données traitées ne
  sont pas versionnées.
- `docs/` — sources de données, décisions et images originales.
- `modules/analysis/` — construction du jeu de données, nettoyage, indicateurs
  et projection de tendance.
- `modules/i18n/` — traductions française, arabe et anglaise.
- `modules/reports/` — génération des rapports PDF.
- `modules/services/` — accès aux API et stockage SQLite.
- `modules/ui/` — authentification, images et mise en page.
- `pages/` — pages d'accueil, tableau de bord et import.
- `static/images/` — images optimisées utilisées par l'application.
- `tests/` — tests automatisés.
- `tools/` — scripts de construction, contrôle et optimisation.

## Décisions de conception

Les choix techniques et fonctionnels sont consignés dans
[`docs/DECISIONS.md`](docs/DECISIONS.md).

## Limites connues

- Les caractères non latins des données utilisateur sont remplacés par `?` dans
  les PDF.
- Le format attendu des fichiers importés reste une hypothèse à confirmer avec
  les utilisateurs cibles.
