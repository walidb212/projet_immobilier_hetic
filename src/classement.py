"""Classe les communes selon ce qu'un budget de 200 000 € permet d'acheter."""

import pandas as pd

BUDGET = 200_000  # décision D3, hors frais de notaire
SEUIL_VENTES = 20  # décision D10


def classer_communes(ventes: pd.DataFrame, budget: int = BUDGET) -> pd.DataFrame:
    """Une ligne par commune, de la plus accessible à la moins accessible.

    Entrée : une ligne par vente, avec les colonnes code_commune, nom_commune,
    valeur_fonciere et prix_m2.
    - part_budget_pct : part des ventes conclues au budget ou moins, en %
    - surface_achetable_m2 : budget divisé par le prix médian au m²
    Une commune est identifiée par son code : son nom peut varier dans DVF
    (ANO-14), on affiche le plus fréquent.
    Sous 20 ventes, la commune reste dans le tableau, sans rang ni indicateur.
    """
    communes = (
        ventes.assign(dans_budget=ventes["valeur_fonciere"] <= budget)
        .groupby("code_commune")
        .agg(
            nom_commune=("nom_commune", lambda noms: noms.mode()[0]),
            nb_ventes=("prix_m2", "size"),
            part_budget_pct=("dans_budget", "mean"),
            prix_median_m2=("prix_m2", "median"),
        )
        .reset_index()
    )
    communes["part_budget_pct"] *= 100
    communes["surface_achetable_m2"] = budget / communes["prix_median_m2"]

    indicateurs = ["part_budget_pct", "prix_median_m2", "surface_achetable_m2"]
    communes.loc[communes["nb_ventes"] < SEUIL_VENTES, indicateurs] = float("nan")

    communes = communes.sort_values(
        ["part_budget_pct", "surface_achetable_m2"], ascending=False
    ).reset_index(drop=True)
    communes.insert(
        0,
        "rang",
        communes["part_budget_pct"].rank(method="min", ascending=False).astype("Int64"),
    )
    return communes
