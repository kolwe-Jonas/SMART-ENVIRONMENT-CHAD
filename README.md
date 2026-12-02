# SMART ENVIRONMENT CHAD

Plateforme web publique de collecte, d'analyse et de prévision de données
environnementales au Tchad, notamment sur l'eau potable, l'assainissement et
l'hygiène si possible.

## Prérequis

- Windows
- Python
- VS Code (recommandé)

## Installation sous Windows

Dans PowerShell, depuis la racine du projet :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Lancement

```powershell
streamlit run app.py
```

## Arborescence

```text
.
├── .streamlit/
│   └── config.toml
├── app.py
├── assets/
├── config/
├── data/
│   ├── processed/
│   ├── raw/
│   └── samples/
├── docs/
│   ├── DATA_SOURCES.md
│   ├── DECISIONS.md
│   └── images_originales/
├── models/
├── modules/
│   ├── analysis/
│   ├── i18n/
│   ├── reports/
│   ├── services/
│   └── ui/
├── pages/
├── static/
│   └── images/
├── tests/
│   └── test_smoke.py
└── tools/
    └── optimize_images.py
```
