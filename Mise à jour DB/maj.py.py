import os
import json
from pymongo import MongoClient, UpdateOne, InsertOne
from dotenv import load_dotenv # Pour charger les variables d'environnement depuis un fichier .env

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()

# Configuration de la connexion à la base de données MongoDB Atlas.
# IMPORTANT: Utilisez des variables d'environnement pour les identifiants sensibles
# Créez un fichier .env à la racine du projet avec:
# MONGODB_URI=mongodb+srv://USERNAME:PASSWORD@cluster.mongodb.net/
# MONGODB_DB_NAME=ESEOMOVIE
# MONGODB_COLLECTION_NAME=Films
mongodb_uri = os.getenv("MONGODB_URI")
if not mongodb_uri:
    raise ValueError("La variable d'environnement MONGODB_URI n'est pas définie. Créez un fichier .env avec vos identifiants MongoDB.")

client = MongoClient(mongodb_uri) # Connexion au cluster.
db_name = os.getenv("MONGODB_DB_NAME", "ESEOMOVIE") # Nom de la base de données (par défaut: ESEOMOVIE)
collection_name = os.getenv("MONGODB_COLLECTION_NAME", "Films") # Nom de la collection (par défaut: Films)
db = client[db_name] # Sélection de la base de données.
collection = db[collection_name] # Sélection de la collection.

CLE_UNIQUE = "_id"  # champ identifiant

# --- Statistiques ---
fichiers_traite = 0
documents_modifies = 0
documents_ajoutes = 0

def charger_documents_depuis_fichier(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            print(f"Erreur JSON dans : {json_path}")
            return []

def document_different(doc_nouveau, doc_bdd):
    d1 = dict(doc_nouveau)
    d2 = dict(doc_bdd)
    d1.pop('_id', None)
    d2.pop('_id', None)
    return d1 != d2

def traiter_fichier(chemin_fichier):
    global documents_modifies, documents_ajoutes

    nouveaux_docs = charger_documents_depuis_fichier(chemin_fichier)
    if not nouveaux_docs:
        return

    operations = []
    ids = [doc[CLE_UNIQUE] for doc in nouveaux_docs if CLE_UNIQUE in doc]

    # Charger les documents existants de la BDD en un seul appel
    existants = {
        doc[CLE_UNIQUE]: doc
        for doc in collection.find({CLE_UNIQUE: {"$in": ids}})
    }

    for doc in nouveaux_docs:
        doc_id = doc.get(CLE_UNIQUE)
        if not doc_id:
            continue

        ancien = existants.get(doc_id)
        if ancien:
            if document_different(doc, ancien):
                operations.append(UpdateOne({CLE_UNIQUE: doc_id}, {"$set": doc}))
                documents_modifies += 1
        else:
            operations.append(InsertOne(doc))
            documents_ajoutes += 1

    if operations:
        collection.bulk_write(operations, ordered=False)

def traiter_dossier(dossier_path):
    global fichiers_traite
    for fichier in os.listdir(dossier_path):
        if fichier.endswith(".json"):
            chemin = os.path.join(dossier_path, fichier)
            print(f"Traitement : {chemin}")
            traiter_fichier(chemin)
            fichiers_traite += 1

def main():
    dossier = "D:/ESEO/E4/Big Data/archive_ygrcrvr/archive_yg"

    traiter_dossier(dossier)

    print("\n Mise à jour terminée.")
    print(f"Fichiers JSON traités : {fichiers_traite}")
    print(f"Documents ajoutés      : {documents_ajoutes}")
    print(f"Documents modifiés     : {documents_modifies}")

if __name__ == "__main__":
    main()
 