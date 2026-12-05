# Plan de design — SMART ENVIRONMENT CHAD

Ce document est un plan, pas une autorisation de modifier l’interface. Aucun changement
visuel ne doit être implémenté avant validation explicite.

## 1. État observé dans les captures

| Gravité | Capture | Constat concret | Effet sur la lecture |
|---|---|---|---|
| Élevée | `01-accueil-fr-bureau.png` | Les quatre libellés des indicateurs nationaux sont tronqués dans leurs tuiles (« Eau potable : serv… », etc.). | L’utilisateur ne peut pas identifier sûrement ce que mesure chaque pourcentage. |
| Élevée | `03-accueil-fr-mobile.png` | Le titre occupe trois très grandes lignes et le texte d’introduction est lui aussi surdimensionné. | Les indicateurs et les accès aux thèmes sont repoussés loin sous le premier écran. |
| Moyenne | `04-tableau-de-bord-hygiene-fr.png` et `05-tableau-de-bord-projection-fr.png` | La première capture montre un rectangle de graphique vide ; la seconde montre la courbe attendue dans une zone comparable. | L’état vide peut être confondu avec une absence de données. Le décalage peut aussi venir du moment de capture ; il faudra distinguer chargement, erreur et absence de données. |
| Moyenne | `06-tableau-de-bord-ar.png` | L’interface est en arabe et en RTL, mais la valeur du sélecteur de lieu reste « National » en anglais. | La localisation est incomplète dans un contrôle directement lié à l’analyse. |
| Moyenne | `01-accueil-fr-bureau.png` et `07-import-rapport-fr.png` | Une photographie de fond reste visible derrière les panneaux translucides des pages de données. La mesure du premier chargement a compté 106 requêtes et 3 372 204 octets de réponses encodées. | L’image n’aide pas à comparer les données sur ces pages et le poids total mérite une réduction. Cette mesure couvre toute la page et ne permet pas d’attribuer ce volume à la photographie seule. |

## 2. Brief

- **Sujet :** accès à l’eau potable, à l’assainissement et à l’hygiène au Tchad.
- **Public :** étudiants, ONG, décideurs et jury de soutenance.
- **Mission :** permettre de comprendre en moins d’une minute les écarts entre le niveau national, urbain et rural, de lire la tendance et d’exporter un rapport.
- **Contraintes :** français, arabe RTL et anglais ; usage sur téléphone ; connexions parfois lentes ; chiffres issus des sources affichées par l’application ; aucun contenu ou chiffre d’exemple ne doit être présenté comme une donnée réelle.

## 3. Valeurs de design proposées

### Palette

Ces six couleurs sont une proposition. Lors de l’implémentation, elles auront une source
unique dans `config/theme.py` et seront dupliquées dans `.streamlit/config.toml` selon
la convention du projet et son test de cohérence.

| Nom | Valeur | Usage proposé |
|---|---|---|
| Encre du bassin | `#163A40` | Texte courant, titres et libellés de données |
| Bleu du bassin | `#0B5262` | Liens, action principale et série nationale |
| Vert oasis | `#28634B` | Série secondaire et états de progression |
| Brume | `#EAF2F1` | Fond secondaire, séparateurs et surfaces de regroupement |
| Blanc | `#FFFFFF` | Fond de lecture et texte sur les couleurs sombres |
| Alerte soleil | `#F2C14E` | Fond des avertissements uniquement ; texte Encre du bassin |

Les couleurs ne doivent pas être le seul moyen de différencier les séries : conserver
leurs noms dans la légende et différencier aussi les tracés par leur style ou leurs
marqueurs. Ne pas utiliser Vert oasis comme texte sur Alerte soleil.

### Typographie et échelle

La configuration installée est Streamlit 1.67.0. `streamlit config show` confirme les
couleurs actuelles du thème et ne montre pas de famille `font` ou `headingFont`
configurée dans `.streamlit/config.toml`. La documentation fournie avec cette version
autorise les familles `sans-serif`, `serif` et `monospace`, des familles CSS nommées,
des listes de repli, des URL de polices et des polices auto-hébergées via
`[[theme.fontFaces]]`. Elle expose aussi `baseFontSize`, `headingFontSizes`,
`headingFontWeights` et `metricValueFontSize`.

