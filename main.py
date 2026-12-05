from traitement.lecture import lire_commandes, nettoyer_donnees

# 1. Lire le fichier CSV
donnees = lire_commandes()

# 2. Nettoyer les données
(
    donnees_propres,
    nombre_invalides,
    nombre_prix_invalides,
    nombre_champs_manquants,
    nombre_dates_invalides,
    nombre_doublons
) = nettoyer_donnees(donnees)

# 3. Afficher les résultats du nettoyage
print("========== BILAN DU NETTOYAGE ==========")

print("Quantités invalides :", nombre_invalides)
print("Prix invalides :", nombre_prix_invalides)
print("Champs manquants :", nombre_champs_manquants)
print("Dates invalides :", nombre_dates_invalides)
print("Doublons supprimés :", nombre_doublons)

print("Commandes restantes :", len(donnees_propres))

# 4. Vérifier les types des colonnes
print("\n========== TYPES DES COLONNES ==========")
print(donnees_propres.dtypes)

# 5. Afficher les 5 premières commandes
print("\n========== APERÇU DES COMMANDES ==========")
print(donnees_propres.head())

# 6. Vérifier les quantités après conversion
print("\n========== QUANTITÉS ==========")
print(donnees_propres["quantite"].unique())

# 7. Vérifier les dates
print("\n========== DATES ==========")
print("Type de la colonne date :", donnees_propres["date"].dtype)
print(donnees_propres["date"].head())

# 8. Vérifier les valeurs manquantes restantes
print("\n========== VALEURS MANQUANTES ==========")
print(donnees_propres.isnull().sum())

# 9. Vérifier les montants calculés
print("\n========== MONTANTS DES COMMANDES ==========")
print(donnees_propres[["reference", "quantite", "prix_unitaire", "montant"]].head())