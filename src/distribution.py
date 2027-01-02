"""Décrit la distribution du prix au m² (EF-03)."""

import pandas as pd


def resumer(prix: pd.Series) -> dict[str, float]:
    """Moyenne, médiane, écart-type et quartiles d'une série de prix."""
    return {
        "ventes": len(prix),
        "moyenne": prix.mean(),
        "médiane": prix.median(),
        "écart-type": prix.std(),
        "1er quartile": prix.quantile(0.25),
        "3e quartile": prix.quantile(0.75),
    }


def histogramme(prix: pd.Series, largeur: int = 500) -> pd.DataFrame:
    """Nombre de ventes par tranche de prix au m²."""
    debut = (prix // largeur * largeur).astype(int)
    ventes = debut.value_counts().sort_index()
    return pd.DataFrame(
        {"debut": ventes.index, "fin": ventes.index + largeur, "ventes": ventes.values}
    )
