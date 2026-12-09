import pandas as pd
SEUIL_CONFIANCE = 0.5
def filtrer_score(df: pd.DataFrame, geo: pd.DataFrame) -> pd.DataFrame:
    rejetees = geo[geo["score"] < SEUIL_CONFIANCE] 
    print(f"Adresses écartées (score < {SEUIL_CONFIANCE}) : " f"{len(rejetees)}")   
    if len(rejetees) > 0:       
        colonnes = ["adresse", "ville", "code_postal", "score"]       
        print(rejetees[colonnes].to_string(index=False))   
    cles = ["adresse", "ville", "code_postal"]    
    df_merge = df.merge(geo, on=cles, how="left")   
    sans_geo = df_merge["score"].isna().sum()    
    if sans_geo > 0:
        print(f"Interventions sans géocodage (erreur API) : 
        " f"{sans_geo}") 
    nb_rejetees = (df_merge["score"] < SEUIL_CONFIANCE).sum() 
    print(f"Interventions écartées (score faible) : {nb_rejetees}") 
    return df_merge[df_merge["score"] >= SEUIL_CONFIANCE].copy()
