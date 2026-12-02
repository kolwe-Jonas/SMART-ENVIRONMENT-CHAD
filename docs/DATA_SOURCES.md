# Sources de données

## JMP (OMS/UNICEF)

Endpoint : Pas d'API publique identifiée (à confirmer). Données téléchargeables en CSV/Excel sur https://washdata.org/data. Les indicateurs JMP sont aussi servis par la Banque mondiale.  
Indicateurs : à documenter  
Limites : à documenter

## Banque mondiale

Endpoint : https://api.worldbank.org/v2/country/{pays}/indicator/{code}?format=json&per_page=1000  
Indicateurs : SH.H2O.BASW.ZS, SH.H2O.BASW.UR.ZS, SH.H2O.BASW.RU.ZS (eau de base), SH.H2O.SMDW.ZS (eau gérée en toute sécurité), SH.STA.BASS.ZS (assainissement de base), SH.STA.SMSS.ZS (assainissement géré en toute sécurité), SH.STA.HYGN.ZS, SH.STA.HYGN.UR.ZS, SH.STA.HYGN.RU.ZS (lavage des mains). Source primaire : WHO/UNICEF JMP.  
Limites : Séries annuelles 2000-2024 (25 valeurs) pour l'eau et l'assainissement,
2004-2024 (21 valeurs) pour l'hygiène. Ce sont des estimations modélisées du JMP, pas des mesures annuelles.

## Portail ODD 6

UN SDG API (https://unstats.un.org/SDGAPI/v1/sdg) : source retenue.
Séries : SH_H2O_SAFE (6.1.1), SH_SAN_SAFE, SH_SAN_HNDWSH et SH_SAN_DEFECT (6.2.1).
Code M49 du Tchad : 148. Réponse de /Series/Data : dict avec size, totalElements, totalPages,
pageNumber, attributes, dimensions, data (50 éléments par page par défaut).
Chaque observation : series, geoAreaCode, geoAreaName, timePeriodStart (nombre), value (TEXTE),
source, attributes (Nature, Units), dimensions (Location : ALLAREA/URBAN/RURAL ;
Reporting Type : N/G/R). Source des données SDG 6 : JMP 2025, donc mêmes données que la Banque mondiale.
sdg6data.org : écarté. Testé : le paramètre country=TCD et le code d'indicateur dans l'URL ne filtrent pas
(premier enregistrement : Afghanistan, 1960, EG.ELC.NUCL.ZS ; 1 404 045 enregistrements, 28 081 pages).

## Import CSV/Excel/JSON

Endpoint : à documenter après test  
Indicateurs : à documenter  
Limites : à documenter

## Jeu de données unifié

Construit par tools/build_dataset.py (modules/analysis/dataset.py), stocké dans
data/processed/smart_environment.db (table observations) et data/processed/wash_chad.csv, non versionnés.
Colonnes : indicator, location (national/urban/rural), year, value, unit (percent), nature (estimated), sources.
Indicateurs : water_basic, water_safe, sanitation_basic, sanitation_safe, hygiene_basic, open_defecation.
Les deux sources (Banque mondiale, UN SDG API) donnent des valeurs égales à l'arrondi près sur les années
communes : écart maximal observé de 0.000002 point de pourcentage (hygiene_basic, urbain). C'est la même donnée JMP
servie deux fois, pas une confirmation indépendante. Tolérance de fusion : 0.001 point de pourcentage ; au-delà,
build_dataset lève une DatasetError au lieu de choisir. En cas de fusion, la valeur de la Banque mondiale est conservée.
Toutes les valeurs sont des estimations modélisées (Nature = E), uniquement au niveau national, urbain et rural ;
pas de données sous-nationales.
