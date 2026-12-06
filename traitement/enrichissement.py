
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

    for index, ligne in donnees.iterrows():
        code_postal = str(ligne["code_postal"]).strip()

        resultat = recuperer_infos_commune(code_postal)

        if resultat:
            donnees.at[index, "codeDepartement"] = resultat[0]["codeDepartement"]
            donnees.at[index, "population"] = resultat[0]["population"]

    return donnees
