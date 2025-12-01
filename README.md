# Projet ESEOMOVIE

Application web Flask pour la recherche et la consultation de films.

## Configuration

### 1. Installation des dépendances

```bash
pip install flask pymongo python-dotenv
```

Ou utilisez le fichier `requirements.txt` :

```bash
pip install -r requirements.txt
```

### 2. Configuration des variables d'environnement

Créez un fichier `.env` à la racine du projet avec le contenu suivant :

```env
MONGODB_URI=mongodb+srv://VOTRE_USERNAME:VOTRE_PASSWORD@cluster.mongodb.net/
MONGODB_DB_NAME=ESEOMOVIE
MONGODB_COLLECTION_NAME=Films
```


### 3. Lancement de l'application

```bash
cd Application
python main.py
```

L'application sera accessible sur `http://127.0.0.1:5000`

## Structure du projet

```
.
├── Application/          # Application Flask principale
│   ├── main.py          # Point d'entrée de l'application
│   ├── static/          # Fichiers CSS et JavaScript
│   └── templates/       # Templates HTML
├── Mise à jour DB/      # Scripts de mise à jour de la base de données
└── Traitement données/  # Scripts de traitement des données
```


## mdoe démo
Un mode démo est disponible pour lancer le site sans base de donnée
