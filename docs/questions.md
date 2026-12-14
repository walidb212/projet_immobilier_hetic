# Questions analytiques

Reformulation du besoin du commanditaire (EF-01) : « Nos élus veulent savoir si le territoire reste abordable pour les jeunes actifs. »

Toutes les questions portent sur les ventes de logements anciens des Hauts-de-Seine (92), du 1er juillet 2021 au 30 juin 2026. Le budget de référence d'un jeune actif est fixé à **200 000 €, hors frais de notaire**.

Colonnes DVF communes à toutes les questions : `id_mutation` (regrouper les lignes d'une même vente), `nature_mutation` (garder les ventes), `type_local` (maisons et appartements).

## Q1. Où un jeune actif peut-il encore acheter avec 200 000 € dans les Hauts-de-Seine ?

| Indicateur | Colonnes DVF |
| --- | --- |
| Part des ventes à 200 000 € ou moins, par commune | `valeur_fonciere`, `code_commune`, `nom_commune` |
| Surface achetable avec 200 000 € au prix médian du m² | `valeur_fonciere`, `surface_reelle_bati`, `code_commune` |
| Carte des communes | `code_commune`, `longitude`, `latitude` |

Jointure : populations légales INSEE par code commune, pour rapporter les volumes de ventes à la population (EF-06, EF-07).

## Q2. Qu'est-ce qu'un jeune actif peut acheter : quel est le prix d'un T1–T2, et quelle est la part des petites surfaces ?

| Indicateur | Colonnes DVF |
| --- | --- |
| Prix médian et quartiles par nombre de pièces (T1 à T5 et plus) | `valeur_fonciere`, `nombre_pieces_principales` |
| Part des ventes de moins de 40 m² | `surface_reelle_bati` |
| Prix médian au m² par classe de surface | `valeur_fonciere`, `surface_reelle_bati` |

Définitions : T1 = 0 ou 1 pièce principale ; petite surface = moins de 40 m².

## Q3. Les prix au m² ont-ils vraiment flambé en 5 ans dans les Hauts-de-Seine ?

| Indicateur | Colonnes DVF |
| --- | --- |
| Prix médian au m² par année (de juillet à juin) et par semestre | `valeur_fonciere`, `surface_reelle_bati`, `date_mutation` |
| Comparaison appartements et maisons | `type_local` |
| Évolution entre la première et la dernière année | `date_mutation` |

Hypothèse liée : H1, le prix médian au m² a baissé entre 2022 et 2024 (issue #18).

## Q4. Combien coûte-t-il de plus d'acheter à Paris plutôt que dans les Hauts-de-Seine, et cet écart évolue-t-il ?

> Extension de périmètre : ajout des ventes de Paris (75). En attente de validation écrite par le commanditaire (issue #4) avant mise en œuvre (issue #36).

| Indicateur | Colonnes DVF |
| --- | --- |
| Prix médian au m² de Paris et du 92 par année, écart en euros et en pourcentage | `valeur_fonciere`, `surface_reelle_bati`, `date_mutation`, `code_departement` |
| Prix médian au m² de chaque commune du 92 rapporté au prix parisien | `code_commune`, `valeur_fonciere`, `surface_reelle_bati` |

Paris est traité comme une seule ville (20 arrondissements regroupés) et passe par le même nettoyage que le 92.
