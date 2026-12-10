
import pandas as pd
import numpy as np


def haversine(lat1, lon1, lat2, lon2):

    R = 6371

    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )

    return 2 * R * np.arcsin(np.sqrt(a))


def distances(df):

    # Calcul des durées
    durees = df["duree_minutes"].to_numpy()

    print("Durée moyenne :", round(np.mean(durees), 1), "minutes")
    print("Écart-type :", round(np.std(durees), 1), "minutes")

    # Trier par technicien et par date
    df = df.sort_values(["technicien", "date"], kind="mergesort")

    km_par_tech = {}

    # Calculer les kilomètres de chaque technicien
    for tech, groupe in df.groupby("technicien"):

        lat = groupe["lat"].to_numpy()
        lon = groupe["lon"].to_numpy()

        if len(lat) > 1:
            dist = haversine(lat[:-1], lon[:-1], lat[1:], lon[1:])
            km_par_tech[tech] = round(float(np.sum(dist)), 1)
        else:
            km_par_tech[tech] = 0

    # Trier les techniciens par kilomètres décroissants
    resultat = pd.Series(km_par_tech, name="km")
    resultat = resultat.sort_values(ascending=False)

    print("\nKilomètres par technicien :")
    print(resultat)

    return resultat


# Tester la formule
if __name__ == "__main__":

    distance = haversine(48.8566, 2.3522, 43.2965, 5.3698)

    print("Distance Paris - Marseille :", round(float(distance), 1), "Km")
