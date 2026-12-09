"""Point d'entrée Partie 3 — autonome."""
from mock_data import (
    charger_et_nettoyer,
    enrichir,
    REJETS,
    get_nb_lignes_brutes,
)
from analyse import (
    chiffre_affaires_par_departement,
    statistiques_panier,
    top5_villes_ca,
    correlation_ca_population,
    synthese_rejets,
    alerte_qualite,
)
from export import (
    exporter_rapport_csv,
    exporter_rapport_json,
    construire_rapport,
)


def main():
    print("Chargement + nettoyage...")
    df = charger_et_nettoyer("1_commandes.csv")
    nb_brutes = get_nb_lignes_brutes()
    print(f"Commandes valides : {len(df)} / {nb_brutes} lignes brutes")
    print(f"Rejets par motif  : {REJETS}")

    print("Enrichissement API...")
    df = enrichir(df)

    ca_dept = chiffre_affaires_par_departement(df)
    stats = statistiques_panier(df)
    top5 = top5_villes_ca(df)
    corr = correlation_ca_population(top5)
    synthese = synthese_rejets(REJETS, nb_brutes)
    alerte = alerte_qualite(synthese)

    rapport = construire_rapport(df, ca_dept, stats, top5, corr, synthese, alerte)
    exporter_rapport_csv(ca_dept, "rapport.csv")
    exporter_rapport_json(rapport, "rapport.json")

    print("\n=== CA par département ===")
    print(ca_dept.to_string(index=False))
    print("\n=== Statistiques panier ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print("\n=== Top 5 villes ===")
    print(top5.to_string(index=False))
    print("\n=== CA vs population ===")
    print(f"  corrélation = {corr['correlation_pearson']}")
    print(f"  → {corr['interpretation']}")
    print("\n=== Qualité données ===")
    print(f"  Taux de rejet global : {synthese['taux_rejet_global_pct']} %")
    for motif, d in synthese["detail_par_motif"].items():
        print(f"    {motif}: {d['nb']} ({d['pct_du_fichier']} %)")
    print(f"  {alerte}")


if __name__ == "__main__":
    main()