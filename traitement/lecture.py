import pandas as pd


def lire_commandes():
    donnees = pd.read_csv(
        "commandes.csv",
        dtype={"code_postal": "string"}
    )
    return donnees


def nettoyer_donnees(donnees):
    donnees = donnees.copy()

    colonnes_texte = [
        "reference",
        "client",
        "ville",
        "code_postal",
        "produit"
    ]

    # 1. Nettoyer les espaces dans les textes
    for colonne in colonnes_texte:
        donnees[colonne] = (
            donnees[colonne]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    # 2. Convertir les quantités et les prix en nombres
    donnees["quantite"] = pd.to_numeric(
        donnees["quantite"],
        errors="coerce"
    )

    donnees["prix_unitaire"] = pd.to_numeric(
        donnees["prix_unitaire"],
        errors="coerce"
    )

    # 3. Convertir les dates
    donnees["date"] = pd.to_datetime(
        donnees["date"],
        errors="coerce"
    )

    # 4. Identifier les différentes erreurs
    champs_manquants = donnees[colonnes_texte].isna().any(axis=1)

    dates_invalides = donnees["date"].isna()

    quantites_invalides = (
        donnees["quantite"].isna()
        | (donnees["quantite"] <= 0)
    )

    prix_invalides = (
        donnees["prix_unitaire"].isna()
        | (donnees["prix_unitaire"] <= 0)
    )

    # 5. Éviter le double comptage
    restantes = pd.Series(True, index=donnees.index)

    # Champs manquants
    nombre_champs_manquants = (
        champs_manquants & restantes
    ).sum()
    restantes &= ~champs_manquants

    # Dates invalides
    nombre_dates_invalides = (
        dates_invalides & restantes
    ).sum()
    restantes &= ~dates_invalides

    # Quantités invalides
    nombre_invalides = (
        quantites_invalides & restantes
    ).sum()
    restantes &= ~quantites_invalides

    # Prix invalides
    nombre_prix_invalides = (
        prix_invalides & restantes
    ).sum()
    restantes &= ~prix_invalides

    # 6. Détecter les doublons par référence
    doublons = pd.Series(False, index=donnees.index)

    doublons.loc[restantes] = (
        donnees.loc[restantes, "reference"]
        .duplicated(keep="first")
    )

    nombre_doublons = doublons.sum()
    restantes &= ~doublons

    # 7. Garder uniquement les commandes valides
    donnees_propres = donnees.loc[restantes].copy()

    # 8. Calculer le montant de chaque commande
    donnees_propres["montant"] = (
        donnees_propres["quantite"]
        * donnees_propres["prix_unitaire"]
    )

    # 9. Retourner les résultats
    return (
        donnees_propres,
        nombre_invalides,
        nombre_prix_invalides,
        nombre_champs_manquants,
        nombre_dates_invalides,
        nombre_doublons
    )