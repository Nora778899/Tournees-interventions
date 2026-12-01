import pandas as pd
from nettoyage import nettoyer
from geocodage import geocoder
from filtre_score import filtrer_score
from stats import stats
from distances import distances

def main():
    # Je charge le fichier CSV brut en forçant le code postal en texte pour ne pas perdre les zéros
    df_brut = pd.read_csv("data/4_interventions.csv", dtype={"code_postal": str}, encoding="utf-8")
    
    # Je lance le nettoyage et le dédoublonnage des données
    df_propre = nettoyer(df_brut)
    
    # Je récupère les coordonnées GPS via le cache JSON ou l'API BAN
    geo = geocoder(df_propre)
    
    # Je filtre les adresses dont le score de confiance est trop faible (< 0.5)
    df_valide = filtrer_score(df_propre, geo)
    
    # Si tout est vide (souvent un souci de connexion), j'arrête ici proprement
    if len(df_valide) == 0:
        print("Aucune intervention géocodée : vérifie ta connexion internet et relance le script.")
        return
        
    # Je calcule les totaux par technicien et par type d'intervention
    par_tech, par_type = stats(df_valide)
    
    # Je calcule la moyenne, l'écart-type et les kilomètres parcourus avec NumPy
    km = distances(df_valide)
    
    # J'assemble les résultats dans un seul tableau final
    bilan = par_tech.join(km)
    
    print("\n=== TABLEAU DE SYNTHÈSE FINAL ===")
    print(bilan)
    
    # Je cherche qui a fait le plus de km et qui a bossé le plus longtemps
    tech_max_km = bilan["km"].idxmax()
    tech_max_temps = bilan["duree_totale"].idxmax()
    km_max = bilan.loc[tech_max_km, "km"]
    heures_max = bilan.loc[tech_max_temps, "heures"]
    
    print(f"\nPlus de km : {tech_max_km} ({km_max} km)")
    print(f"Plus longtemps : {tech_max_temps} ({heures_max} h)")
    
    # Je compare les deux pour répondre à la question de départ
    if tech_max_km == tech_max_temps:
        print("Conclusion : c'est exactement le même technicien !")
    else:
        print("Conclusion : ce ne sont pas les mêmes techniciens.")

if __name__ == "__main__":
    main()