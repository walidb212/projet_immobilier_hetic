"""Test de l'hypothèse H3 : les communes les plus peuplées sont les plus chères.

Corrélation de rang (Spearman) entre population et prix médian au m²,
communes d'au moins 20 ventes (décision D10). Affiche aussi le nombre de
ventes retirées comme aberrantes (issue #11).
"""
from pathlib import Path

import pandas as pd

from outliers import retirer_aberrants

DEPARTEMENT = "92"
SEUIL_VENTES = 20  # décision D10

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "data" / "processed"
FICHIER_VENTES = DOSSIER / f"ventes_{DEPARTEMENT}.parquet"
FICHIER_POPULATION = DOSSIER / f"ventes_pour_1000_hab_{DEPARTEMENT}.parquet"


def prix_par_commune(ventes: pd.DataFrame) -> pd.DataFrame:
    """Prix médian, nombre de ventes et part d'appartements, par code commune.

    Les communes sous le seuil de ventes sont écartées.
    """
    communes = ventes.groupby("code_commune").agg(
        nb_ventes=("prix_m2", "count"),
        prix_median_m2=("prix_m2", "median"),
        part_appartements=("type_local", lambda t: (t == "Appartement").mean()),
    )
    return communes[communes["nb_ventes"] >= SEUIL_VENTES].reset_index()


def spearman(x: pd.Series, y: pd.Series) -> float:
    """Corrélation de rang : corrélation de Pearson entre les rangs."""
    return x.rank().corr(y.rank())


def main() -> None:
    """Retire les aberrants, puis teste H3 en tout et par type de bien."""
    ventes = pd.read_parquet(FICHIER_VENTES)
    gardees, bilan = retirer_aberrants(ventes)
    population = pd.read_parquet(
        FICHIER_POPULATION, columns=["code_commune", "population_municipale"]
    )

    print("Prix au m² aberrants (1,5 × IQR, par type de bien)")
    print(bilan.to_string(index=False))
    print(f"Retirées : {len(ventes) - len(gardees)} ventes sur {len(ventes)}\n")

    communes = prix_par_commune(gardees).merge(population, on="code_commune")
    print(f"Communes retenues (>= {SEUIL_VENTES} ventes) : {len(communes)}")
    rho = spearman(communes["population_municipale"], communes["prix_median_m2"])
    print(f"H3, tous biens : rho de Spearman = {rho:.2f}")

    for type_bien in ["Appartement", "Maison"]:
        sous = prix_par_commune(gardees[gardees["type_local"] == type_bien])
        sous = sous.merge(population, on="code_commune")
        rho_type = spearman(sous["population_municipale"], sous["prix_median_m2"])
        print(f"H3, {type_bien} seuls : rho = {rho_type:.2f} ({len(sous)} communes)")

    rho_pop = spearman(communes["population_municipale"], communes["part_appartements"])
    rho_prix = spearman(communes["part_appartements"], communes["prix_median_m2"])
    print(f"Population et part d'appartements : rho = {rho_pop:.2f}")
    print(f"Part d'appartements et prix : rho = {rho_prix:.2f}")


if __name__ == "__main__":
    main()