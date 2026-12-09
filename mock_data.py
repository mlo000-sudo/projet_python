"""Partie 3 — version autonome.

Charge et nettoie 1_commandes.csv, puis enrichit via l'API geo.api.gouv.fr.
Remplace temporairement lecture.py et enrichissement.py (parties 1 et 2).
"""
import re
import time
import requests
import pandas as pd

CSV_PATH = "1_commandes.csv"

REJETS = {
    "ligne_vide": 0,
    "reference_manquante": 0,
    "quantite_invalide": 0,
    "prix_invalide": 0,
    "quantite_ou_prix_negatif_ou_nul": 0,
    "code_postal_invalide": 0,
    "doublon_reference": 0,
}
NB_LIGNES_BRUTES = 0


def get_nb_lignes_brutes() -> int:
    """Accesseur : évite le bug d'import par valeur."""
    return NB_LIGNES_BRUTES


def _to_float(x):
    """Convertit en float, ou None si illisible."""
    if x is None:
        return None
    s = str(x).strip().replace(",", ".").replace(" ", "")
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _cp_valide(cp) -> bool:
    """Un code postal français valide = exactement 5 chiffres."""
    if cp is None:
        return False
    return bool(re.fullmatch(r"\d{5}", str(cp).strip()))


def charger_et_nettoyer(chemin_csv: str = CSV_PATH) -> pd.DataFrame:
    """Lit, nettoie, calcule 'total', déduplique."""
    global NB_LIGNES_BRUTES
    for k in REJETS:
        REJETS[k] = 0

    df_brut = pd.read_csv(chemin_csv, dtype=str, keep_default_na=False)
    NB_LIGNES_BRUTES = len(df_brut)

    lignes_valides = []
    references_vues = set()

    for _, row in df_brut.iterrows():
        ref = str(row.get("reference", "")).strip()
        qte_raw = row.get("quantite", "")
        prix_raw = row.get("prix_unitaire", "")
        cp = str(row.get("code_postal", "")).strip()

        if all(str(v).strip() == "" for v in row.values):
            REJETS["ligne_vide"] += 1
            continue
        if ref == "":
            REJETS["reference_manquante"] += 1
            continue
        qte = _to_float(qte_raw)
        if qte is None:
            REJETS["quantite_invalide"] += 1
            continue
        prix = _to_float(prix_raw)
        if prix is None:
            REJETS["prix_invalide"] += 1
            continue
        if qte <= 0 or prix <= 0:
            REJETS["quantite_ou_prix_negatif_ou_nul"] += 1
            continue
        if not _cp_valide(cp):
            REJETS["code_postal_invalide"] += 1
            continue
        if ref in references_vues:
            REJETS["doublon_reference"] += 1
            continue
        references_vues.add(ref)

        lignes_valides.append({
            "reference": ref,
            "client": str(row.get("client", "")).strip(),
            "ville": str(row.get("ville", "")).strip(),
            "code_postal": cp,
            "produit": str(row.get("produit", "")).strip(),
            "quantite": int(qte),
            "prix_unitaire": float(prix),
            "date": str(row.get("date", "")).strip(),
            "total": round(qte * prix, 2),
        })

    return pd.DataFrame(lignes_valides)


_API_CACHE: dict[str, tuple[str, int]] = {}


def _api_lookup(code_postal: str, max_retries: int = 3) -> tuple[str, int]:
    """Retourne (code_departement, population) pour un CP. Cache + retry."""
    if code_postal in _API_CACHE:
        return _API_CACHE[code_postal]
    url = "https://geo.api.gouv.fr/communes"
    params = {"codePostal": code_postal, "fields": "nom,codeDepartement,population"}
    last_err = None
    for tentative in range(1, max_retries + 1):
        try:
            r = requests.get(url, params=params, timeout=15)
            r.raise_for_status()
            data = r.json()
            if not data:
                result = ("NA", 0)
            else:
                commune = max(data, key=lambda c: c.get("population", 0) or 0)
                result = (
                    str(commune.get("codeDepartement", "NA")),
                    int(commune.get("population", 0) or 0),
                )
            _API_CACHE[code_postal] = result
            return result
        except Exception as e:
            last_err = e
            print(f"  [API] tentative {tentative}/{max_retries} CP {code_postal}: {type(e).__name__}")
            time.sleep(1)
    print(f"  [API] ÉCHEC définitif CP {code_postal}: {last_err}")
    result = ("NA", 0)
    _API_CACHE[code_postal] = result
    return result


def enrichir(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute code_departement + population (cache pour éviter les appels répétés)."""
    df = df.copy()
    cps = df["code_postal"].unique()
    print(f"  {len(cps)} codes postaux distincts à interroger...")
    enrichis = df["code_postal"].map(_api_lookup)
    df["code_departement"] = enrichis.map(lambda t: t[0])
    df["population"] = enrichis.map(lambda t: t[1])
    return df