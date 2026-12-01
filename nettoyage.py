import pandas as pd

FAUSSES_ADRESSES = ["", "n/a", "adresse inconnue", "?"]


def retirer(df: pd.DataFrame, garder: pd.Series, motif: str,
            rejets: dict) -> pd.DataFrame:
    avant = len(df)
    df = df[garder].copy()
    rejets[motif] = avant - len(df)
    return df


def nettoyer_adresses(df: pd.DataFrame, rejets: dict) -> pd.DataFrame:
    df = retirer(df, df.notna().any(axis=1), "lignes_vides", rejets)

    colonnes = ["technicien", "adresse", "ville", "code_postal", "type"]
    for col in colonnes:
        df[col] = df[col].fillna("").astype(str).str.strip()
    df["ville"] = df["ville"].str.title()

    adresse = df["adresse"].str.lower()
    df = retirer(df, ~adresse.isin(FAUSSES_ADRESSES),
                 "adresses_invalides", rejets)
    df = retirer(df, df["technicien"] != "",
                 "techniciens_vides", rejets)
    cp_ok = df["code_postal"].str.fullmatch(r"\d{5}")
    df = retirer(df, cp_ok, "codes_postaux_invalides", rejets)
    return df


def nettoyer_durees(df: pd.DataFrame, rejets: dict) -> pd.DataFrame:
    df = df.copy()
    df["duree_minutes"] = pd.to_numeric(df["duree_minutes"],
                                        errors="coerce")
    df = retirer(df, df["duree_minutes"] > 0,
                 "durees_invalides", rejets)
    df["duree_minutes"] = df["duree_minutes"].astype(int)
    df["date"] = pd.to_datetime(df["date"])
    return df


def nettoyer(df: pd.DataFrame) -> pd.DataFrame:
    depart = len(df)
    rejets = {}
    df = nettoyer_adresses(df, rejets)
    df = nettoyer_durees(df, rejets)
    df = retirer(df, ~df.duplicated(), "doublons", rejets)

    print(f"Lignes lues : {depart}")
    for motif, nombre in rejets.items():
        print(f"  rejetées ({motif}) : {nombre}")
    print(f"Lignes retenues : {len(df)}")
    return df


if __name__ == "__main__":
    brut = pd.read_csv("data/4_interventions.csv",
                       dtype={"code_postal": str}, encoding="utf-8")
    print(brut.head(3))
    propre = nettoyer(brut)
    print(propre.head(3))