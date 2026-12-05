import pandas as pd

def lire_commandes():
    donnees = pd.read_csv("commandes.csv")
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

    # Nettoyer les espaces
    for colonne in colonnes_texte:
        donnees[colonne] = donnees[colonne].str.strip()

    # Convertir les nombres
    donnees["quantite"] = pd.to_numeric(
        donnees["quantite"], errors="coerce"
    )
    donnees["prix_unitaire"] = pd.to_numeric(
        donnees["prix_unitaire"], errors="coerce"
    )

    # Compter les quantités et prix invalides
    quantites_invalides = (
        donnees["quantite"].isna() | (donnees["quantite"] <= 0)
    )
    prix_invalides = (
        donnees["prix_unitaire"].isna() | (donnees["prix_unitaire"] <= 0)
    )

    nombre_invalides = quantites_invalides.sum()
    nombre_prix_invalides = prix_invalides.sum()

    # Compter les autres champs manquants
    champs_manquants = donnees[colonnes_texte].isna().any(axis=1)
    nombre_champs_manquants = champs_manquants.sum()

    # Convertir les dates et compter les dates invalides
    donnees["date"] = pd.to_datetime(
        donnees["date"], errors="coerce"
    )
    dates_invalides = donnees["date"].isna()
    nombre_dates_invalides = dates_invalides.sum()

    # Supprimer les lignes invalides
    donnees = donnees[
        ~(quantites_invalides | prix_invalides |
          champs_manquants | dates_invalides)
    ].copy()

    # Compter et supprimer les doublons
    nombre_doublons = donnees.duplicated().sum()
    donnees = donnees.drop_duplicates()

    # Calculer le montant
    donnees["montant"] = (
        donnees["quantite"] * donnees["prix_unitaire"]
    )

    return (
        donnees,
        nombre_invalides,
        nombre_prix_invalides,
        nombre_champs_manquants,
        nombre_dates_invalides,
        nombre_doublons
    )