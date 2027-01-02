"""Tableau de bord des ventes de logements dans les Hauts-de-Seine.

Lancement, depuis la racine du projet : streamlit run app/dashboard.py
Entrée : data/processed/ventes_92.parquet (produit par src/clean.py)

Pour ajouter une vue : écrire une fonction qui reçoit les ventes filtrées,
puis l'ajouter au dictionnaire VUES.
"""

import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parent.parent
sys.path.append(str(RACINE / "src"))

from classement import BUDGET, SEUIL_VENTES, classer_communes
from indicateurs import PETITE_SURFACE, calculer_indicateurs
from outliers import retirer_aberrants

VENTES = RACINE / "data" / "processed" / "ventes_92.parquet"


@st.cache_data
def charger_ventes() -> pd.DataFrame:
    """Charge les ventes nettoyées, sans les prix au m² aberrants.

    Les aberrants sont retirés avant les filtres : les bornes ne changent
    donc pas selon la sélection.
    """
    ventes, _ = retirer_aberrants(pd.read_parquet(VENTES))
    dates = ventes["date_mutation"]
    debut = dates.dt.year - (dates.dt.month < 7)  # de juillet à juin, décision D2
    return ventes.assign(periode=debut.astype(str) + "-" + (debut + 1).astype(str))


def filtrer(ventes: pd.DataFrame) -> pd.DataFrame:
    """Affiche les filtres et renvoie les ventes de la sélection.

    Un filtre laissé vide garde toutes les valeurs.
    """
    periodes = sorted(ventes["periode"].unique())
    with st.sidebar:
        st.header("Filtres")
        debut, fin = st.select_slider(
            "Période (juillet à juin)",
            options=periodes,
            value=(periodes[0], periodes[-1]),
        )
        types = st.multiselect(
            "Type de bien",
            sorted(ventes["type_local"].unique()),
            placeholder="Tous",
        )
        villes = st.multiselect(
            "Ville", sorted(ventes["nom_commune"].unique()), placeholder="Toutes"
        )

    garder = ventes["periode"].between(debut, fin)
    if types:
        garder &= ventes["type_local"].isin(types)
    if villes:
        garder &= ventes["nom_commune"].isin(villes)
    return ventes[garder]


def formater(valeur: float | None, unite: str) -> str:
    """Nombre arrondi avec son unité, ou un tiret s'il n'est pas publié."""
    if valeur is None:
        return "–"
    return f"{valeur:,.0f} {unite}".replace(",", " ")


def afficher_indicateurs(ventes: pd.DataFrame) -> None:
    """Indicateurs clés de la sélection, en tête de page."""
    valeurs = calculer_indicateurs(ventes)
    premiere, derniere = ventes["periode"].min(), ventes["periode"].max()
    evolution = valeurs["evolution_pct"]

    colonnes = st.columns(4)
    colonnes[0].metric(
        f"Ventes à {formater(BUDGET, '€')} ou moins",
        formater(valeurs["part_budget_pct"], "%"),
    )
    colonnes[1].metric("Prix médian d'un T1–T2", formater(valeurs["prix_t1_t2"], "€"))
    colonnes[2].metric(
        f"Logements de moins de {PETITE_SURFACE} m²",
        formater(valeurs["part_petites_pct"], "%"),
    )
    colonnes[3].metric(
        "Prix médian au m²",
        formater(valeurs["prix_m2"], "€"),
        delta=None
        if evolution is None
        else f"{evolution:+.0f} % de {premiere} à {derniere}",
        delta_color="off",
    )
    st.caption(
        "Prix hors frais de notaire. Un tiret remplace tout indicateur calculé "
        f"sur moins de {SEUIL_VENTES} ventes."
    )


def vue_ventes(ventes: pd.DataFrame) -> None:
    """Nombre de ventes de la sélection, au total et par période."""
    st.metric("Ventes", f"{len(ventes):,}".replace(",", " "))
    par_periode = ventes.groupby("periode").size().rename("Ventes")
    st.bar_chart(par_periode, x_label="Période", y_label="Ventes")


def vue_classement(ventes: pd.DataFrame) -> None:
    """Communes classées selon ce que le budget permet d'acheter."""
    budget = f"{BUDGET:,} €".replace(",", " ")
    classement = classer_communes(ventes)
    classees = classement.dropna(subset=["rang"])

    st.subheader(f"Où acheter avec {budget} ?")
    st.caption(
        "Budget hors frais de notaire. Surface achetable : budget divisé par le "
        f"prix médian au m². Pas d'indicateur sous {SEUIL_VENTES} ventes."
    )
    if classees.empty:
        st.info("Trop peu de ventes pour classer les communes de cette sélection")
    else:
        barres = (
            alt.Chart(classees)
            .mark_bar()
            .encode(
                x=alt.X("part_budget_pct", title=f"Ventes à {budget} ou moins (%)"),
                y=alt.Y("nom_commune", title=None, sort=None),
                tooltip=[
                    alt.Tooltip("nom_commune", title="Commune"),
                    alt.Tooltip("part_budget_pct", title="Part (%)", format=".0f"),
                    alt.Tooltip("nb_ventes", title="Ventes"),
                ],
            )
            .properties(height=60 + 22 * len(classees))
            .configure_axis(labelLimit=200)
        )
        st.altair_chart(barres)

    st.dataframe(
        classement,
        hide_index=True,
        column_order=[
            "rang",
            "nom_commune",
            "part_budget_pct",
            "surface_achetable_m2",
            "prix_median_m2",
            "nb_ventes",
        ],
        column_config={
            "rang": "Rang",
            "nom_commune": "Commune",
            "part_budget_pct": st.column_config.NumberColumn(
                f"Ventes à {budget} ou moins", format="%.0f %%"
            ),
            "surface_achetable_m2": st.column_config.NumberColumn(
                "Surface achetable", format="%.0f m²"
            ),
            "prix_median_m2": st.column_config.NumberColumn(
                "Prix médian au m²", format="%.0f €"
            ),
            "nb_ventes": "Ventes",
        },
    )


VUES = {
    "Ventes": vue_ventes,
    "Classement des communes": vue_classement,
}


def main() -> None:
    """Affiche les filtres puis une vue par onglet."""
    st.set_page_config(page_title="Immobilier 92", layout="wide")
    st.title("Acheter dans les Hauts-de-Seine")

    if not VENTES.exists():
        st.error("Données absentes : lancer src/download.py puis src/clean.py")
        st.stop()

    ventes = filtrer(charger_ventes())
    if ventes.empty:
        st.warning("Aucune vente pour cette sélection")
        st.stop()

    afficher_indicateurs(ventes)
    for onglet, vue in zip(st.tabs(list(VUES)), VUES.values(), strict=True):
        with onglet:
            vue(ventes)


if __name__ == "__main__":
    main()
