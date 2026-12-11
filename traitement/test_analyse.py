import pandas as pd
import pytest
from traitement.analyse import (
    statistiques_panier,
    top5_villes_ca,
    synthese_rejets,
    correlation_ca_population,
    chiffre_affaires_par_departement,
)


@pytest.fixture
def df_fixture():
    return pd.DataFrame({
        "reference": ["CMD-1", "CMD-2", "CMD-3", "CMD-4"],
        "ville": ["Paris", "Paris", "Lyon", "Nice"],
        "codeDepartement": ["75", "75", "69", "06"],
        "montant": [100.0, 200.0, 50.0, 150.0],
        "population": [2_100_000, 2_100_000, 500_000, 350_000],
    })


def test_ca_par_departement(df_fixture):
    r = chiffre_affaires_par_departement(df_fixture)
    assert r.iloc[0]["codeDepartement"] == "75"
    assert r.iloc[0]["chiffre_affaires"] == 300.0
    assert r.iloc[0]["nb_commandes"] == 2


def test_statistiques_panier(df_fixture):
    s = statistiques_panier(df_fixture)
    assert s["panier_moyen"] == 125.0
    assert s["nb_commandes_total"] == 4
    assert s["nb_commandes_au_dessus_moyenne"] == 2


def test_top5_villes(df_fixture):
    t = top5_villes_ca(df_fixture)
    assert list(t["ville"]) == ["Paris", "Nice", "Lyon"]
    assert t.loc[0, "chiffre_affaires"] == 300.0


def test_taux_rejet_43_pct():
    rejets = {"ligne_vide": 78, "quantite_invalide": 18,
              "prix_invalide": 12, "doublon_reference": 22}
    s = synthese_rejets(rejets, nb_lignes_brutes=302)
    assert s["nb_rejets_total"] == 130
    assert s["taux_rejet_global_pct"] == 43.05


def test_correlation(df_fixture):
    t = top5_villes_ca(df_fixture)
    c = correlation_ca_population(t)
    assert c["correlation_pearson"] is not None