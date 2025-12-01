

# main.py

from flask import Flask, render_template, jsonify, request # Importations Flask pour le serveur web et la gestion des requêtes.
from pymongo import MongoClient # Importation du client MongoDB pour interagir avec la base de données.
import random # Utilisé pour la sélection aléatoire (ex: films à la une).
from datetime import datetime # Potentiellement pour la gestion des dates (non utilisé explicitement ici mais bonne pratique).
import json # Pour la manipulation de données JSON (ex: logs de pipelines).
import os # Pour accéder aux variables d'environnement.
from dotenv import load_dotenv # Pour charger les variables d'environnement depuis un fichier .env

# Charger les variables d'environnement depuis le fichier .env
# Cherche le fichier .env à la racine du projet (un niveau au-dessus du dossier Application)
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

""" 127.0.0.1:5000 """ # Adresse et port par défaut du serveur de développement Flask.
app = Flask(__name__) # Initialisation de l'application Flask.

# Configuration de la connexion à la base de données MongoDB Atlas.
# IMPORTANT: Utilisez des variables d'environnement pour les identifiants sensibles
# Créez un fichier .env à la racine du projet avec:
# MONGODB_URI=mongodb+srv://USERNAME:PASSWORD@cluster.mongodb.net/
# MONGODB_DB_NAME=ESEOMOVIE
# MONGODB_COLLECTION_NAME=Films

# Variables globales pour la connexion MongoDB (initialisées à None)
client = None
db = None
collection = None

def init_mongodb():
    """Initialise la connexion MongoDB de manière différée"""
    global client, db, collection
    if client is None:
        mongodb_uri = os.getenv("MONGODB_URI")
        if not mongodb_uri:
            print("⚠️  ATTENTION: MONGODB_URI non définie. L'application nécessite une connexion MongoDB.")
            print("   Créez un fichier .env à la racine du projet avec vos identifiants MongoDB.")
            return False
        try:
            client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000) # Timeout de 5 secondes
            db_name = os.getenv("MONGODB_DB_NAME", "ESEOMOVIE")
            collection_name = os.getenv("MONGODB_COLLECTION_NAME", "Films")
            db = client[db_name]
            collection = db[collection_name]
            # Test de connexion
            client.server_info()
            print("✅ Connexion MongoDB établie")
            return True
        except Exception as e:
            print(f"⚠️  Erreur de connexion MongoDB: {e}")
            print("   Vérifiez vos identifiants dans le fichier .env")
            return False
    return True




# Variables globales pour stocker les données préchargées au démarrage.
# Cela permet d'accélérer l'affichage des pages principales (accueil, statistiques).
films_precharges_pour_accueil = [] # Liste des films pour la page d'accueil.
stats_prechargees = { # Dictionnaire pour les données de la page statistiques.
    'top_rated_films': [],
    'most_popular_films': [],
    'top_by_genre': {}
}

# Mappage des genres implicites côté serveur.
# Utilisé pour étendre les recherches par genre (ex: "Action" inclut "Western").
implicit_genre_map_server = {
    'Action': ['Western', 'Sport', 'War'],
    'Comedy': ['Family', 'Game-Show', 'Talk-Show'], # Vérifier la BDD pour 'Family ' (espace final).
    'Drama': ['Crime', 'War'],
    'Thriller': ['Crime', 'Mystery'],
    'Romance': ['Adult']
}

# Constantes pour la configuration des requêtes de statistiques.
# Définit les seuils et limites pour les différentes sections de statistiques.
MIN_VOTES_FOR_STATS = 800000
LIMIT_TOP_RATED_STATS = 12
LIMIT_MOST_POPULAR_STATS = 12
LIMIT_TOP_GENRE_STATS = 6
GENRES_TO_SHOWCASE_STATS = ["Action", "Comedy", "Drama"] # Genres principaux affichés dans les stats.

