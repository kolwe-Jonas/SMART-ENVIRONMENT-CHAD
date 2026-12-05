# Revue de sécurité — état initial

Date : 2026-12-05

Portée : constats initiaux et corrections appliquées dans des commits séparés ; aucune
correction automatique n'a été exécutée.

## Résultats automatisés

| Outil | Commande ou périmètre | Résultat |
|---|---|---|
| Gitleaks 8.30.1 | Historique Git (45 commits), `pages`, `modules`, `config`, `tools`, `tests`, `docs`, `.github`, `.streamlit/config.toml` et `.streamlit/secrets.toml.example`, avec `--redact` | Aucun secret détecté |
| Semgrep 1.188.0 | `semgrep scan --config p/python --metrics=off .` | 151 règles, 38 fichiers Python analysés, 0 constat ; 25 fichiers ignorés par les règles Semgrep |
| pip-audit 2.10.1 | `requirements.txt`, dans un environnement temporaire supprimé après l'analyse | Aucune vulnérabilité connue détectée |
| Snyk | Non exécuté | Non utilisé ; compte et jeton non configurés |

Le premier passage Semgrep a été répété après le commit des nouveaux fichiers afin que les fichiers suivis par Git soient inclus. La première exécution GitHub Actions du workflow de sécurité reste à vérifier ; aucun push n'a été effectué.

## Revue ciblée

- **Import de fichiers** — `modules/analysis/importer.py:88-106` et `pages/2_import.py:22` : les fichiers sont soumis aux limites de taille et de lignes, traités en mémoire et ne sont pas écrits sur disque. La page est protégée par `require_login(lang)` avant le traitement.
- **HTML brut** — `modules/ui/style.py:68` injecte des couleurs statiques du thème ; `modules/ui/layout.py:32` rend un bloc CSS fixe ; `modules/ui/loading.py:17` échappe le message avant interpolation. Aucun chemin direct de données utilisateur n'a été relevé. `modules/ui/images.py:39` interpole des paramètres de style ; aucun appelant utilisateur non fiable n'a été confirmé, mais `position` n'est pas validé dans la fonction.
- **PDF** — `modules/reports/pdf.py:39-46,99-127,158-159,197` : le texte destiné aux Paragraph passe par `_safe()` et les textes simples par `_plain()` ; aucun contournement identifié.
- **Authentification** — `modules/ui/auth.py:45-59` : si `SMART_ALLOW_DEV_BYPASS=1`, la décision de contournement dépend notamment de `Host: localhost` ou `127.0.0.1`. Les en-têtes de proxy désactivent le contournement, mais un en-tête Host direct peut être falsifié si le bypass est activé dans un déploiement.
- **Secrets et journaux** — dans le périmètre revu, aucune valeur secrète affichée ou journalisée, et aucun journal contenant des données utilisateur identifié. L'authentification vérifie la présence de clés de configuration sans afficher leurs valeurs.
- **Réseau** — `modules/services/worldbank.py` utilise une URL HTTPS fixe et un délai d'attente de 30 secondes ; `modules/services/sdg.py` utilise une URL HTTPS fixe et des délais d'attente de 60 secondes. Les accès SQLite de `modules/services/storage.py` utilisent des paramètres liés.
- **Export CSV** — `pages/2_import.py:141-142` exporte sans neutralisation les valeurs textuelles fournies par l'utilisateur. Une cellule commençant par `=`, `+`, `-` ou `@` peut être interprétée comme une formule par certains tableurs.

## Triage et statut après correction

| # | Source | Constat | Gravité | Vrai positif / faux positif / à confirmer | Correctif proposé | Risque du correctif sur l'existant | Statut |
|---|---|---|---|---|---|---|---|
| 1 | Revue — `modules/ui/auth.py:45-59` | Le bypass local peut être atteint par un Host falsifié si la variable d'activation est définie dans un déploiement. | Moyenne | À confirmer selon la configuration de déploiement ; le comportement était présent dans le code initial. | Exiger un serveur lié à loopback, en plus du Host local et de la configuration de développement explicite. | Faible en production ; impose `--server.address localhost` pour le bypass local. | Corrigé — `026bc23` |
| 2 | Revue — `pages/2_import.py:141-142` | Injection de formule possible dans le CSV téléchargé à partir de texte utilisateur. | Moyenne | À confirmer selon l'ouverture du fichier dans un tableur ; le contenu initial n'était pas neutralisé. | Préfixer les valeurs textuelles des colonnes de libellé commençant par les caractères de formule ; ne pas modifier les valeurs. | Faible ; les libellés commençant par ces caractères reçoivent une apostrophe dans le CSV. | Corrigé — `1571c12` |
| 3 | Revue — `modules/ui/images.py:39` | Un nom d'image et des paramètres de style pouvaient être interpolés sans validation explicite ; aucun chemin d'entrée utilisateur n'avait été établi. | Faible | À confirmer ; le risque dépendait d'un appelant non fiable. | Valider le nom et l'existence du fichier ; limiter la position aux valeurs CSS prévues et le voile à `[0, 1]`. | Faible pour tous les noms et paramètres actuellement utilisés. | Corrigé — `47fb6e4`, `cc77579` |

Les scans Gitleaks, Semgrep et pip-audit n'ont produit aucun constat à trier. Les trois
constats manuels sont corrigés par les commits indiqués ; les appels actuels gardent
leurs noms et paramètres de présentation valides.
