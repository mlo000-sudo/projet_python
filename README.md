# Analyse de commandes e-commerce

Projet de programmation Python. Sujet 1 : commandes e-commerce.

## Ce que fait le programme

L'objectif du projet est de partir du fichier brut `commandes.csv` (302 commandes, volontairement sale) pour :

1. lire et explorer le fichier ;
2. le nettoyer et compter les rejets par motif ;
3. enrichir chaque commande avec le département et la population de sa commune, grâce à l'API [geo.api.gouv.fr](https://geo.api.gouv.fr/communes) ;
4. analyser les commandes : chiffre d'affaires par département, panier moyen, écart-type, top 5 des villes ;
5. produire `rapport.csv`, `rapport.json` et un bilan dans la console.

**État actuel :** les quatre modules sont écrits, mais ils ne sont pas encore tous reliés dans `main.py`. La section « État du projet » détaille ce qui fonctionne et ce qui manque.

## Installation

Il faut Python 3.10 ou plus récent.

```bash
git clone https://github.com/mlo000-sudo/projet_python.git
cd projet_python
python -m venv .venv
```

Activer l'environnement :

- Windows (PowerShell) : `.venv\Scripts\Activate.ps1`
- macOS / Linux : `source .venv/bin/activate`

Le fichier `requirements.txt` n'a pas encore été généré. Installez les dépendances à la main :

```bash
pip install pandas numpy requests
```

## Lancement

```bash
python main.py
```

Dans l'état actuel, `main.py` lance **la lecture et le nettoyage** et affiche dans la console :

- le nombre de rejets par motif ;
- le nombre de commandes retenues ;
- les types des colonnes, un aperçu des commandes, les valeurs manquantes restantes et les montants calculés.

Il ne produit pas encore `rapport.csv` ni `rapport.json` (voir plus bas).

Le module API peut être testé seul :

```bash
python traitement/enrichissement.py
```

Il affiche les informations de Nice (code postal `06000`), puis `None` pour un code postal inexistant.

## Organisation du code

Le code est découpé en modules dans le dossier `traitement/` : `lecture.py` pour lire et nettoyer le CSV, `enrichissement.py` pour l'API, `analyse.py` pour les calculs et `export.py` pour les fichiers de sortie. `main.py` sert de point d'entrée.

## Où en est le projet

### Partie 1 : lecture et nettoyage

Le code postal et la référence sont lus en texte pour garder le zéro de `06000`. On retire les espaces, puis on écarte les lignes avec un champ vide, une quantité ou un prix illisible, négatif ou nul, ou une date invalide. Chaque ligne rejetée n'est comptée qu'une fois.

Pour les doublons, on se base sur la référence : si elle apparaît deux fois, c'est la même commande saisie deux fois, donc on garde la première.

Résultat sur le fichier : 302 lignes lues, 282 gardées, 20 rejetées (6 champs manquants, 4 quantités invalides, 3 prix invalides, 7 doublons).

Il manque encore le rejet des codes postaux invalides (`abcde`, `3100`, `750010`, `690O2`) et la mise en forme de la casse des villes (`NICE` et `Nice` sont comptées comme deux villes différentes).

### Partie 2 : API

La fonction d'appel vérifie que le statut vaut 200, gère le cas où l'API ne trouve rien et renvoie `None` en cas de problème. On utilise un dictionnaire pour n'appeler l'API qu'une fois par code postal, soit une quarantaine d'appels au lieu de 280. Cette partie a été testée avec la vraie API.

### Partie 3 : analyse et export

Le chiffre d'affaires est calculé par département et par ville avec `groupby`, et NumPy sert pour le panier moyen, l'écart-type et le nombre de commandes au-dessus de la moyenne. Cette partie a été testée à part, avec sa propre version du nettoyage.

### Ce qu'il reste à faire

- relier les trois parties dans `main.py` pour produire `rapport.csv` et `rapport.json` ;
- utiliser les mêmes noms de colonnes partout (`montant` et `codeDepartement`) ;
- mettre les deux rapports au format demandé ;
- générer `requirements.txt`, ajouter `.venv/` au `.gitignore` et renommer `_init_.py` en `__init__.py`.

## Ce qu'on a trouvé

Ces chiffres viennent du test de la partie 3, sur 280 commandes. Ils peuvent un peu changer une fois tout relié.

Le panier moyen est de 134,34 €, avec un écart-type de 147,22 €. Les montants sont donc très variables, et seulement 88 commandes sur 280 dépassent la moyenne.

Top 5 des villes par chiffre d'affaires :

| Ville | CA (€) | Population |
|---|---|---|
| Angers | 2 385,10 | 159 022 |
| Besançon | 2 114,80 | 118 489 |
| Nancy | 1 676,50 | 103 671 |
| Tours | 1 506,00 | 139 259 |
| Nice | 1 502,50 | 357 737 |

**Le CA est-il proportionnel à la population ?** Non. Nice a plus du double d'habitants que les autres villes du top 5, mais elle arrive dernière. Angers, beaucoup moins peuplée, fait le plus gros chiffre d'affaires. Avec seulement 5 villes, on ne peut pas tirer de conclusion définitive, mais la population ne semble pas expliquer le CA.

## Équipe

- Soumaila Komota : lecture et nettoyage
- Mohamed Lo : enrichissement avec l'API
- Laetitia : analyse et export