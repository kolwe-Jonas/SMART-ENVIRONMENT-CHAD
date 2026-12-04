# Déploiement

Hébergement visé : Streamlit Community Cloud, à partir du dépôt GitHub (branche main, fichier principal app.py).

Avant : le dépôt est à jour sur GitHub, l'onglet Actions est vert, requirements.txt contient les dépendances d'exécution.

Choisir Python 3.11 dans les paramètres avancés de l'application si l'option est proposée (la CI utilise 3.11).

Après le premier déploiement : copier l'adresse de l'application ; l'ajouter dans la console Google Cloud, dans « URI de redirection autorisés », sous la forme https://<adresse>/oauth2callback.

Dans les paramètres de l'application, section Secrets : coller le contenu du .streamlit/secrets.toml local en remplaçant redirect_uri par https://<adresse>/oauth2callback ; enregistrer ; redémarrer l'application. Modèle (valeurs fictives) :

```toml
[auth]
redirect_uri = "https://ADRESSE/oauth2callback"
cookie_secret = "SECRET_LONG_ALEATOIRE"

[auth.google]
client_id = "VALEUR_FICTIVE"
client_secret = "VALEUR_FICTIVE"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

Ne JAMAIS définir la variable SMART_ALLOW_DEV_BYPASS sur le serveur.

Liste de contrôle après déploiement : pages publiques (accueil, tableau de bord) en français, arabe et anglais ; page d'import fermée avant connexion ; connexion Google réussie ; import du fichier de test ; PDF téléchargeable ; projection affichée avec sa note.

Une application peu visitée peut se mettre en veille et mettre quelques secondes à redémarrer : l'ouvrir quelques minutes avant une démonstration.

En cas de problème d'authentification : vérifier que redirect_uri correspond exactement à l'URI autorisée côté Google.
