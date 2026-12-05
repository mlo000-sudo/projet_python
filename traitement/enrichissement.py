
import requests


def recuperer_infos_commune(code_postal):
    url = "https://geo.api.gouv.fr/communes"

    params = {
        "codePostal": code_postal,
        "fields": "nom,codeDepartement,population"
    }

    try:
        reponse = requests.get(url, params=params, timeout=5)

        if reponse.status_code == 200:
            resultat = reponse.json()
            return resultat if resultat else None

        return None

    except requests.exceptions.RequestException:
        return None


if __name__ == "__main__":
    print(recuperer_infos_commune("35000"))
