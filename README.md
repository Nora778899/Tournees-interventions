## Géocodage (geocodage.py)

- Une seule requête par adresse distincte (dictionnaire) : 55 appels au lieu de 277.
- Résultats gardés en cache dans `data/geocodage.json`.
- Si l'API ne répond pas, on réessaie une fois. Sinon, l'adresse est comptée en erreur.

**Résultat : 17 adresses sur 55 ont un score < 0,5.**
L'API répond 200 même pour une fausse adresse : seul le score permet de la repérer.
La plupart des adresses écartées sont génériques (« place de la Mairie », « chemin du Moulin »).

Limite : si le CSV change, supprimer `data/geocodage.json` avant de relancer.