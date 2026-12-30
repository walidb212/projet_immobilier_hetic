"""Retire les prix au m² aberrants : règle 1,5 × écart interquartile, par type de bien."""
import pandas as pd

COEF_IQR = 1.5


def bornes_iqr(prix: pd.Series, coef: float = COEF_IQR) -> tuple[float, float]:
    """Calcule les bornes basse et haute : Q1 - 1,5 × IQR et Q3 + 1,5 × IQR."""
    q1, q3 = prix.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1 - coef * iqr, q3 + coef * iqr


def retirer_aberrants(
    ventes: pd.DataFrame,
    colonne_prix: str = "prix_m2",
    colonne_type: str = "type_local",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retire les ventes dont le prix au m² sort des bornes de leur type de bien.

    Une ligne = une vente. Les bornes sont calculées séparément pour chaque
    type de bien (maison, appartement), pour ne pas juger une maison sur les
    prix des appartements.

    Renvoie les ventes gardées et un tableau récapitulatif par type de bien.
    """
    gardees = pd.Series(False, index=ventes.index)
    lignes = []

    for type_bien, groupe in ventes.groupby(colonne_type):
        bas, haut = bornes_iqr(groupe[colonne_prix])
        dans_les_bornes = groupe[colonne_prix].between(bas, haut)
        gardees.loc[groupe.index] = dans_les_bornes
        lignes.append(
            {
                "type_local": type_bien,
                "ventes_avant": len(groupe),
                "ventes_retirees": int((~dans_les_bornes).sum()),
                "borne_basse": round(bas),
                "borne_haute": round(haut),
            }
        )

    return ventes[gardees], pd.DataFrame(lignes)