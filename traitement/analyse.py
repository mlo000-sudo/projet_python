"""Analyse des commandes e-commerce — Partie 3."""
import numpy as np
import pandas as pd

SEUIL_ALERTE_REJET_PCT = 20.0


def chiffre_affaires_par_departement(df: pd.DataFrame) -> pd.DataFrame:
    """CA par département, trié décroissant, avec le nombre de commandes."""
    if df.empty:
        return pd.DataFrame(
            columns=["codeDepartement", "chiffre_affaires", "nb_commandes"]
        )
    result = (
        df.groupby("codeDepartement", dropna=False)
        .agg(
            chiffre_affaires=("montant", "sum"),
            nb_commandes=("reference", "nunique"),
        )
        .reset_index()
        .sort_values("chiffre_affaires", ascending=False)
        .reset_index(drop=True)
    )
    result["chiffre_affaires"] = result["chiffre_affaires"].round(2)
    return result


def statistiques_panier(df: pd.DataFrame) -> dict:
    """Panier moyen, écart-type, nb de commandes au-dessus de la moyenne (NumPy)."""
    if df.empty:
        return {
            "panier_moyen": 0.0,
            "ecart_type": 0.0,
            "nb_commandes_au_dessus_moyenne": 0,
            "nb_commandes_total": 0,
        }
    montants = df["montant"].to_numpy(dtype=float)
    moyenne = float(np.mean(montants))
    return {
        "panier_moyen": round(moyenne, 2),
        "ecart_type": round(float(np.std(montants, ddof=0)), 2),
        "nb_commandes_au_dessus_moyenne": int(np.sum(montants > moyenne)),
        "nb_commandes_total": int(montants.size),
    }


def top5_villes_ca(df: pd.DataFrame) -> pd.DataFrame:
    """5 villes au plus gros CA, avec population."""
    if df.empty:
        return pd.DataFrame(
            columns=["ville", "codeDepartement", "chiffre_affaires", "population"]
        )
    result = (
        df.groupby(["ville", "codeDepartement"], as_index=False)
        .agg(
            chiffre_affaires=("montant", "sum"),
            population=("population", "max"),
        )
        .sort_values("chiffre_affaires", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    result["chiffre_affaires"] = result["chiffre_affaires"].round(2)
    return result


def correlation_ca_population(top5: pd.DataFrame) -> dict:
    """Le CA est-il proportionnel à la population ?"""
    if top5.empty or top5["population"].std() == 0:
        return {
            "correlation_pearson": None,
            "interpretation": "Données insuffisantes pour conclure",
        }
    ca = top5["chiffre_affaires"].to_numpy(dtype=float)
    pop = top5["population"].to_numpy(dtype=float)
    corr = float(np.corrcoef(ca, pop)[0, 1])
    if corr > 0.8:
        interp = "CA proportionnel à la population"
    elif corr > 0.5:
        interp = "Corrélation modérée, proportionnalité non démontrée"
    else:
        interp = "Pas de proportionnalité claire"
    return {"correlation_pearson": round(corr, 3), "interpretation": interp}


def synthese_rejets(rejets: dict, nb_lignes_brutes: int) -> dict:
    """Comptage des rejets par motif + taux global."""
    total = sum(rejets.values())
    taux = round(100 * total / nb_lignes_brutes, 2) if nb_lignes_brutes else 0.0
    detail = {
        motif: {
            "nb": nb,
            "pct_du_fichier": round(100 * nb / nb_lignes_brutes, 2)
            if nb_lignes_brutes
            else 0.0,
        }
        for motif, nb in rejets.items()
    }
    return {
        "nb_lignes_brutes": nb_lignes_brutes,
        "nb_rejets_total": total,
        "taux_rejet_global_pct": taux,
        "detail_par_motif": detail,
    }


def alerte_qualite(synthese: dict) -> str:
    """Message d'alerte si le taux de rejet dépasse le seuil."""
    taux = synthese["taux_rejet_global_pct"]
    if taux >= SEUIL_ALERTE_REJET_PCT:
        return (
            f"⚠️ Taux de rejet élevé : {taux} % "
            f"({synthese['nb_rejets_total']} lignes sur "
            f"{synthese['nb_lignes_brutes']}). Vérifier la saisie source."
        )
    return f"Taux de rejet acceptable : {taux} %."