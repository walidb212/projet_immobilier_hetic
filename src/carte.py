"""Agrège les ventes par commune pour la carte (aucune vente individuelle)."""
import pandas as pd

SEUIL_VENTES = 20  # décision D10


def agreger_par_commune(ventes: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par commune : prix médian au m², nombre de ventes, position.

    Entrée : une ligne par vente, avec les colonnes code_commune, nom_commune,
    latitude, longitude et prix_m2.
    La position d'une commune est la médiane des coordonnées de ses ventes :
    on n'affiche jamais un point de vente.
    Sous 20 ventes, le prix médian est masqué (décision D10).
    """
    communes = (
        ventes.groupby(["code_commune", "nom_commune"])
        .agg(
            nb_ventes=("prix_m2", "size"),
            prix_median_m2=("prix_m2", "median"),
            latitude=("latitude", "median"),
            longitude=("longitude", "median"),
        )
        .reset_index()
    )
    communes.loc[communes["nb_ventes"] < SEUIL_VENTES, "prix_median_m2"] = pd.NA
    return communes