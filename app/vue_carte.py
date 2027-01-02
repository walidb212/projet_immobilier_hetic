"""Vue carte : prix médian au m² par commune, sans vente individuelle."""
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parent.parent
sys.path.append(str(RACINE / "src"))

from carte import SEUIL_VENTES, agreger_par_commune


def euros(valeur: float) -> str:
    """Formate un prix au m² avec un espace comme séparateur de milliers."""
    return f"{valeur:,.0f} €/m²".replace(",", " ")

def vue_carte(ventes: pd.DataFrame) -> None:
    """Une bulle par commune : couleur = prix médian, taille = nombre de ventes."""
    communes = agreger_par_commune(ventes)
    avec_prix = communes.dropna(subset=["prix_median_m2"])
    sans_prix = communes[communes["prix_median_m2"].isna()]

    if avec_prix.empty:
        st.info(f"Moins de {SEUIL_VENTES} ventes par commune pour cette sélection")
        return

    plus_chere = avec_prix.loc[avec_prix["prix_median_m2"].idxmax()]
    moins_chere = avec_prix.loc[avec_prix["prix_median_m2"].idxmin()]
    if len(avec_prix) > 1:
        st.subheader(
            f"{plus_chere['nom_commune']} est la commune la plus chère "
            f"({euros(plus_chere['prix_median_m2'])}), "
            f"{moins_chere['nom_commune']} la moins chère "
            f"({euros(moins_chere['prix_median_m2'])})"
        )
    st.caption(
        "Une bulle par commune, jamais une vente. Couleur : prix médian au m². "
        f"Taille : nombre de ventes. Gris : moins de {SEUIL_VENTES} ventes, "
        "pas d'indicateur. Pas de fond de carte : les positions sont les "
        "coordonnées médianes des ventes de chaque commune."
    )

    axes = {
        "x": alt.X("longitude:Q", title="Longitude", scale=alt.Scale(zero=False)),
        "y": alt.Y("latitude:Q", title="Latitude", scale=alt.Scale(zero=False)),
    }
    grises = (
        alt.Chart(sans_prix)
        .mark_circle(color="lightgray", size=150)
        .encode(
            **axes,
            tooltip=[
                alt.Tooltip("nom_commune", title="Commune"),
                alt.Tooltip("nb_ventes", title="Ventes"),
            ],
        )
    )
    bulles = (
        alt.Chart(avec_prix)
        .mark_circle(opacity=0.9)
        .encode(
            **axes,
            size=alt.Size(
                "nb_ventes:Q", title="Ventes", scale=alt.Scale(range=[100, 1500])
            ),
            color=alt.Color(
                "prix_median_m2:Q",
                title="Prix médian (€/m²)",
                scale=alt.Scale(scheme="viridis"),
            ),
            tooltip=[
                alt.Tooltip("nom_commune", title="Commune"),
                alt.Tooltip("prix_median_m2", title="Prix médian (€/m²)", format=",.0f"),
                alt.Tooltip("nb_ventes", title="Ventes"),
            ],
        )
    )
    st.altair_chart(alt.layer(grises, bulles).properties(height=520))

    tableau = communes.sort_values("prix_median_m2", ascending=False)
    st.dataframe(
        tableau,
        hide_index=True,
        column_order=["nom_commune", "prix_median_m2", "nb_ventes"],
        column_config={
            "nom_commune": "Commune",
            "prix_median_m2": st.column_config.NumberColumn(
                "Prix médian au m²", format="%.0f €"
            ),
            "nb_ventes": "Ventes",
        },
    )