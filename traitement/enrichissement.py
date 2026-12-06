
import requests
import pandas as pd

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
            return cache[code_postal]

        return None

    except requests.exceptions.RequestException:
        return None


def enrichir_commandes(donnees):
    donnees = donnees.copy()

    donnees["codeDepartement"] = None
    donnees["population"] = None

    return donnees


if __name__ == "__main__":
    print(recuperer_infos_commune("35000"))
    print(recuperer_infos_commune("35000"))

    print(cache)