def load_data_for_startup():
    """
    Fonction de préchargement des données au démarrage de l'application.
    Charge les films pour la page d'accueil et les données pour la page de statistiques
    afin d'optimiser les temps de réponse initiaux.
    """
    global films_precharges_pour_accueil, stats_prechargees # Indique que l'on modifie les variables globales.
    
    if not init_mongodb() or collection is None:
        print("⚠️  Impossible de précharger les données: MongoDB non disponible")
        return
    
    print("--- DÉBUT DU PRÉCHARGEMENT DES DONNÉES ---")

    # 1. Préchargement des films pour la page d'ACCUEIL.
    # Sélectionne des films bien notés avec un poster et une année définis.
    print("Chargement des films pour l'accueil...")
    try:
        query_accueil = {
            "ratingValue": {"$gte": 7.5},
            "ratingCount": {"$gte": 10000},
            "poster_url": {"$exists": True, "$ne": None, "$ne": ""},
            "year": {"$exists": True, "$ne": None}
        }
        projection_accueil = { # Champs à récupérer pour les films d'accueil.
            "_id": 0, "ImdbId": 1, "name": 1, "poster_url": 1, "year": 1, "ratingValue": 1
        }
        films_precharges_pour_accueil = list( # Exécute la requête et stocke les résultats.
            collection.find(query_accueil, projection_accueil)
                      .sort([("ratingValue", -1), ("ratingCount", -1)])
                      .limit(200) # Limite à un pool de 200 films.
        )
        print(f"Accueil: {len(films_precharges_pour_accueil)} films préchargés.")
    except Exception as e: # Gestion des erreurs de connexion ou de requête.
        print(f"Erreur lors du préchargement pour l'accueil: {e}")
        films_precharges_pour_accueil = [] # Assure une liste vide en cas d'échec.

    # 2. Préchargement des données pour la page STATISTIQUES.
    print("Chargement des données pour les statistiques...")
    projection_stats = {"_id": 0, "name": 1, "ImdbId": 1, "poster_url": 1, "year": 1, "ratingValue": 1, "ratingCount":1}

    # --- Chargement des films les Mieux Notés pour les statistiques ---
    try:
        pipeline_top_rated = [ # Pipeline d'agrégation pour les films mieux notés.
            {"$match": {
                "ratingValue": {"$gte": 7.0},
                "ratingCount": {"$gte": MIN_VOTES_FOR_STATS},
                "poster_url": {"$exists": True, "$ne": None, "$ne": ""}
            }},
            {"$sort": {"ratingValue": -1, "ratingCount": -1}},
            {"$limit": LIMIT_TOP_RATED_STATS},
            {"$project": projection_stats}
        ]
        stats_prechargees['top_rated_films'] = list(collection.aggregate(pipeline_top_rated))
        print(f"Stats - Top Rated (>{MIN_VOTES_FOR_STATS/1000000:.1f}M votes): {len(stats_prechargees['top_rated_films'])} films.")
    except Exception as e:
        print(f"Erreur stats top_rated_films: {e}")
        stats_prechargees['top_rated_films'] = []

    # --- Chargement des films les Plus Populaires pour les statistiques ---
    try:
        pipeline_most_popular = [ # Pipeline d'agrégation pour les films plus populaires.
            {"$match": {
                "ratingValue": {"$gte": 7.0}, 
                "ratingCount": {"$gte": MIN_VOTES_FOR_STATS},
                "poster_url": {"$exists": True, "$ne": None, "$ne": ""}
            }},
            {"$sort": {"ratingCount": -1}},
            {"$limit": LIMIT_MOST_POPULAR_STATS},
            {"$project": projection_stats}
        ]
        stats_prechargees['most_popular_films'] = list(collection.aggregate(pipeline_most_popular))
        print(f"Stats - Most Popular (>{MIN_VOTES_FOR_STATS/1000000:.1f}M votes): {len(stats_prechargees['most_popular_films'])} films.")
    except Exception as e:
        print(f"Erreur stats most_popular_films: {e}")
        stats_prechargees['most_popular_films'] = []
        
    # --- Chargement des Top Films par Genre pour les statistiques ---
    stats_prechargees['top_by_genre'] = {}
    for genre_name in GENRES_TO_SHOWCASE_STATS: # Boucle sur les genres définis.
        try:
            pipeline_genre_top = [ # Pipeline pour chaque genre.
                {"$match": {
                    "genre": genre_name, 
                    "ratingValue": {"$gte": 6.5},
                    "ratingCount": {"$gte": MIN_VOTES_FOR_STATS},
                    "poster_url": {"$exists": True, "$ne": None, "$ne": ""}
                }},
                {"$sort": {"ratingValue": -1, "ratingCount": -1}},
                {"$limit": LIMIT_TOP_GENRE_STATS},
                {"$project": projection_stats}
            ]
            stats_prechargees['top_by_genre'][genre_name] = list(collection.aggregate(pipeline_genre_top))
            print(f"Stats - Top {genre_name} (>{MIN_VOTES_FOR_STATS/1000000:.1f}M votes): {len(stats_prechargees['top_by_genre'][genre_name])} films.")
        except Exception as e:
            print(f"Erreur stats top_by_genre pour {genre_name}: {e}")
            stats_prechargees['top_by_genre'][genre_name] = []
    
    print("--- FIN DU PRÉCHARGEMENT DES DONNÉES ---")

