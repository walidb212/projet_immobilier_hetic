"""Vue limites et sources (issue #30)."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parent.parent
sys.path.append(str(RACINE / "src"))

from limites import LIMITES, SOURCES


def vue_limites(ventes: pd.DataFrame) -> None:
    """Affiche les limites des données et les sources."""
    st.subheader("Ce que ces chiffres ne disent pas")
    st.markdown(LIMITES)
    st.subheader("Sources")
    st.markdown(SOURCES)