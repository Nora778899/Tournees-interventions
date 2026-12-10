import pandas as pd

from nettoyage import nettoyer
from geocodage import geocoder
from filtre_score import filtrer_score
from stats import stats
from distances import distances

CHEMIN_CSV = "data/4_interventions.csv"


def main() -> None:
    # Étapes 1 & 2 : chargement et nettoyage des données brutes
    df_brut = pd.read_csv(
        CHEMIN_CSV,
        dtype={"code_postal": str},
        encoding="utf-8",
    )
    df_propre = nettoyer(df_brut)

    # Étape 3 : géocodage des adresses uniques (cache JSON ou API BAN)
    geo = geocoder(df_propre)

    # Étape 4 : jointure et filtrage des scores de confiance < 0.5
    df_valide = filtrer_score(df_propre, geo)

    if len(df_valide) == 0:
        print("Aucune intervention géocodée : vérifiez internet et relancez.")
        return

    # Étape 5 : statistiques par technicien et par type d'intervention
    par_tech, _ = stats(df_valide)

    # Étape 6 : statistiques NumPy et distances cumulées (Haversine)
    km = distances(df_valide)

    # Étape 7 : tableau de synthèse final et réponse à la question
    bilan = par_tech.join(km)
    bilan["km"] = bilan["km"].fillna(0.0)

    print("\n=== TABLEAU DE SYNTHÈSE FINAL ===")
    print(bilan)

    tech_max_km = bilan["km"].idxmax()
    tech_max_temps = bilan["duree_totale"].idxmax()
    km_max = bilan.loc[tech_max_km, "km"]
    heures_max = bilan.loc[tech_max_temps, "heures"]

    print(f"\nPlus de km : {tech_max_km} ({km_max} km)")
    print(f"Plus longtemps : {tech_max_temps} ({heures_max} h)")

    if tech_max_km == tech_max_temps:
        print("Conclusion : c'est le même technicien.")
    else:
        print("Conclusion : ce ne sont pas les mêmes techniciens.")


if __name__ == "__main__":
    main()