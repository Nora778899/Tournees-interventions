
import pandas as pd


# Nettoyer les données du fichier CSV
def nettoyer(df):

    # Supprimer les lignes entièrement vides
    df = df.dropna(how="all").copy()

    # Remplacer les valeurs manquantes et enlever les espaces
    colonnes = ["technicien", "adresse", "ville", "code_postal", "type"]

    for col in colonnes:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Mettre les villes en casse titre
    df["ville"] = df["ville"].str.title()

    # Supprimer les adresses vides ou invalides
    fausses_adresses = ["", "n/a", "adresse inconnue", "?"]

    df = df[~df["adresse"].str.lower().isin(fausses_adresses)]

    # Supprimer les lignes sans technicien
    df = df[df["technicien"] != ""]

    # Garder les codes postaux de 5 chiffres
    df = df[df["code_postal"].str.fullmatch(r"\d{5}")]

    # Convertir les durées en nombres
    df["duree_minutes"] = pd.to_numeric(
        df["duree_minutes"], errors="coerce"
    )

    # Garder uniquement les durées positives
    df = df[df["duree_minutes"] > 0].copy()

    # Convertir les durées en entiers
    df["duree_minutes"] = df["duree_minutes"].astype(int)

    # Convertir les dates
    df["date"] = pd.to_datetime(df["date"])

    # Supprimer les doublons
    df = df.drop_duplicates()

    return df


# Exécuter le programme
if __name__ == "__main__":

    # Lire le fichier CSV
    df = pd.read_csv(
        "data/4_interventions.csv",
        dtype={"code_postal": str},
        encoding="utf-8"
    )

    print("Nombre de lignes au départ :", len(df))

    # Nettoyer les données
    df = nettoyer(df)

    print("Nombre de lignes après nettoyage :", len(df))

    # Afficher les premières lignes
    print("\nAperçu des données nettoyées :")
    print(df.head(3))

    # Afficher les types des colonnes
    print("\nTypes des colonnes :")
    print(df.dtypes)
