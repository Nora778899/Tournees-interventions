# Etape 3 : geocodage des adresses avec l'API BAN

import json
import os
import time

import pandas as pd
import requests 

from nettoyage import nettoyer

URL_BAN = "https://api-adresse.data.gouv.fr/search/"
CACHE_PATH = "data/geocodage.json"
COLONNES = ["adresse", "ville", "code_postal", "lat", "lon", "score"]

# nombre d'appels a l'API (pour le rapport)
BILAN_API = {"appels_api": 0, "erreurs": 0}


def geocoder_une(adresse: str, ville: str, cp: str) -> tuple:
    params = {"q": f"{adresse} {ville}", "postcode": cp, "limit": 1}
       # si l'API ne repond pas, on reessaie une fois
    for essai in range(2):
        BILAN_API["appels_api"] += 1
        try:
            reponse = requests.get(URL_BAN, params=params, timeout=10)
            break
        except requests.exceptions.RequestException:
            if essai == 1:
                print(f"Pas de réponse pour : {adresse}, {cp}")
                return None
            time.sleep(1)

    if reponse.status_code != 200:
        print(f"Erreur {reponse.status_code} pour : {adresse}, {cp}")
        return None

    donnees = reponse.json()
    # l'API peut repondre 200 sans aucun resultat
    if len(donnees["features"]) == 0:
        return None, None, 0.0

    premier = donnees["features"][0]
    # attention : l'API renvoie [longitude, latitude]
    lon, lat = premier["geometry"]["coordinates"]
    return lat, lon, premier["properties"]["score"]


def geocoder(df: pd.DataFrame) -> pd.DataFrame:
    # si le cache existe on ne rappelle pas l'API
    if os.path.exists(CACHE_PATH):
        print(f"Cache trouvé : lecture de {CACHE_PATH}")
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            return pd.DataFrame(json.load(f), columns=COLONNES)

    # une cle par adresse : (adresse, ville, code_postal)
    reponses = {}
    for _, ligne in df.iterrows():
        cle = (ligne["adresse"], ligne["ville"], ligne["code_postal"])
        if cle in reponses:
            continue
        geo = geocoder_une(*cle)
        time.sleep(0.1)  # pour eviter l'erreur 429
        if geo is None:
            BILAN_API["erreurs"] += 1
            reponses[cle] = None
            continue
        reponses[cle] = geo

    resultats = []
    for cle, geo in reponses.items():
        if geo is None:
            continue
        adresse, ville, cp = cle
        lat, lon, score = geo
        resultats.append({
            "adresse": adresse,
            "ville": ville,
            "code_postal": cp,
            "lat": lat,
            "lon": lon,
            "score": score,
        })

    print(f"{len(reponses)} adresses distinctes, "
          f"{BILAN_API['appels_api']} appels API, "
          f"{BILAN_API['erreurs']} en erreur")

    # on enregistre le cache seulement s'il n'y a pas eu d'erreur
    if BILAN_API["erreurs"] == 0:
        os.makedirs("data", exist_ok=True)
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(resultats, f, indent=2, ensure_ascii=False)
        print(f"Cache enregistré dans {CACHE_PATH}")
    else:
        print("Cache non enregistré : relancez le programme")
    return pd.DataFrame(resultats, columns=COLONNES)


if __name__ == "__main__":
    print(geocoder_une("24 place de la Mairie", "Strasbourg", "67000"))
    print(geocoder_une("999 rue Imaginaire", "Rennes", "35000"))

    # test sur tout le fichier
    brut = pd.read_csv("data/4_interventions.csv",
                       dtype={"code_postal": str}, encoding="utf-8")
    geo = geocoder(nettoyer(brut))
    faibles = geo[geo["score"] < 0.5]
    print(f"{len(geo)} adresses, {len(faibles)} avec un score < 0.5")
    print(faibles[["adresse", "ville", "score"]].to_string(index=False))