**Choix proposé :** une seule famille `sans-serif`, sans téléchargement distant. Le
navigateur choisit le glyphe disponible pour l’arabe ; contrôler le rendu RTL sur les
navigateurs visés avant validation. Plotly devra utiliser la même famille de repli,
plutôt que dépendre de sa déclaration actuelle `Inter, Arial, sans-serif`.

| Niveau | Taille proposée | Usage |
|---|---:|---|
| Titre de page | 32 px, 600 | Un titre clair, sans casse forcée |
| Titre de section | 24 px, 600 | Thèmes, analyse et rapport |
| Sous-section | 20 px, 600 | État des données ou comparaison |
| Texte courant | 16 px, 400 | Instructions et contenu |
| Libellé | 14 px, 400 | Axes, unités et détails secondaires |
| Valeur clé | 32 px, 600 | Pourcentage ou indicateur principal |

Les lignes de texte sont limitées à environ 75 caractères. Les valeurs doivent rester
lisibles et ne pas être réduites au point de sacrifier l’accessibilité.

### Espacements et formes

- Échelle d’espacement : 4, 8, 12, 16, 24, 32 et 48 px.
- Espacement intérieur des contrôles : 8 à 12 px ; séparation entre groupes : 24 px ;
  séparation des grandes sections : 32 à 48 px.
- Rayon de 6 px pour les contrôles, 10 px pour une surface de regroupement et aucun
  rayon imposé aux graphiques ou aux séparateurs.
- Les séparateurs indiquent un changement de tâche ou de niveau géographique ; ils ne
  sont pas ajoutés comme décoration.
- Pas d’ombre uniforme sous chaque bloc. La hiérarchie vient d’abord de l’espacement,
  des titres, des fonds de surface et de bordures utiles.

### Contrastes calculés

Rapports calculés avec la formule WCAG relative-luminance sur les hexadécimaux
ci-dessus. Les combinaisons prévues pour le texte normal dépassent 4,5:1.

| Texte | Fond | Rapport |
|---|---|---:|
| Encre du bassin `#163A40` | Blanc `#FFFFFF` | 12,26:1 |
| Encre du bassin `#163A40` | Brume `#EAF2F1` | 10,78:1 |
| Bleu du bassin `#0B5262` | Brume `#EAF2F1` | 7,70:1 |
| Vert oasis `#28634B` | Blanc `#FFFFFF` | 7,06:1 |
| Blanc `#FFFFFF` | Bleu du bassin `#0B5262` | 8,76:1 |
| Blanc `#FFFFFF` | Vert oasis `#28634B` | 7,06:1 |
| Encre du bassin `#163A40` | Alerte soleil `#F2C14E` | 7,30:1 |

Combinaisons à proscrire pour du texte : Encre du bassin sur Bleu du bassin (1,40:1) et
Vert oasis sur Alerte soleil (4,20:1). Un test dédié devra calculer les rapports sur
les tokens réellement implémentés ; les couleurs d’état seront aussi différenciées
par un libellé ou une icône.

## 4. Concepts de mise en page

Dans les trois pages, l’alignement est au début de la ligne : à gauche en français et
en anglais, à droite en arabe. L’ordre de lecture RTL est conservé sans inverser le
sens des données ; les valeurs numériques ne doivent pas être fragmentées par le
changement de direction.

### Accueil

Une entrée compacte place les quatre indicateurs réellement disponibles avant les
trois accès thématiques, avec une hiérarchie qui garde les libellés complets.

**Bureau — alignement au début de ligne :**

```text
┌─────────────────────────────────────────────────────────┐
│ Navigation                                  Langue      │
├─────────────────────────────────────────────────────────┤
│ SMART ENVIRONMENT CHAD                                  │
│ Promesse en une phrase                                  │
│ Le Tchad en chiffres                                    │
│ [Indicateur 1] [Indicateur 2] [Indicateur 3] [Ind. 4]   │
│ Eau potable        Assainissement        Hygiène        │
└─────────────────────────────────────────────────────────┘
```

