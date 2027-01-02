"""Textes des sources et des limites, affichés dans le tableau de bord."""

PERIODE = "juillet 2021 à juin 2026"

SOURCES = f"""
**Ventes** : Demandes de valeurs foncières (DVF) géolocalisées, produites par la DGFiP
et retraitées par Etalab (Licence Etalab 2.0).
https://www.data.gouv.fr/fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/
Téléchargées le 30/12/2026.

**Population** : Insee, populations de référence 2023 (population municipale).
https://www.insee.fr/fr/statistiques/8680726 — téléchargées le 27/12/2026.

**Territoire** : Hauts-de-Seine (92), 36 communes. **Période** : {PERIODE}.
"""

LIMITES = """
- **Prix hors frais de notaire** : le budget de 200 000 € s'entend frais non compris.
- **Logements neufs exclus** (VEFA) : leur prix n'est pas comparable à celui de l'ancien.
- **Une vente = un logement** : les ventes de plusieurs logements ou avec local commercial sont écartées.
- **Prix au m² aberrants retirés** (règle 1,5 × l'écart interquartile, par type de bien). Ce retrait touche surtout Neuilly-sur-Seine, qui perd 26 % de ses ventes : son prix médian y est probablement sous-estimé.
- **Petits effectifs** : aucun indicateur n'est affiché pour une commune de moins de 20 ventes.
- **Noms de commune** : le fichier source écrit certaines communes de plusieurs façons. Les communes sont regroupées par code.
- **Population** : une seule population (2023) pour toute la période, et les ventes pour 1 000 habitants sont cumulées sur 5 ans. Elles comptent toutes les ventes nettoyées, alors que le tableau de bord retire les prix au m² aberrants pour calculer les prix : ses nombres de ventes par commune sont donc plus bas.
- **Analyse descriptive** : un écart entre communes montre une différence, pas sa cause.
"""