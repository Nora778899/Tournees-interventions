import pandas as pd


def totaux(df: pd.DataFrame, colonne: str) -> pd.DataFrame:
    resultat = (
        df.groupby(colonne)["duree_minutes"]
        .agg(duree_totale="sum", nb_interventions="count")
        .sort_values("duree_totale", ascending=False)
    )
    resultat["heures"] = (resultat["duree_totale"] / 60).round(1)
    return resultat


def stats(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    par_tech = totaux(df, "technicien")
    par_type = totaux(df, "type")

    print("--- Bilan par technicien ---")
    print(par_tech)
    print("\n--- Bilan par type d'intervention ---")
    print(par_type)
    return par_tech, par_type