"""Textes des sources et des limites, à afficher dans le tableau de bord."""

# À mettre à jour dès que l'équipe a tranché la période (voir PR #38, D2)
PERIODE = "à confirmer par l'équipe"

SOURCES = f"""
**Ventes** : Demandes de valeurs foncières (DVF) géolocalisées, produites par la DGFiP
et retraitées par Etalab (Licence Etalab 2.0).
https://files.data.gouv.fr/geo-dvf/ — téléchargées le 27/12/2026.

**Population** : Insee, populations de référence 2023 (population municipale).
https://www.insee.fr/fr/statistiques/8680726 — téléchargées le 27/12/2026.

**Territoire** : Hauts-de-Seine (92), 36 communes. **Période** : {PERIODE}.
"""

LIMITES = """
- **Prix hors frais de notaire** : le budget de 200 000 € s'entend frais non compris.
- **Logements neufs exclus** (VEFA) : leur prix n'est pas comparable à celui de l'ancien.
- **Une vente = un logement** : les ventes de plusieurs logements ou avec local commercial sont écartées.
- **Prix au m² aberrants retirés** : règle 1,5 × l'écart interquartile, séparément pour les maisons et les appartements. Quelques ventes de luxe réelles peuvent être retirées.
- **Petits effectifs** : aucun indicateur n'est affiché pour une commune de moins de 20 ventes.
- **Ventes pour 1 000 habitants** : cumul sur toute la période, rapporté à une seule population (2023).
- **Analyse descriptive** : un écart entre communes montre une différence, pas sa cause.
"""