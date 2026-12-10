# Tournées d'interventions — Nettoyage, géocodage, statistiques et distances

Projet réalisé en équipe autour du jeu de données `data/4_interventions.csv` afin de nettoyer les données d'interventions, géocoder les adresses via l'API de la Base Adresse Nationale (BAN), filtrer les résultats selon un score de confiance, calculer les statistiques et estimer les distances parcourues à vol d'oiseau[cite: 1, 2].

## Objectif

Déterminer quel technicien parcourt le plus de kilomètres et vérifier s'il correspond également à celui qui cumule le temps d'intervention le plus long[cite: 1, 2].

## Répartition de l'équipe et structure du dépôt

- `main.py` (**Nora**) : orchestration globale des étapes 1 à 7 et affichage du bilan comparatif final[cite: 2].
- `nettoyage.py` (**Laitham**) : nettoyage des adresses, durées et dates, suppression des doublons, affichage du bilan par motif de rejet et export de `data/interventions_propres.csv`[cite: 2].
- `geocodage.py` (**Aissata**) : géocodage d'une seule requête par adresse distincte (dictionnaire : 55 appels au lieu de 277) via l'API BAN avec réessai unique en cas de non-réponse et cache local `data/geocodage.json`[cite: 1, 2].
- `filtre_score.py` (**Nassim**) : jointure à gauche (`how="left"`) et filtrage des adresses/interventions dont le score est inférieur à `0.5` (en distinguant les erreurs API)[cite: 1, 2].
- `stats.py` (**Yessine**) : totaux de durée (minutes et heures) et nombre d'interventions par technicien et par type d'intervention[cite: 1, 2].
- `distances.py` (**Wassim**) : calcul de la moyenne et de l'écart-type des durées avec NumPy, tri stable (`kind="mergesort"`) et cumul des distances de Haversine par technicien[cite: 1, 2].
- `README.md` (**Nora**) : documentation, méthodologie, limites et synthèse des résultats[cite: 2].
- `requirements.txt` : dépendances Python du projet[cite: 2].
- `.gitignore` : exclusion de `.venv/`, `__pycache__/` et `data/geocodage.json`[cite: 2].
- `data/4_interventions.csv` : jeu de données brut d'origine (301 lignes)[cite: 1, 2].

## Installation et exécution

1. Cloner le dépôt et se placer à la racine du projet :
   ```bash
   git clone <url-du-depot>
   cd Tournees-interventions
   ```

2. Créer et activer l'environnement virtuel, puis installer les dépendances :
   ```bash
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Lancer le programme complet depuis la racine du dépôt :
   ```bash
   python main.py
   ```

4. Tester un module individuellement (si besoin) :
   ```bash
   python nettoyage.py
   python geocodage.py
   python distances.py
   ```

5. Exemples de tests unitaires rapides :
   - `python distances.py` : vérifie la formule de Haversine sur **Paris → Marseille** (`660.5 km`)[cite: 2].
   - `python geocodage.py` : teste le géocodage unitaire (ex. Strasbourg `lat ≈ 48.6`, `lon ≈ 7.8`) et affiche les adresses de score `< 0.5` depuis le cache[cite: 2].

## Méthodologie et limites

- **API BAN et score de confiance :** L'API BAN (`https://api-adresse.data.gouv.fr/search/`) renvoie un statut HTTP `200` même pour une fausse adresse ou une adresse imprécise (avec un score `< 0.5`) ; seul le score permet donc de repérer ces résultats peu fiables. Si l'API ne répond pas, une nouvelle tentative est effectuée avant de compter l'adresse en erreur, et le cache `data/geocodage.json` n'est enregistré que lorsqu'aucune erreur n'est survenue[cite: 1, 2].
- **Limite du cache :** Si le fichier CSV d'entrée change, il faut supprimer `data/geocodage.json` avant de relancer le programme afin de régénérer le géocodage[cite: 2].
- **Limite sur les horaires :** Le fichier CSV d'origine ne comporte pas l'heure exacte des interventions. Lorsqu'un technicien effectue plusieurs interventions le même jour, l'ordre chronologique exact dans la journée reste inconnu ; un tri stable (`kind="mergesort"`) est utilisé pour préserver l'ordre du fichier[cite: 1, 2].

## Résultats

### 1. Bilan du nettoyage
- **Lignes lues :** 301
- **Rejets par motif :**
  - `lignes_vides` : 3
  - `adresses_invalides` : 5
  - `techniciens_vides` : 2
  - `codes_postaux_invalides` : 3
  - `durees_invalides` : 4
  - `doublons` : 7
- **Lignes retenues :** 277 (55 adresses distinctes géocodées en 55 appels API au lieu de 277, 0 erreur)[cite: 1, 2]

### 2. Filtrage du score (`< 0.5`)
- **Adresses distinctes écartées :** 17 sur 55 (la plupart étant des adresses génériques comme *« place de la Mairie »* ou *« chemin du Moulin »*)
- **Interventions écartées :** 77
- **Interventions valides retenues :** 200

### 3. Bilan par technicien (interventions valides)

| Technicien | Durée totale (min) | Nb interventions | Heures | Distance cumulée (km) |
| :--- | :---: | :---: | :---: | :---: |
| Leroy P. | 4215 | 47 | 70.2 | 20926.6 |
| Martin L. | 3120 | 37 | 52.0 | 18416.6 |
| Petit A. | 2655 | 26 | 44.2 | 12090.0 |
| Durand T. | 2520 | 35 | 42.0 | 17260.3 |
| Dubois C. | 2445 | 30 | 40.8 | 15394.2 |
| Moreau S. | 2145 | 25 | 35.8 | 9885.6 |

### 4. Bilan par type d'intervention (interventions valides)

| Type d'intervention | Durée totale (min) | Nb interventions | Heures |
| :--- | :---: | :---: | :---: |
| Mise en service | 4950 | 54 | 82.5 |
| Installation | 3630 | 43 | 60.5 |
| Maintenance | 3375 | 39 | 56.2 |
| Diagnostic | 2745 | 32 | 45.8 |
| Depannage | 2400 | 32 | 40.0 |

### 5. Statistiques NumPy et conclusion
- **Durée moyenne :** 85.5 minutes
- **Écart-type :** 51.4 minutes
- **Technicien parcourant le plus de kilomètres :** **Leroy P.** (20926.6 km)
- **Technicien cumulant le plus de temps d'intervention :** **Leroy P.** (4215 min / 70.2 h)
- **Conclusion :** **Oui, c'est le même technicien** (`Leroy P.`) qui cumule à la fois la plus grande distance parcourue à vol d'oiseau et le plus grand temps d'intervention[cite: 1, 2].