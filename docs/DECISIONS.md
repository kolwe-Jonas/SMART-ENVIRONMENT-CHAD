# Décisions

| Date | Décision | Raison |
|---|---|---|
| À documenter | Utiliser `st.login()` natif de Streamlit (Google, Microsoft), sans mot de passe stocké | Éviter de stocker des mots de passe dans le projet |
| À documenter | Interface en français, arabe et anglais ; PDF en français ou en anglais, jamais en arabe | Prendre en charge les trois langues tout en excluant l'arabe des PDF |
| À documenter | Exclure PostgreSQL, FastAPI, application mobile native et cartographie avancée | Respecter le périmètre défini |
| À documenter | La version téléphone est le web responsive | Utiliser une interface web adaptée au téléphone |
| À documenter | Centraliser la palette de couleurs dans `config/theme.py` | Garder une source unique pour les couleurs |
| À documenter | Durée prévue : 8 semaines | Durée prévue du projet |
| 2026-12-02 | Données JMP obtenues via les indicateurs de la Banque mondiale + import CSV de washdata.org | Aucune API JMP publique identifiée |
| 2026-12-02 | Source ODD 6 = UN SDG API ; sdg6data.org écarté | Les filtres de sdg6data.org ne fonctionnent pas (base complète de 1,4 million d'enregistrements) ; l'UN SDG API filtre par série et par pays |
| 2026-12-02 | Jeu de données unifié = Banque mondiale + UN SDG API, stocké en SQLite (data/processed/smart_environment.db) | Les deux sources servent les mêmes estimations JMP avec des couvertures complémentaires ; reconstruction par une commande |
| 2026-12-02 | Pas d'import CSV du JMP pour la base de données | Les deux API fournissent déjà les estimations JMP nationales, urbaines et rurales |
| 2026-12-02 | Tolérance de fusion des sources = 0.001 point de pourcentage | Les écarts observés (≤ 0.000002) sont de l'arrondi ; un écart plus grand doit bloquer la construction |
| 2026-12-02 | Contrôles de cohérence du jeu de données (valeurs entre 0 et 100, national entre urbain et rural, "sûr" inférieur ou égal à "de base") lancés par tools/validate_dataset.py | Les sources ne fournissent pas d'intervalle d'incertitude ; ces contrôles détectent les erreurs de traitement |
| 2026-12-02 | Navigation par le dossier pages/ ; libellés du menu latéral non traduits pour l'instant | Solution la plus simple ; à remplacer par st.navigation lors de la finition du design |
| 2026-12-02 | Projection = tendance linéaire (moindres carrés) sur une fenêtre récente de 12 ans jusqu'en 2030, avec intervalle de prédiction à 95 % et fourchette entre fenêtres de 8, 12 et 16 ans ; pas de machine learning | 21 à 25 points par série ; valeurs JMP déjà lissées par un modèle (risque de fausse précision) ; méthode simple, explicable et défendable |
| 2026-12-02 | Valeurs de référence : 100 % pour les indicateurs de couverture, 0 % pour la défécation à l'air libre ; horizon 2030 | Repères d'écart affichés dans l'application, présentés comme repères et non comme prévisions |
| 2026-12-02 | Les données sont construites automatiquement au premier lancement si la base SQLite est absente (modules/analysis/bootstrap.py) | Le dépôt ne versionne pas les données ; permet un déploiement sans fichier de données |
| 2026-12-03 | Import de fichiers : CSV, Excel (.xlsx) et JSON, 5 Mo et 100 000 lignes au maximum ; format supposé : colonne d'année ou de date, colonnes de valeurs, colonne de lieu facultative ; valeurs supposées en pourcentage (case à décocher) | Hypothèse de travail à confirmer avec les utilisateurs cibles ; limites pour protéger l'application publique |
| 2026-12-03 | Nettoyage transparent : les observations invalides sont écartées et comptées, les doublons fusionnés par leur moyenne, un rapport est affiché | Aucune modification silencieuse des données de l'utilisateur |
| 2026-12-03 | Les fichiers importés sont traités en mémoire et jamais écrits sur le disque | Confidentialité des données de l'utilisateur |
| 2026-12-03 | Protection des fichiers Excel : refus si le contenu décompressé dépasse 50 Mo, lecture limitée à 100 001 lignes ; defusedxml recommandé | Un petit fichier compressé peut saturer la mémoire d'une application publique |
| 2026-12-03 | Colonnes de valeurs présélectionnées si au moins la moitié des cellules remplies sont lisibles comme des nombres (virgule décimale comprise) | Les CSV français utilisent la virgule décimale |
| 2026-12-03 | PDF en français ou en anglais uniquement (jamais en arabe), construit avec ReportLab (polices standard, graphiques reportlab.graphics) ; caractères non latins des données de l'utilisateur remplacés par ? | Les polices standard ne gèrent pas l'arabe ; évite d'ajouter Kaleido/Chrome ou une police externe |
| 2026-12-04 | PDF : couleurs des courbes et de la légende dérivées de la même énumération de séries ; texte brut (_plain) pour tableaux, légendes et canvas, texte échappé (_safe) uniquement pour les Paragraph ; plafond de 6 séries par graphique | Évite une légende fausse, l'affichage de &amp; et un graphique illisible |
| 2026-12-04 | Tableau de bord public ; import de fichiers et export PDF réservés aux utilisateurs connectés | Hypothèse de travail : limite l'abus de calcul sur une application publique ; à confirmer |
| 2026-12-04 | Application fermée par défaut : si la connexion n'est pas configurée (ou mal configurée), les pages protégées restent fermées | Ne jamais ouvrir par erreur une page protégée |
| 2026-12-04 | Connexion par st.login (OIDC) : Google d'abord, Microsoft ensuite ; sections [auth.google] et [auth.microsoft] de .streamlit/secrets.toml ; aucune donnée personnelle ni mot de passe stocké par l'application | Pas de gestion de mots de passe ; Streamlit ne garde qu'un cookie d'identité signé |
| 2026-12-04 | Tests de robustesse : toute clé de traduction littérale du code doit exister dans fr.json ; toute bibliothèque importée doit figurer dans requirements.txt | Une clé fautive affiche le nom de la clé à l'écran ; une dépendance oubliée casse un déploiement |
| 2026-12-04 | Intégration continue : GitHub Actions lance pytest sous Linux (Python 3.11) à chaque envoi sur main et à chaque pull request | Révèle les différences Windows/Linux avant la mise en ligne |
| 2026-12-04 | Navigation par st.navigation (app.py est le routeur, menu en haut, libellés traduits, icônes) à la place du dossier pages/ en mode historique | Recommandé par Streamlit ; libellés traduits et ordre contrôlés ; remplace la décision « libellés non traduits » |
| 2026-12-04 | Accueil : quatre chiffres nationaux lus dans la base (HOME_INDICATORS), trois cartes thématiques, accès à l'import ; si les sources sont injoignables l'accueil s'affiche sans les chiffres | Page d'entrée utile et robuste |
| 2026-12-04 | Habillage commun injecté par modules/ui/style.py (panneau blanc semi-transparent, cartes, titres) avec les seules couleurs de config/theme.py | Lisibilité sur l'image de fond ; cohérence entre les pages |
| 2026-12-04 | Les cartes thématiques de l'accueil ouvrent le tableau de bord sur le thème choisi (st.session_state["dashboard_theme"] puis st.switch_page) ; les chiffres clés indiquent l'année de départ de l'évolution | Navigation plus directe ; évolution lisible sans ambiguïté |
