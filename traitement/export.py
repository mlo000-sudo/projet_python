"""Export des rapports — Partie 3."""
import json
import numpy as np
import pandas as pd


def _json_safe(obj):
    """Convertit les types NumPy/Pandas en types JSON natifs."""
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return None if np.isnan(obj) else float(obj)
    if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
        return None
    return obj


def exporter_rapport_csv(ca_dept: pd.DataFrame, chemin: str = "rapport.csv") -> None:
    """Exporte le CA par département en CSV."""
    ca_dept.to_csv(chemin, index=False, encoding="utf-8")


def exporter_rapport_json(rapport: dict, chemin: str = "rapport.json") -> None:
    """Exporte le rapport complet en JSON."""
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(_json_safe(rapport), f, ensure_ascii=False, indent=2)


def construire_rapport(df, ca_dept, stats, top5, corr, synthese, alerte) -> dict:
    """Assemble toutes les analyses dans un dict prêt à exporter."""
    return {
        "meta": {"nb_commandes_valides": int(len(df))},
        "chiffre_affaires_par_departement": ca_dept.to_dict(orient="records"),
        "statistiques_panier": stats,
        "top5_villes": top5.to_dict(orient="records"),
        "ca_vs_population": corr,
        "qualite_donnees": {
            "synthese_rejets": synthese,
            "alerte": alerte,
        },
    }