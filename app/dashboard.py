"""Tableau de bord des ventes de logements dans les Hauts-de-Seine.

Lancement, depuis la racine du projet : streamlit run app/dashboard.py
Entrée : data/processed/ventes_92.parquet (produit par src/clean.py)

Pour ajouter une vue : écrire une fonction qui reçoit les ventes filtrées,
puis l'ajouter au dictionnaire VUES.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parent.parent
sys.path.append(str(RACINE / "src"))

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


def vue_ventes(ventes: pd.DataFrame) -> None:
    """Nombre de ventes de la sélection, au total et par période."""
    st.metric("Ventes", f"{len(ventes):,}".replace(",", " "))
    par_periode = ventes.groupby("periode").size().rename("Ventes")
    st.bar_chart(par_periode, x_label="Période", y_label="Ventes")


VUES = {
    "Ventes": vue_ventes,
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

    for onglet, vue in zip(st.tabs(list(VUES)), VUES.values(), strict=True):
        with onglet:
            vue(ventes)


if __name__ == "__main__":
    main()