**Téléphone — alignement au début de ligne, indicateurs en grille 2 × 2 :**

```text
┌──────────────────────┐
│ Menu / Langue        │
│ SMART ENVIRONMENT    │
│ CHAD                 │
│ Promesse courte      │
│ [Indicateur 1] [2]   │
│ [Indicateur 3] [4]   │
│ Eau potable          │
│ Assainissement       │
│ Hygiène              │
└──────────────────────┘
```

En arabe, titre, navigation, libellés et grille suivent l’alignement à droite. Les
indicateurs restent sur deux colonnes lorsque la largeur le permet, sinon ils
s’empilent ; aucune rangée ne déborde horizontalement.

### Tableau de bord

Le tableau de bord met en avant une comparaison lisible des valeurs nationales,
urbaines et rurales, puis la série historique et la projection de tendance.

**Bureau — alignement au début de ligne :**

```text
┌─────────────────────────────────────────────────────────┐
│ Tableau de bord                         Thème           │
│ [National] [Urbain] [Rural]    (même échelle)           │
│ Dernière année / source                                  │
│ Graphique historique                                    │
│ Projection de tendance [contrôle]                       │
│ Note de projection et limites                           │
└─────────────────────────────────────────────────────────┘
```

**Téléphone — alignement au début de ligne, comparaison empilée :**

```text
┌──────────────────────┐
│ Tableau de bord      │
│ Thème                │
│ National             │
│ Urbain               │
│ Rural                │
│ Graphique            │
│ Projection           │
│ Note et source       │
└──────────────────────┘
```

En arabe, les contrôles et les libellés sont alignés à droite ; la légende suit l’ordre
RTL et garde les valeurs et unités compréhensibles. Le chargement, l’absence de données
et l’erreur doivent avoir des états distincts. La note `projection_note` reste visible
à proximité de la projection.

### Import

L’import suit une progression sans ambiguïté : choisir le fichier, lire le bilan du
nettoyage, examiner l’aperçu puis télécharger le rapport disponible.

**Bureau — alignement au début de ligne :**

```text
┌─────────────────────────────────────────────────────────┐
│ Importer et analyser vos données                        │
│ Formats, limites et confidentialité                     │
│ [Zone de dépôt du fichier]                               │
│ Observations lues | conservées | écartées                │
│ Aperçu des données                                      │
│ Analyse et téléchargement du rapport PDF                │
└─────────────────────────────────────────────────────────┘
```

**Téléphone — alignement au début de ligne, une seule colonne :**

```text
┌──────────────────────┐
│ Importer des données │
│ Formats et limites   │
│ [Choisir un fichier] │
│ Lues                 │
│ Conservées           │
│ Écartées             │
│ Aperçu               │
│ Télécharger le PDF   │
└──────────────────────┘
```

En arabe, les instructions, contrôles et tableaux suivent RTL ; les noms de fichier,
extensions et chiffres gardent un affichage stable. L’ordre des étapes reste identique.

## 5. Élément mémorable

La pièce mémorable sera une **bande de comparaison territoriale** : les valeurs
nationales, urbaines et rurales posées sur une même échelle, avec leur libellé et
l’année disponible. Elle répond directement à la question des écarts et distingue le
projet d’un tableau de bord générique. Elle ne contient que les valeurs reçues par
l’application et ne remplace ni le graphique historique ni la note d’incertitude de la
projection.

## 6. Contrôle anti-défauts

| Signe à contrôler | Décision |
|---|---|
| Fond crème, police serif et accent terracotta | Évité : surfaces blanches et brume, sans-serif, couleurs liées à l’eau et à la végétation. |
| Fond quasi noir avec un accent vif | Évité : thème clair et accents bleu/vert aux usages distincts. |
| Cartes toutes identiques, même rayon et même ombre | Évité : bande de comparaison, séparateurs sémantiques et formes limitées à leur rôle. |
| Dégradés décoratifs | Évité : aucune information n’est encodée par un dégradé. |
| Petites étiquettes en capitales espacées au-dessus de chaque titre | Évité : titres en casse de phrase, sans étiquette répétée. |
| Flèche ajoutée aux boutons | Évité : le texte du bouton nomme directement son action. |
| Numérotation 01/02/03 hors séquence | Évité : la hiérarchie repose sur les titres et les séparateurs. |
| Un seul mot accentué dans un titre | Évité : traitement typographique uniforme des titres. |
| Animations d’entrée sur chaque section | Évité : mouvement réservé à une action ou à un état de chargement, avec respect de la préférence de réduction des animations. |

