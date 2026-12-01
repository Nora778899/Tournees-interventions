SEUIL = 0.5
def filtrer_score(df, geo):
    mauvais = geo[geo["score"] < SEUIL] 
    print(len(mauvais), "adresses écartées (score < 0.5) :") 
    print(mauvais[["adresse", "ville", "score"]]) 
    df = df.merge(geo, on=["adresse", "ville", "code_postal"]) 
    nb = (df["score"] < SEUIL).sum() 
    print(nb, "interventions écartées") 
    return df[df["score"] >= SEUIL].copy()
