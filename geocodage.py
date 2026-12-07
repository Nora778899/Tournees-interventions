
import pandas as pd
import requests
import json
import time
import os


URL_BAN = "https://api-adresse.data.gouv.fr/search/"
CACHE_PATH = "data/geocodage.json"


def geocoder_une_adresse(adresse, ville, code_postal):

    params = {
        "q": adresse + " " + ville,
        "postcode": code_postal,
        "limit": 1
    }

    reponse = requests.get(URL_BAN, params=params, timeout=10)

    # Vérifier si la requête a fonctionné
    if reponse.status_code != 200:
        print(f"Erreur {reponse.status_code} pour : {adresse}, {code_postal}")
        return None

    donnees = reponse.json()
    features = donnees["features"]

    # Vérifier si l'API a trouvé une adresse
    if len(features) == 0:
        return None, None, 0.0

    premier = features[0]

    lon, lat = premier["geometry"]["coordinates"]
    score = premier["properties"]["score"]

    return lat, lon, score


def geocoder(df):

    # Vérifier si le fichier JSON existe déjà
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            donnees = json.load(f)

        return pd.DataFrame(donnees)

    # Récupérer les adresses uniques
    adresses = df[["adresse", "ville", "code_postal"]].drop_duplicates()

    resultats = []

    erreurs = 0

    # Parcourir les adresses
    for index, ligne in adresses.iterrows():

        adresse = ligne["adresse"]
        ville = ligne["ville"]
        code_postal = ligne["code_postal"]

        # Géocoder l'adresse
        geo = geocoder_une_adresse(adresse, ville, code_postal)

        # Faire une pause entre les requêtes
        time.sleep(0.1)

        # Vérifier si la requête a échoué
        if geo is None:
            erreurs += 1
            continue

        lat, lon, score = geo

        # Ajouter le résultat à la liste
        resultats.append({
            "adresse": adresse,
            "ville": ville,
            "code_postal": code_postal,
            "lat": lat,
            "lon": lon,
            "score": score
        })

    print(len(resultats), "adresses géocodées")
    print(erreurs, "erreurs")

    # Enregistrer les résultats dans le fichier JSON
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(resultats, f, indent=2, ensure_ascii=False)

    # Retourner les résultats sous forme de DataFrame(tableau pandas au lieu d'une liste de dictionnaires)
    return pd.DataFrame(resultats)