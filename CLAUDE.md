# SMART ENVIRONMENT CHAD
## Objectif : plateforme web publique de collecte, analyse et prévision de données
environnementales au Tchad (eau potable, assainissement, hygiène si possible). Projet de
fin d'études, génie informatique, INSTA, présenté devant un jury.
## Stack : Python, Streamlit, Requests, Pandas, NumPy, SQLite, Plotly, scikit-learn,
ReportLab, Pytest, Git/GitHub. Windows + VS Code. Exclus : PostgreSQL, FastAPI,
application mobile native, cartographie avancée.
## Sources de données : JMP (OMS/UNICEF) via la Banque mondiale et l'UN SDG API ; import
CSV, Excel, JSON.
## Règles fonctionnelles : interface fr/ar/en (modules/i18n) ; connexion st.login()
(Google, Microsoft) ; PDF téléchargeable après analyse ; PDF jamais en arabe.
Les outils de sécurité produisent des constats, jamais de correction automatique ; chaque correction est un commit séparé avec un test.
Langue active : st.session_state['lang'] (fr, ar, en). Tout texte visible passe par
modules.i18n.t(key, lang) ; les clés doivent exister dans fr.json, ar.json et en.json (test dans tests/test_i18n.py).
Chaque page appelle modules.ui.layout.setup_page(title_key) en premier : elle configure la page, affiche le sélecteur de langue (clé de widget 'lang') et le CSS RTL.
Navigation : app.py est le routeur (st.navigation) ; chaque page appelle setup_page(title_key) en premier ; les données passent par modules.ui.data.get_observations(lang) ; le CSS commun est dans modules/ui/style.py (couleurs de config/theme.py uniquement).
Le thème du tableau de bord est la clé de session 'dashboard_theme' (widget radio) : l'accueil la renseigne avant st.switch_page.
Graphiques : toute figure Plotly passe par modules.ui.charts.style_figure(figure, lang, percent) et st.plotly_chart(..., config=PLOT_CONFIG). Opérations longues : with modules.ui.loading.loading(message). Ne pas utiliser st.spinner.
Projection : modules/analysis/forecast.py. Toujours présentée comme projection de tendance, jamais comme prédiction ; afficher t('projection_note') à côté. L'intervalle de prédiction sous-estime l'incertitude réelle (valeurs JMP déjà lissées par un modèle).
Les pages qui lisent les données appellent ensure_dataset() si la base est absente ; les tests ne doivent jamais utiliser le réseau (fixture _no_network, ou mock des fonctions fetch_all).
Fichiers utilisateur : modules/analysis/importer.py (limites MAX_BYTES et MAX_ROWS), jamais écrits sur disque ; toute erreur d'import est un ImportDataError dont le code est une clé i18n import_error_<code> ; tests avec données fictives.
PDF : modules/reports/pdf.py, langues fr et en uniquement ; tout texte provenant de l'utilisateur passe par _safe() ; aucune couleur en dur.
Dans modules/reports/pdf.py : _safe() uniquement pour le texte des Paragraph, _plain() pour cellules de tableau en texte simple, légendes, chaînes de dessin et canvas. Contrôle visuel : .\.venv\Scripts\python.exe tools\make_sample_pdf.py puis ouvrir data/samples/sample_report_fr.pdf.
Authentification : modules/ui/auth.py. Toute page protégée appelle require_login(lang) tout de suite après son titre (fermée par défaut si la connexion n'est pas configurée). Secrets dans .streamlit/secrets.toml (jamais commité ; modèle : .streamlit/secrets.toml.example). Les tests ne font jamais de vraie connexion : ils remplacent modules.ui.auth.is_logged_in et configured_providers.
Contournement local : modules.ui.auth.dev_bypass_active() (variable SMART_ALLOW_DEV_BYPASS=1 ET Host localhost/127.0.0.1). Ne jamais définir cette variable dans la configuration d'un serveur ou d'une CI.
Contournement local : exige SMART_ALLOW_DEV_BYPASS=1 ET un serveur lié à localhost.
Le contournement local ne fait pas confiance à l'en-tête Host seul : tout en-tête de reverse proxy le désactive.
Données : les pages passent par modules.ui.data.get_observations ; si les sources sont injoignables, bootstrap.ensure_dataset_or_snapshot utilise data/snapshot/ (rafraîchir avec tools/build_dataset.py --snapshot). Dépendances : requirements.txt (exécution, bornées) et requirements-dev.txt (tests). Gardes : tests/test_code_guards.py. Déploiement : docs/DEPLOIEMENT.md.
## Design : premium et professionnel ; couleurs uniquement dans config/theme.py ;
images via modules/ui/images.py ; originaux dans docs/images_originales/, versions
optimisées dans static/images/ (script tools/optimize_images.py).
Avant toute modification de l'interface, respecter le plan validé de docs/DESIGN.md ;
ne pas coder de changement d'interface avant validation explicite.
## Conventions : type hints et docstring courte ; une fonction = une responsabilité ;
textes visibles uniquement via i18n ; aucun secret dans le code (.env) ; chaque calcul
de données a un test ; ne jamais inventer de données, toute valeur affichée vient d'une
source citée.
Tests navigateur : `.\.venv\Scripts\pytest.exe -m e2e` ; captures :
`.\.venv\Scripts\python.exe tools\capture_screenshots.py` (sortie dans
`data/samples/screenshots/`, non versionnée).
## Structure :
```text
.
├── .env.example
├── .gitignore
├── .github/
│   └── workflows/
│       └── tests.yml
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── .vscode/
│   ├── extensions.json
│   ├── launch.json
│   ├── settings.json
│   └── tasks.json
├── app.py
├── assets/
│   └── favicon.png
├── config/
│   ├── __init__.py
│   └── theme.py
├── data/
│   ├── processed/.gitkeep
│   ├── raw/.gitkeep
│   ├── samples/.gitkeep
│   └── snapshot/
│       ├── snapshot_meta.json
│       └── wash_chad_snapshot.csv
├── docs/
│   ├── DATA_SOURCES.md
│   ├── DEPLOIEMENT.md
│   ├── DECISIONS.md
│   ├── favicon_apercu_32.png
│   └── images_originales/
│       ├── banner_importation.jpg
│       ├── banner_rapports.jpg
│       ├── bg_accueil.jpg
│       ├── bg_connexion.jpg
│       ├── favicon.jpg
│       ├── illus_assainissement.jpg
│       ├── illus_donnees_insuffisantes.jpg
│       ├── illus_eau.jpg
│       ├── illus_hygiene.jpg
│       └── logo_symbole.jpg
├── models/.gitkeep
├── modules/
│   ├── __init__.py
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── bootstrap.py
│   │   ├── catalog.py
│   │   ├── dataset.py
│   │   ├── forecast.py
│   │   ├── indicators.py
│   │   ├── importer.py
│   │   └── quality.py
│   ├── i18n/
│   │   ├── __init__.py
│   │   ├── ar.json
│   │   ├── en.json
│   │   └── fr.json
│   ├── reports/
│   │   ├── __init__.py
│   │   └── pdf.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── sdg.py
│   │   ├── storage.py
│   │   └── worldbank.py
│   └── ui/
│       ├── __init__.py
│       ├── auth.py
│       ├── charts.py
│       ├── data.py
│       ├── images.py
│       ├── layout.py
│       ├── loading.py
│       └── style.py
├── pages/
│   ├── 0_home.py
│   ├── 1_dashboard.py
│   ├── 2_import.py
│   └── .gitkeep
├── pytest.ini
├── README.md
├── requirements-dev.txt
├── requirements.txt
├── static/
│   └── images/
│       ├── banner_importation.jpg
│       ├── banner_rapports.jpg
│       ├── bg_accueil.jpg
│       ├── bg_connexion.jpg
│       ├── favicon.png
│       ├── illus_assainissement.png
│       ├── illus_donnees_insuffisantes.png
│       ├── illus_eau.png
│       ├── illus_hygiene.png
│       └── logo_symbole.png
├── tests/
│   ├── test_app.py
│   ├── test_auth.py
│   ├── test_bootstrap.py
│   ├── test_catalog.py
│   ├── test_code_guards.py
│   ├── test_dashboard.py
│   ├── test_dataset.py
│   ├── test_forecast.py
│   ├── test_indicators.py
│   ├── test_i18n.py
│   ├── test_import_page.py
│   ├── test_importer.py
│   ├── test_i18n_keys.py
│   ├── test_pdf.py
│   ├── test_quality.py
│   ├── test_requirements.py
│   ├── test_sdg.py
│   ├── test_smoke.py
│   ├── test_streamlit_config.py
│   ├── test_storage.py
│   ├── test_theme_consistency.py
│   ├── test_charts.py
│   ├── test_ui_style.py
│   └── test_worldbank.py
└── tools/
    ├── build_dataset.py
    ├── check_apis.py
    ├── check_sdg.py
    ├── inspect_samples.py
    ├── make_sample_pdf.py
    ├── optimize_images.py
    └── validate_dataset.py
```
## Commandes
Lancer l'application : `.\.venv\Scripts\streamlit.exe run app.py`
Lancer les tests : `.\.venv\Scripts\pytest.exe`
CI : .github/workflows/tests.yml (pytest, Linux, Python 3.11). Les tests ne doivent jamais utiliser le réseau ni dépendre de data/processed.
Reconstruire le jeu de données : `.\.venv\Scripts\python.exe tools\build_dataset.py`
Contrôler la cohérence des données : `.\.venv\Scripts\python.exe tools\validate_dataset.py`
Optimiser les images : `.\.venv\Scripts\python.exe tools\optimize_images.py`

## État d'avancement
- [x] Squelette du projet, thème centralisé, images optimisées, tests de base
- [x] Étape 1 : jeu de données unifié du Tchad (Banque mondiale + UN SDG API) en SQLite ; reconstruction : .\.venv\Scripts\python.exe tools\build_dataset.py
- [~] Étape 2 : i18n, accueil, tableau de bord et connexion (code, page d'import protégée) faits ; identifiants Google et Microsoft à configurer
- [x] Étape 3 : import, nettoyage et indicateurs faits (modules/analysis/importer.py, pages/2_import.py)
- [x] Étape 4 : graphiques Plotly historiques et projection de tendance faits (pages/1_dashboard.py, modules/analysis/forecast.py)
- [~] Étape 5 : export PDF de l'analyse importée fait (modules/reports/pdf.py) ; PDF du tableau de bord Tchad à faire