# Appel de la fonction de préchargement au démarrage du serveur.
load_data_for_startup()


# --- Définition des Routes Flask ---

@app.route("/") # Route pour la page d'accueil.
def accueil():
    """
    Sert la page d'accueil.
    Affiche une sélection aléatoire de films "à la une" choisis parmi les films préchargés.
    """
    films_a_la_une = []
    if films_precharges_pour_accueil: # Vérifie si des films ont été préchargés.
        if len(films_precharges_pour_accueil) >= 6: # Si assez de films, en sélectionne 6 au hasard.
            films_a_la_une = random.sample(films_precharges_pour_accueil, 6)
        else: # Sinon, prend tous les films préchargés.
            films_a_la_une = films_precharges_pour_accueil
    if not films_a_la_une: # Log si aucun film n'est disponible pour l'accueil.
        print("Accueil: Aucun film à afficher pour 'À la une'.")
    return render_template("accueil.html", films_a_la_une=films_a_la_une) # Renvoie le template HTML.


@app.route("/statistiques") # Route pour la page des statistiques.
def statistiques_page():
    """
    Sert la page des statistiques.
    Utilise les données préchargées (top films, populaires, par genre) pour l'affichage.
    """
    # Vérifie si des données statistiques sont effectivement disponibles avant de rendre la page.
    if not stats_prechargees.get('top_rated_films') and \
       not stats_prechargees.get('most_popular_films') and \
       all(not lst for lst in stats_prechargees.get('top_by_genre', {}).values()):
        # Si aucune donnée, un message d'erreur est passé au template.
        return render_template("statistiques.html", stats=stats_prechargees, error="Données pour les statistiques non disponibles ou incomplètes.")
            
    return render_template("statistiques.html", stats=stats_prechargees) # Renvoie le template avec les données.


@app.route("/film/<imdb_id>") # Route pour la page de détail d'un film.
def afficher_film(imdb_id):
    """
    Sert la page de détail pour un film spécifique, identifié par son `imdb_id`.
    Récupère les informations du film directement depuis la base de données.
    """
    if not init_mongodb() or collection is None:
        return render_template("404.html", error="Base de données non disponible"), 404
    try:
        film_data = collection.find_one({"ImdbId": imdb_id}, {"_id": 0}) # Recherche du film par ImdbId.
        if not film_data: # Si le film n'est pas trouvé.
            return render_template("404.html"), 404 # Renvoie une page d'erreur 404.
        return render_template("film.html", film=film_data) # Renvoie le template avec les données du film.
    except Exception as e:
        print(f"Erreur lors de la récupération du film {imdb_id}: {e}")
        return render_template("404.html", error="Erreur de connexion à la base de données"), 404

@app.route("/films") # Route pour la page listant les films (avec lazy loading).
def films():
    """
    Sert la structure de base de la page "Films".
    Le contenu (liste des films) sera chargé dynamiquement via une API.
    """
    return render_template("films.html")

