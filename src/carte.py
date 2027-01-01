"""Agrège les ventes par commune pour la carte (aucune vente individuelle)."""
import pandas as pd

SEUIL_VENTES = 20  # décision D10


def agreger_par_commune(ventes: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par commune : prix médian au m², nombre de ventes, position.

    Entrée : une ligne par vente, avec les colonnes code_commune, nom_commune,
    latitude, longitude et prix_m2.
    On regroupe par code commune seul : le code est fiable, alors qu'une vente
    peut porter le nom d'une autre commune (anomalie ANO-14). Le nom retenu est
    le plus fréquent.
    La position d'une commune est la médiane des coordonnées de ses ventes :
    on n'affiche jamais un point de vente.
    Seuls les prix valides sont comptés. Sous 20 ventes, le prix médian est
    masqué (décision D10).
    """
    communes = (
        ventes.groupby("code_commune")
        .agg(
            nom_commune=("nom_commune", lambda noms: noms.mode()[0]),
            nb_ventes=("prix_m2", "count"),
            prix_median_m2=("prix_m2", "median"),
            latitude=("latitude", "median"),
            longitude=("longitude", "median"),
        )
        .reset_index()
    )
    communes.loc[communes["nb_ventes"] < SEUIL_VENTES, "prix_median_m2"] = pd.NA
    return communes