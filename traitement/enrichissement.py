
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
            return cache[code_postal]

        return None

    except requests.exceptions.RequestException:
        return None


if __name__ == "__main__":
    print(recuperer_infos_commune("35000"))
    print(recuperer_infos_commune("35000"))

    print(cache)