# API pour le chargement paginé des films (lazy loading).
@app.route("/api/films")
def api_films():
    """
    Endpoint API pour fournir une liste paginée de films.
    Utilisé par le frontend pour le "lazy loading" ou le défilement infini.
    """
    page = request.args.get("page", 1, type=int) # Récupère le numéro de page (défaut à 1).
    films_par_page = 24 # Nombre de films à retourner par page.
    query = { # Critères de base pour filtrer les films à afficher.
        "poster_url": {"$exists": True, "$nin": ["", None]}, # Doit avoir un poster.
        "year": {"$type": "int"}, # L'année doit être un entier.
        "ratingValue": {"$exists": True,"$type": ["double", "int"],"$gt": 0}, # Doit avoir une note positive.
    }

    if not init_mongodb() or collection is None:
        return jsonify({"error": "Base de données non disponible", "films": [], "page": page, "total_pages": 0, "has_more": False}), 200
    
    try:
        total_films = collection.count_documents(query) # Compte le total des films correspondant aux critères.
        skip = (page - 1) * films_par_page # Calcule le nombre de documents à sauter pour la pagination.
        films_affiches = list(collection.find(query, {"_id":0}) # Récupère les films pour la page actuelle.
                                       .sort([("year", -1), ("ratingCount", -1), ("ratingValue", -1) ]) # Tri par pertinence.
                                       .skip(skip)
                                       .limit(films_par_page))
        total_pages = (total_films + films_par_page - 1) // films_par_page # Calcule le nombre total de pages.
        
        return jsonify({ # Retourne les résultats au format JSON.
            "films": films_affiches,
            "page": page,
            "total_pages": total_pages,
            "has_more": page < total_pages # Indique s'il y a d'autres pages.
        })
    except Exception as e: # Gestion d'erreur pour la requête API.
        print(f"Erreur lors de la récupération de la liste paginée des films: {e}")
        return jsonify({"error": "Erreur lors du chargement des films.", "films": [], "page": page, "total_pages": 0, "has_more": False}), 200

@app.route("/recherche") # Route pour la page de recherche.
def recherche():
    """
    Sert la structure de base de la page de recherche.
    Les filtres et résultats sont gérés côté client via des appels API.
    """
    return render_template("recherche.html")

@app.route("/filmographie/id/<person_id>") # Route pour la filmographie d'une personne.
def films_par_personne_id(person_id):
    """
    Affiche les films associés à une personne (acteur/réalisateur) donnée par `person_id`.
    Tente de récupérer le nom de la personne pour l'affichage.
    """
    if not init_mongodb() or collection is None:
        return render_template("person_films.html", 
                           personne_identifier=person_id, 
                           personne_nom_affichage=person_id, 
                           films=[])
    
    query = {"cast.name_id": person_id} # Requête pour trouver les films où la personne a joué/participé.
    personne_nom_display = person_id # Nom par défaut si non trouvé.
    try: # Tente de récupérer le nom de la personne.
        pipeline_nom = [
            {'$match': query}, {'$limit': 1}, {'$unwind': '$cast'},
            {'$match': {'cast.name_id': person_id}},
            {'$project': {'_id': 0, 'person_name': '$cast.name'}}
        ]
        result = list(collection.aggregate(pipeline_nom))
        if result and result[0].get('person_name'): # Si le nom est trouvé, l'utilise.
            personne_nom_display = result[0]['person_name']
    except Exception as e:
        print(f"Erreur lors de la récupération du nom pour {person_id}: {e}")

    projection_films = { # Champs à récupérer pour chaque film de la filmographie.
        "_id": 0, "name": 1, "year": 1, "poster_url": 1, "ImdbId": 1,
        "director": 1, "ratingValue": 1, "ratingCount": 1, "runtime":1, "genre":1
    }
    films_avec_personne = []
    try: # Récupère les films de la personne, triés par année.
        films_avec_personne = list(collection.find(query, projection_films).sort("year", -1))
    except Exception as e:
        print(f"Erreur lors de la recherche de films pour ID {person_id}: {e}")
    return render_template("person_films.html", 
                           personne_identifier=person_id, 
                           personne_nom_affichage=personne_nom_display, 
                           films=films_avec_personne) # Renvoie le template avec les données.


