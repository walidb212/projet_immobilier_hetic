"""Calcule les indicateurs clés affichés en tête du tableau de bord."""

import pandas as pd

from classement import BUDGET, SEUIL_VENTES

PETITE_SURFACE = 40  # m², décision D11


def mediane(valeurs: pd.Series) -> float | None:
    """Médiane, ou None sous 20 valeurs (décision D10)."""
    return valeurs.median() if len(valeurs) >= SEUIL_VENTES else None


def calculer_indicateurs(
    ventes: pd.DataFrame, budget: int = BUDGET
) -> dict[str, float | None]:
    """Quatre indicateurs, et l'évolution du prix au m² sur la sélection.

    Entrée : une ligne par vente, avec la colonne periode.
    - part_budget_pct : part des ventes conclues au budget ou moins, en %
    - prix_t1_t2 : prix médian des logements de 2 pièces au plus
    - part_petites_pct : part des ventes de moins de 40 m², en %
    - prix_m2 : prix médian au m²
    - evolution_pct : écart de prix_m2 entre la première et la dernière période
    Un indicateur vaut None s'il repose sur moins de 20 ventes, ou s'il n'y a
    qu'une période pour l'évolution.
    """
    assez = len(ventes) >= SEUIL_VENTES
    petites = ventes["surface_reelle_bati"] < PETITE_SURFACE
    t1_t2 = ventes["nombre_pieces_principales"] <= 2

    premiere, derniere = ventes["periode"].min(), ventes["periode"].max()
    debut = mediane(ventes.loc[ventes["periode"] == premiere, "prix_m2"])
    fin = mediane(ventes.loc[ventes["periode"] == derniere, "prix_m2"])
    comparable = premiere != derniere and debut is not None and fin is not None

    return {
        "part_budget_pct": (ventes["valeur_fonciere"] <= budget).mean() * 100
        if assez
        else None,
        "prix_t1_t2": mediane(ventes.loc[t1_t2, "valeur_fonciere"]),
        "part_petites_pct": petites.mean() * 100 if assez else None,
        "prix_m2": mediane(ventes["prix_m2"]),
        "evolution_pct": (fin / debut - 1) * 100 if comparable else None,
    }