## 7. Plan d’implémentation après validation

Les captures « avant » sont les fichiers actuels ; les captures « après » devront être
reproduites dans le même environnement et avec les mêmes langues et tailles de
fenêtre. Aucun indicateur ne sera remplacé par une valeur fictive.

| Étape | Fichiers à toucher après validation | Captures avant / après | Tests et critères de validation |
|---|---|---|---|
| 1. Fondations visuelles | `config/theme.py`, `.streamlit/config.toml`, `modules/ui/style.py`, nouveau `tests/test_theme_contrast.py`, `tests/test_theme_consistency.py` | Avant : `01-accueil-fr-bureau.png`, `04-tableau-de-bord-hygiene-fr.png`, `07-import-rapport-fr.png`. Après : mêmes vues. | Calcul automatique de contraste ≥ 4,5:1 pour tout texte normal ; couleurs uniquement dans le thème et sa duplication obligatoire ; mise au point clavier visible ; famille sans téléchargement distant. |
| 2. Accueil | `pages/0_home.py`, `modules/ui/style.py` si nécessaire, `modules/i18n/fr.json`, `modules/i18n/ar.json`, `modules/i18n/en.json` si des libellés changent | Avant : `01-accueil-fr-bureau.png`, `02-accueil-ar-bureau.png`, `03-accueil-fr-mobile.png`. Après : les trois mêmes vues. | `tests/test_app.py` et E2E ciblés ; quatre indicateurs conservés avec libellés complets ; navigation et contenus disponibles préservés ; aucune barre horizontale sur téléphone ; alignement RTL vérifié. |
| 3. Tableau de bord | `pages/1_dashboard.py`, `modules/ui/charts.py` si nécessaire, fichiers i18n concernés | Avant : `04-tableau-de-bord-hygiene-fr.png`, `05-tableau-de-bord-projection-fr.png`, `06-tableau-de-bord-ar.png`. Après : les trois mêmes vues. | `tests/test_dashboard.py`, `tests/test_charts.py` et E2E ciblés ; états chargement/vide/erreur distingués ; valeur, source et projection inchangées ; `projection_note` adjacente ; arabe et RTL vérifiés ; pas de débordement mobile. |
| 4. Import et rapport | `pages/2_import.py`, fichiers i18n concernés, `modules/ui/style.py` si nécessaire | Avant : `07-import-rapport-fr.png`. Après : même page avec le fichier fictif de test uniquement. | `tests/test_import_page.py`, `tests/test_importer.py` et E2E ciblés ; limites, traitement en mémoire, bilan de nettoyage et export PDF préservés ; aucune fonctionnalité supprimée ; page utilisable au clavier et sur téléphone. |
| 5. Régression visuelle et fonctionnelle | Fichiers de tests E2E et outil de captures uniquement si un sélecteur ou l’attente de rendu doit évoluer | Avant : les sept captures listées dans ce document. Après : les sept mêmes états, langues et tailles. | Suite complète existante verte, tests E2E verts, arabe revu visuellement, contraste calculé, aucun défilement horizontal mobile, toutes les fonctions existantes conservées. |

## 8. Questions ouvertes

1. Souhaitez-vous conserver la photographie uniquement sur l’accueil, ou la retirer
   également de l’accueil au profit d’un rendu entièrement centré sur les données ?
2. La bande de comparaison National / Urbain / Rural doit-elle être l’élément visuel
   principal du tableau de bord ?
3. La famille système `sans-serif`, sans téléchargement de police, convient-elle pour
   les versions française, anglaise et arabe après vérification sur téléphone ?
