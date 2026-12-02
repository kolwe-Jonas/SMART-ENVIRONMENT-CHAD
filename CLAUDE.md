# SMART ENVIRONMENT CHAD
## Objectif : plateforme web publique de collecte, analyse et prévision de données
environnementales au Tchad (eau potable, assainissement, hygiène si possible). Projet de
fin d'études, génie informatique, INSTA, présenté devant un jury.
## Stack : Python, Streamlit, Requests, Pandas, NumPy, SQLite, Plotly, scikit-learn,
ReportLab, Pytest, Git/GitHub. Windows + VS Code. Exclus : PostgreSQL, FastAPI,
application mobile native, cartographie avancée.
## Sources de données : API JMP (OMS/UNICEF), Banque mondiale, portail ODD 6 ; import
CSV, Excel, JSON.
## Règles fonctionnelles : interface fr/ar/en (modules/i18n) ; connexion st.login()
(Google, Microsoft) ; PDF téléchargeable après analyse ; PDF jamais en arabe.
## Design : premium et professionnel ; couleurs uniquement dans config/theme.py ;
images via modules/ui/images.py ; originaux dans docs/images_originales/, versions
optimisées dans static/images/ (script tools/optimize_images.py).
## Conventions : type hints et docstring courte ; une fonction = une responsabilité ;
textes visibles uniquement via i18n ; aucun secret dans le code (.env) ; chaque calcul
de données a un test ; ne jamais inventer de données, toute valeur affichée vient d'une
source citée.
## Structure :
```text
.
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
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
│   └── samples/.gitkeep
├── docs/
│   ├── DATA_SOURCES.md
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
│   ├── analysis/__init__.py
│   ├── i18n/
│   │   ├── __init__.py
│   │   ├── ar.json
│   │   ├── en.json
│   │   └── fr.json
│   ├── reports/__init__.py
│   ├── services/__init__.py
│   └── ui/
│       ├── __init__.py
│       └── images.py
├── pages/.gitkeep
├── pytest.ini
├── README.md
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
│   ├── test_smoke.py
│   └── test_theme_consistency.py
└── tools/
    └── optimize_images.py
```
## État d'avancement : [ ] Étape 1 : tester les trois API et constituer un premier
jeu de données réel pour le Tchad.

## Commandes
Lancer l'application : `.\.venv\Scripts\streamlit.exe run app.py`
Lancer les tests : `.\.venv\Scripts\pytest.exe`
Optimiser les images : `.\.venv\Scripts\python.exe tools\optimize_images.py`

## État d'avancement
- [x] Squelette du projet, thème centralisé, images optimisées, tests de base
- [ ] Étape 1 : tester les trois API (JMP, Banque mondiale, ODD 6) et constituer un
      premier jeu de données réel pour le Tchad (modules/services/)
- [ ] Étape 2 : page d'accueil et connexion st.login()
- [ ] Étape 3 : import CSV/Excel/JSON, nettoyage, indicateurs
- [ ] Étape 4 : prévisions, graphiques Plotly
- [ ] Étape 5 : export PDF (français ou anglais), tests, rapport
