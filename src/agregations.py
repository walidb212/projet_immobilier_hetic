"""Agrège le prix au m² par période, par type de bien et en croisant les deux.

Entrée : data/processed/ventes_92.parquet (produit par src/clean.py)
Affichage des trois tableaux : python src/agregations.py
"""

from pathlib import Path

import pandas as pd

from classement import SEUIL_VENTES
from outliers import retirer_aberrants

RACINE = Path(__file__).resolve().parent.parent
ENTREE = RACINE / "data" / "processed" / "ventes_92.parquet"


def ajouter_periodes(ventes: pd.DataFrame) -> pd.DataFrame:
    """Ajoute la période de juillet à juin (décision D2) et le semestre civil."""
    dates = ventes["date_mutation"]
    debut = dates.dt.year - (dates.dt.month < 7)
    numero = 1 + (dates.dt.month >= 7)
    return ventes.assign(
        periode=debut.astype(str) + "-" + (debut + 1).astype(str),
        semestre=dates.dt.year.astype(str) + "-S" + numero.astype(str),
    )


def prix_median(ventes: pd.DataFrame, par: str | list[str]) -> pd.DataFrame:
    """Prix médian au m² et nombre de ventes pour chaque groupe.

    Sous 20 ventes, le groupe reste dans le tableau sans prix (décision D10).
    """
    groupes = (
        ventes.groupby(par)["prix_m2"]
        .agg(prix_median_m2="median", nb_ventes="size")
        .reset_index()
    )
    groupes.loc[groupes["nb_ventes"] < SEUIL_VENTES, "prix_median_m2"] = float("nan")
    return groupes


def croiser_periode_type(ventes: pd.DataFrame) -> pd.DataFrame:
    """Prix médian au m² : une ligne par période, une colonne par type de bien."""
    croisement = prix_median(ventes, ["periode", "type_local"])
    return croisement.pivot(
        index="periode", columns="type_local", values="prix_median_m2"
    )


def main() -> None:
    """Affiche les trois agrégations demandées par EF-04."""
    ventes, _ = retirer_aberrants(pd.read_parquet(ENTREE))
    ventes = ajouter_periodes(ventes)

    print("Par période (juillet à juin)")
    print(prix_median(ventes, "periode").round(0).to_string(index=False))
    print("\nPar type de bien")
    print(prix_median(ventes, "type_local").round(0).to_string(index=False))
    print("\nPériode × type de bien (prix médian au m²)")
    print(croiser_periode_type(ventes).round(0).to_string())


if __name__ == "__main__":
    main()
