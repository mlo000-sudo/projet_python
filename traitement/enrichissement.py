import requests

cache = {}


def recuperer_infos_commune(code_postal):
    if code_postal in cache:
        return cache[code_postal]

    url = "https://geo.api.gouv.fr/communes"

    params = {
        "codePostal": code_postal,
        "fields": "nom,codeDepartement,population"
    }

    try:
        reponse = requests.get(url, params=params, timeout=5)

        if reponse.status_code == 200:
            resultat = reponse.json()
            cache[code_postal] = resultat if resultat else None
        else:
            cache[code_postal] = None

    except requests.exceptions.RequestException:
        cache[code_postal] = None

    return cache[code_postal]


def enrichir_commandes(donnees):
    donnees = donnees.copy()

    donnees["codeDepartement"] = None
    donnees["population"] = None

    # Interroger l'API une seule fois par code postal distinct
    appels_api = 0
    codes_postaux = donnees["code_postal"].astype(str).str.strip().unique()

    for code_postal in codes_postaux:
        if code_postal not in cache:
            recuperer_infos_commune(code_postal)
            appels_api += 1

    # Remplir les colonnes avec les réponses déjà rangées dans le cache
    for index, ligne in donnees.iterrows():
        code_postal = str(ligne["code_postal"]).strip()

        resultat = cache.get(code_postal)

        if resultat:
            donnees.at[index, "codeDepartement"] = resultat[0]["codeDepartement"]
            donnees.at[index, "population"] = resultat[0]["population"]

    return donnees, appels_api


if __name__ == "__main__":
    print(recuperer_infos_commune("06000"))
    print(recuperer_infos_commune("99999"))