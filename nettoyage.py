import pandas as pd

# Fausses adresses à enlever
FAUSSES_ADRESSES = ["", "n/a", "adresse inconnue", "?"]


# Enleve des lignes et compte combien
def retirer(df: pd.DataFrame, garder: pd.Series, motif: str,
            rejets: dict) -> pd.DataFrame:
    avant = len(df)
    df = df[garder].copy()
    rejets[motif] = avant - len(df)
    return df


# Etape 1 : nettoyer les adresses
def nettoyer_adresses(df: pd.DataFrame, rejets: dict) -> pd.DataFrame:
    # Lignes vides
    df = retirer(df, df.notna().any(axis=1), "lignes_vides", rejets)

    # Enlever les espaces
    colonnes = ["technicien", "adresse", "ville", "code_postal", "type"]
    for col in colonnes:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Première lettre en majuscule au début des villes
    df["ville"] = df["ville"].str.title()

    # fausses adresses
    adresse = df["adresse"].str.lower()
    df = retirer(df, ~adresse.isin(FAUSSES_ADRESSES),
                 "adresses_invalides", rejets)

    # Pas de technicien
    df = retirer(df, df["technicien"] != "",
                 "techniciens_vides", rejets)

    # Code postal pas à 5 chiffres
    cp_ok = df["code_postal"].str.fullmatch(r"\d{5}")
    df = retirer(df, cp_ok, "codes_postaux_invalides", rejets)
    return df


# Étape 2 : nettoyer les durées
def nettoyer_durees(df: pd.DataFrame, rejets: dict) -> pd.DataFrame:
    df = df.copy()

    # Durée en nombre
    df["duree_minutes"] = pd.to_numeric(df["duree_minutes"],
                                        errors="coerce")

    # Durée pas positive
    df = retirer(df, df["duree_minutes"] > 0,
                 "durees_invalides", rejets)

    # Durée en entier
    df["duree_minutes"] = df["duree_minutes"].astype(int)

    # Date en vraie date
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
    return df


# Nettoyage complet
def nettoyer(df: pd.DataFrame) -> pd.DataFrame:
    depart = len(df)
    rejets = {}

    df = nettoyer_adresses(df, rejets)
    df = nettoyer_durees(df, rejets)

    # Doublons
    df = retirer(df, ~df.duplicated(), "doublons", rejets)

    # Bilan
    print(f"Lignes lues : {depart}")
    for motif, nombre in rejets.items():
        print(f"  rejetées ({motif}) : {nombre}")
    print(f"Lignes retenues : {len(df)}")

    # Enregistrer le fichier propre
    df.to_csv("data/interventions_propres.csv", index=False,
              encoding="utf-8")
    return df


# Test : python nettoyage.py
if __name__ == "__main__":
    brut = pd.read_csv("data/4_interventions.csv",
                       dtype={"code_postal": str}, encoding="utf-8")

    # Aperçu des données
    brut.info()
    print(brut["technicien"].value_counts())

    propre = nettoyer(brut)
    propre.info()