@app.route("/api/search_films", methods=['GET']) # Endpoint API pour la recherche avancée de films.
def api_search_films():
    """
    API pour la recherche avancée de films.
    Utilise une pipeline d'agrégation MongoDB avec $facet pour une requête unique
    permettant de filtrer, trier, paginer les résultats et obtenir le nombre total.
    """
    print("\n[API CALL] /api/search_films (using $facet)") # Log de l'appel API.
    print(f"  Raw Request Args: {dict(request.args)}") # Log des paramètres bruts de la requête.

    # --- 1. Gestion des paramètres de pagination ---
    try:
        page = int(request.args.get('page', 1)) # Page actuelle.
        per_page = int(request.args.get('per_page', 24)) # Nombre de résultats par page.
    except ValueError: # Valeurs par défaut en cas d'erreur de conversion.
        page = 1
        per_page = 24
    
    if page < 1: page = 1 # Assure que la page est au moins 1.
    if per_page < 1: per_page = 24 # Assure un nombre de résultats par page valide.

    active_filters_summary = {} # Dictionnaire pour résumer les filtres actifs (pour log).
    
    # --- 2. Construction des étapes initiales de la pipeline d'agrégation (pré-facet) ---
    initial_pipeline_stages = []

    # a) Étape $addFields : Convertit les champs textuels en types numériques pour le filtrage et le tri.
    add_fields_stage_operations = {
        "numericRatingValue": {"$convert": {"input": "$ratingValue", "to": "double", "onError": 0.0, "onNull": 0.0}},
        "numericYear": {"$convert": {"input": "$year", "to": "int", "onError": 0, "onNull": 0}},
        "numericRuntime": {"$convert": {"input": "$runtime", "to": "int", "onError": 0, "onNull": 0}},
        "numericRatingCount": {"$convert": {"input": "$ratingCount", "to": "int", "onError": 0, "onNull": 0}}
    }
    initial_pipeline_stages.append({"$addFields": add_fields_stage_operations})

    # b) Construction dynamique des conditions de l'étape $match en fonction des paramètres de la requête.
    all_match_conditions = [] # Liste pour stocker toutes les conditions de filtrage.
    
    title_search = request.args.get('title') # Filtre par titre.
    if title_search:
        all_match_conditions.append({'name': {'$regex': title_search, '$options': 'i'}})
        active_filters_summary['title'] = title_search

    director_search = request.args.get('director') # Filtre par réalisateur.
    if director_search:
        all_match_conditions.append({'director.name': {'$regex': director_search, '$options': 'i'}})
        active_filters_summary['director'] = director_search

    explicit_genres = request.args.getlist('explicit_genre') # Filtre par genres (peut être multiple).
    if explicit_genres: # Gère les genres explicites et les genres implicites associés.
        genre_group_conditions = []
        for explicit_genre in explicit_genres:
            genres_for_this_group = [explicit_genre]
            if explicit_genre in implicit_genre_map_server:
                genres_for_this_group.extend(implicit_genre_map_server[explicit_genre])
            unique_genres_for_group = list(set(genres_for_this_group))
            genre_group_conditions.append({'genre': {'$in': unique_genres_for_group}})
        if genre_group_conditions: # Si des genres sont sélectionnés, ajoute les conditions.
            # NOTE: La logique actuelle avec `extend` implique un ET logique entre les groupes de genres sélectionnés.
            # Si l'intention était un OU, il faudrait un `$or` autour de `genre_group_conditions`.
            all_match_conditions.extend(genre_group_conditions) 
            active_filters_summary['genres_custom_logic (explicit)'] = explicit_genres
    
    # Filtres numériques pour la durée (min/max).
    min_duration_str = request.args.get('min_duration')
    max_duration_str = request.args.get('max_duration')
    duration_numeric_filter_parts = {}
    if min_duration_str:
        try: val = int(min_duration_str); duration_numeric_filter_parts['$gte'] = val; active_filters_summary.setdefault('duration', {})['min'] = val
        except ValueError: print(f"  [WARN] Valeur min_duration invalide: {min_duration_str}")
    if max_duration_str:
        try: val = int(max_duration_str); duration_numeric_filter_parts['$lte'] = val; active_filters_summary.setdefault('duration', {})['max'] = val
        except ValueError: print(f"  [WARN] Valeur max_duration invalide: {max_duration_str}")
    if duration_numeric_filter_parts: all_match_conditions.append({'numericRuntime': duration_numeric_filter_parts})
    
    # Filtres numériques pour l'année (min/max).
    min_year_str = request.args.get('min_year')
    max_year_str = request.args.get('max_year')
    year_range_filter_parts = {}
    if min_year_str:
        try: year_val = int(min_year_str); year_range_filter_parts['$gte'] = year_val; active_filters_summary.setdefault('year_range', {})['min'] = year_val
        except ValueError: print(f"  [WARN] Valeur min_year invalide: {min_year_str}")
    if max_year_str:
        try: year_val = int(max_year_str); year_range_filter_parts['$lte'] = year_val; active_filters_summary.setdefault('year_range', {})['max'] = year_val
        except ValueError: print(f"  [WARN] Valeur max_year invalide: {max_year_str}")
    if year_range_filter_parts: all_match_conditions.append({'numericYear': year_range_filter_parts})
    
    # Filtre pour la note minimale.
    min_rating_str = request.args.get('min_rating')
    if min_rating_str:
        try: rating_val = float(min_rating_str); all_match_conditions.append({'numericRatingValue': {'$gte': rating_val}}); active_filters_summary['min_rating'] = rating_val
        except ValueError: print(f"  [WARN] Valeur min_rating invalide: {min_rating_str}")

    # Filtre pour le nombre de votes minimum.
    min_rating_count_str = request.args.get('min_rating_count')
    if min_rating_count_str:
        try: rating_count_val = int(min_rating_count_str); all_match_conditions.append({'numericRatingCount': {'$gte': rating_count_val}}); active_filters_summary['min_rating_count'] = rating_count_val
        except ValueError: print(f"  [WARN] Valeur min_rating_count invalide: {min_rating_count_str}")
    
    print(f"  Filtres Actifs Construits: {active_filters_summary if active_filters_summary else 'Aucun'}") # Log des filtres.
    
    # c) Ajout de l'étape $match à la pipeline si des conditions de filtrage existent.
    if all_match_conditions:
        match_stage_query = {'$and': all_match_conditions} if len(all_match_conditions) > 1 else all_match_conditions[0]
        initial_pipeline_stages.append({"$match": match_stage_query})

    # d) Construction des critères de tri pour l'étape $sort (utilisée dans la facette 'data').
    sort_stage_criteria = {}
    sort_az = request.args.get('sort_az') # Tri par nom (A-Z ou Z-A).
    if sort_az: sort_stage_criteria['name'] = 1 if sort_az == 'asc' else -1
    sort_year_param = request.args.get('sort_year') # Tri par année.
    if sort_year_param: sort_stage_criteria['numericYear'] = -1 if sort_year_param == 'asc' else 1 # NOTE: 'asc' pour année trie du plus récent au plus ancien.
    sort_duration_param = request.args.get('sort_duration') # Tri par durée.
    if sort_duration_param: sort_stage_criteria['numericRuntime'] = 1 if sort_duration_param == 'asc' else -1 
    
    if not sort_stage_criteria: # Tri par défaut si aucun critère spécifié.
        sort_stage_criteria = {"numericRatingValue": -1, "numericRatingCount": -1, "numericYear": -1}
        print("  Tri par défaut appliqué.")
    else:
        print(f"  Critères de Tri Appliqués: {sort_stage_criteria}")

    # --- 3. Construction de l'étape $facet ---
    # $facet permet d'exécuter plusieurs sous-pipelines d'agrégation sur le même ensemble de documents.
    # Une pour les données paginées ('data'), une autre pour les métadonnées (comptage total, 'metadata').
    facet_pipeline_stage = {
        "$facet": {
            "data": [ # Sous-pipeline pour récupérer les données de la page actuelle.
                {"$sort": sort_stage_criteria}, # Tri des résultats.
                {"$skip": (page - 1) * per_page}, # Pagination : sauter les documents des pages précédentes.
                {"$limit": per_page}, # Pagination : limiter au nombre de documents par page.
                { "$project": { # Sélection des champs à retourner pour chaque film.
                        "_id": 0, "name": 1, "year": "$numericYear", # Utilise les champs numériques convertis.
                        "poster_url": 1, "ImdbId": 1,
                        "ratingValue": "$numericRatingValue", "ratingCount": "$numericRatingCount", 
                        "runtime": "$numericRuntime", 
                        "genre": 1, "director.name": 1,
                    }
                }
            ],
            "metadata": [ # Sous-pipeline pour compter le nombre total de films correspondant aux filtres.
                {"$count": "total_films"}
            ]
        }
    }
    
    # Concaténation des étapes initiales avec l'étape $facet pour former la pipeline complète.
    full_aggregation_pipeline = initial_pipeline_stages + [facet_pipeline_stage]
    
    print(f"  Pipeline d'Agrégation MongoDB avec $facet:\n{json.dumps(full_aggregation_pipeline, indent=2)}") # Log de la pipeline.

    # --- 4. Exécution de la requête d'agrégation et traitement des résultats ---
    results_for_page = []
    total_films = 0

    if not init_mongodb() or collection is None:
        return jsonify({
            "films": [],
            "total_films": 0,
            "current_page": page,
            "per_page": per_page,
            "total_pages": 0
        }), 200
    
    try:
        aggregation_result = list(collection.aggregate(full_aggregation_pipeline)) # Exécution de la pipeline.
        
        if aggregation_result: # $facet retourne une liste avec un seul document.
            facet_output = aggregation_result[0]
            results_for_page = facet_output.get("data", []) # Récupération des films de la page.
            
            metadata_list = facet_output.get("metadata", []) # Récupération des métadonnées.
            if metadata_list: # Le comptage est dans le premier élément de 'metadata'.
                total_films = metadata_list[0].get("total_films", 0)
        
        print(f"  Nombre de résultats pour la page {page}: {len(results_for_page)}")
        print(f"  Nombre total de films (depuis $facet): {total_films}")

    except Exception as e: # Gestion des erreurs d'agrégation.
        print(f"  [ERREUR] Erreur lors de l'agrégation MongoDB avec $facet: {e}")
        return jsonify({
            "films": [],
            "total_films": 0,
            "current_page": page,
            "per_page": per_page,
            "total_pages": 0,
            "error": str(e)
        }), 200

    # --- 5. Calcul des informations de pagination finale et réponse JSON ---
    total_pages = 0
    if total_films > 0 and per_page > 0:
        total_pages = (total_films + per_page - 1) // per_page # Calcul du nombre total de pages.
    
    # Ajustement du numéro de page actuel si hors limites (par ex., si filtres réduisent le nb de pages).
    if page > total_pages and total_pages > 0: page = total_pages 
    elif page < 1 and total_pages > 0 : page = 1
    elif total_films == 0: page = 1; total_pages = 0


    return jsonify({ # Retourne la réponse JSON structurée.
        "films": results_for_page,
        "total_films": total_films,
        "current_page": page, # Page actuelle, potentiellement ajustée.
        "per_page": per_page,
        "total_pages": total_pages
    })

@app.errorhandler(404) # Gestionnaire d'erreur pour les erreurs 404 (Page Non Trouvée).
def page_not_found(e):
    """
    Sert une page 404 personnalisée lorsqu'une route non définie est accédée.
    """
    return render_template('404.html'), 404 # Renvoie le template 404.html avec le code HTTP 404.

# Point d'entrée principal de l'application.
if __name__ == '__main__':
    # Vérification basique au démarrage si le préchargement a échoué.
    if not films_precharges_pour_accueil and not stats_prechargees['top_rated_films']:
        print("AVERTISSEMENT CRITIQUE: Aucune donnée n'a pu être préchargée.")
        print("Vérifiez votre connexion MongoDB et le fichier .env")
    app.run(debug=True) # Lance le serveur de développement Flask. Mettre debug=False en production.