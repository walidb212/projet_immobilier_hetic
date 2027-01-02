# Marché immobilier local : un jeune actif peut-il encore acheter dans les Hauts-de-Seine ?

## Contexte

**Commanditaire** : agence d'attractivité d'une agglomération (commanditaire fictif, rôle tenu par l'équipe pédagogique).

**Question posée** : « Nos élus veulent savoir si le territoire reste abordable pour les jeunes actifs. Nous avons besoin de voir comment les prix ont évolué depuis cinq ans, par commune et par type de bien, et où le marché est le plus actif. »

**Sujet retenu** : annexe A, n° 1 — Marché immobilier local.

**Territoire étudié** : département des Hauts-de-Seine (92), 36 communes.

## Questions analytiques

Le détail des questions et des colonnes utilisées est dans [`docs/questions.md`](docs/questions.md).

1. Où un jeune actif peut-il encore acheter avec 200 000 € dans les Hauts-de-Seine ?
2. Qu'est-ce qu'un jeune actif peut acheter : quel est le prix d'un T1–T2, et quelle est la part des petites surfaces ?
3. Les prix au m² ont-ils vraiment flambé en 5 ans dans les Hauts-de-Seine ?
4. Combien coûte-t-il de plus d'acheter à Paris plutôt que dans les Hauts-de-Seine, et cet écart évolue-t-il ? *(extension de périmètre en attente de validation par le commanditaire, voir l'issue #4)*

## Données

| Élément | Valeur |
| --- | --- |
| Jeu de données | Demandes de valeurs foncières (DVF) géolocalisées |
| Producteur | DGFiP, retraité par Etalab |
| Licence | Licence Ouverte Etalab 2.0 |
| URL | https://www.data.gouv.fr/fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/ |
| Date de téléchargement | 7 décembre 2026 |
| Périmètre retenu | Hauts-de-Seine (92), ventes du 1er juillet 2021 au 30 juin 2026 (5 années complètes, de juillet à juin) |
| Extension (question 4) | Paris (75), mêmes dates, arrondissements regroupés — sous réserve de validation |

Les données brutes ne sont pas versionnées (voir `.gitignore`). Le script `src/download.py` permet de les récupérer.

## Installation

Python 3.11 ou supérieur.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Reproduire l'analyse

1. Télécharger les données : `python src/download.py`
2. Nettoyer les ventes : `python src/clean.py`
3. Calculer les ventes pour 1 000 habitants : `python src/join.py`
4. Exécuter `notebooks/01_exploration.ipynb`
5. Lancer le tableau de bord : `streamlit run app/dashboard.py`

## Résultats principaux

- Seules 15 % des ventes de logements du 92 se concluent à 200 000 € ou moins ; Villeneuve-la-Garenne est la seule commune où c'est la majorité (64 %).
- Avec 200 000 €, un jeune actif achète un T1 (prix médian 176 000 € pour 25 m²) ; le T2 médian (282 500 €) reste hors budget.
- Les logements de moins de 40 m² représentent 24 % des ventes et sont les plus chers au m².
- Les prix n'ont pas flambé : le prix médian au m² a baissé de 10 % en 5 ans (de 7 197 € à 6 494 €).
- Le m² coûte environ 50 % plus cher à Paris que dans le 92, un écart stable sur les 5 ans *(question 4, sous réserve de validation)*.

## Limites

- Prix hors frais de notaire : le budget de 200 000 € s'entend frais non compris.
- Logements neufs (VEFA) exclus, leur prix n'étant pas comparable à celui de l'ancien.
- Médianes calculées par vente (une vente peut occuper plusieurs lignes du fichier) ; prix au m² aberrants retirés (1,5 × l'écart interquartile).
- Communes de moins de 20 ventes sur la sélection : pas d'indicateur publié.
- Analyse descriptive : un écart entre communes montre une différence, pas sa cause.
- Les ventes pour 1 000 habitants (`src/join.py`) comptent toutes les ventes nettoyées. Le tableau de bord retire en plus les prix au m² aberrants : ses nombres de ventes par commune sont donc plus bas (26 % de moins pour Neuilly-sur-Seine).

Le détail des anomalies est dans [`docs/anomalies.md`](docs/anomalies.md) et celui des choix d'équipe dans [`docs/decisions.md`](docs/decisions.md).

## Équipe

| Membre | Rôle | GitHub |
| --- | --- | --- |
| À compléter | A — chef de projet, indicateurs et évolution des prix | Jerem-Bri |
| À compléter | B — nettoyage, comparaison des communes, dépôt Git | À compléter |
| À compléter | C — données externes, carte, soutenance | À compléter |
| À compléter | D — profil des données, squelette du tableau de bord | À compléter |

