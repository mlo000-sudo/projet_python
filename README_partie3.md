# Partie 3 — Analyses et exportations

## 1. Statistiques panier (NumPy)
- Panier moyen : **134,34 €**
- Écart-type : **147,22 €** (ddof=0, population)
- Commandes au-dessus de la moyenne : **88 / 280**

## 2. CA par département
Voir `rapport.csv` — trié décroissant, avec nombre de commandes.
Les données sont enrichies via l'API `geo.api.gouv.fr` (code département + population).

## 3. Top 5 villes
Voir section `top5_villes` de `rapport.json`.

## 4. Le CA est-il proportionnel à la population ?
Coefficient de Pearson calculé sur les 5 villes du top : **voir `rapport.json`**.
Interprétation automatique dans `ca_vs_population.interpretation`.
**Nuance** : la population ne capture pas le pouvoir d'achat, le tourisme,
la présence d'entreprises B2B, les villes étudiantes. Une corrélation
élevée ne prouve pas la causalité.

## 5. Qualité des données
Sur 302 lignes brutes, **22 lignes rejetées (7,28 %)** :
- lignes vides : 3 (0,99 %)
- quantités illisibles : 2 (0,66 %)
- prix illisibles : 2 (0,66 %)
- quantités/prix négatifs ou nuls : 3 (0,99 %)
- codes postaux invalides : 5 (1,66 %)
- références dupliquées : 7 (2,32 %)

Règle de priorité : un rejet = un motif (pas de double comptage).
Les analyses portent sur les **280 commandes valides**.

## 6. Choix techniques
- `code_postal` et `code_departement` conservés en **str** (jamais int).
- `np.std(ddof=0)` : écart-type de population.
- Population par ville agrégée avec `max` (constante par ville).
- API : cache mémoire + retry (3 tentatives, timeout 15s).
- `_json_safe` convertit `np.nan`/`np.inf` en `null` avant `json.dump`.

## Note sur les dépendances
La Partie 3 consomme les sorties des Parties 1 (`lecture.py`) et 2
(`enrichissement.py`). Pour permettre le développement et les tests
en isolation, `mock_data.py` simule ces modules en chargeant directement
`1_commandes.csv` et en appelant l'API. Une fois les Parties 1 et 2 livrées,
remplacer l'import dans `main_analyse.py` par les vrais modules.