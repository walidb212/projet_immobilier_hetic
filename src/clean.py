"""Regroupe les lignes DVF par mutation et garde les ventes d'un seul logement.

Entrée : data/processed/dvf_92_brut.parquet (produit par src/download.py)
Sortie : data/processed/ventes_92.parquet, une ligne par vente, avec prix_m2
"""

from pathlib import Path

import pandas as pd

DEPARTEMENT = "92"
LOGEMENTS = ["Maison", "Appartement"]
LOCAL_COMMERCIAL = "Local industriel. commercial ou assimilé"

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_PROCESSED = RACINE / "data" / "processed"
ENTREE = DOSSIER_PROCESSED / f"dvf_{DEPARTEMENT}_brut.parquet"
SORTIE = DOSSIER_PROCESSED / f"ventes_{DEPARTEMENT}.parquet"

COLONNES_SORTIE = [
    "id_mutation",
    "date_mutation",
    "valeur_fonciere",
    "code_postal",
    "code_commune",
    "nom_commune",
    "code_departement",
    "type_local",
    "surface_reelle_bati",
    "nombre_pieces_principales",
    "longitude",
    "latitude",
    "prix_m2",
]


def retirer_doublons_maisons(dvf: pd.DataFrame) -> pd.DataFrame:
    """Retire les lignes répétées d'une même maison.

    Une maison est répétée pour chaque nature de terrain (sol, jardin...).
    Des appartements identiques sans numéro de lot sont en revanche des
    logements distincts d'un immeuble vendu en bloc : on ne les retire pas.
    """
    doublons = (dvf["type_local"] == "Maison") & dvf.duplicated()
    return dvf[~doublons]


def regrouper_ventes(dvf: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Renvoie une ligne par vente d'un seul logement et le bilan des retraits.

    Les biens sont comptés sur la vente entière avant tout filtre de type :
    sinon un appartement vendu avec une boutique passerait pour une vente simple.
    """
    bilan = []

    def noter(etape: str, avant: int, apres: int) -> None:
        bilan.append(
            {
                "etape": etape,
                "ventes_retirees": avant - apres,
                "ventes_restantes": apres,
            }
        )

    total = dvf["id_mutation"].nunique()
    ventes = dvf[dvf["nature_mutation"] == "Vente"]
    reste = ventes["id_mutation"].nunique()
    noter("Nature autre que « Vente » (dont VEFA)", total, reste)

    ventes = retirer_doublons_maisons(ventes)
    est_logement = ventes["type_local"].isin(LOGEMENTS)
    est_commerce = ventes["type_local"] == LOCAL_COMMERCIAL
    nb_logements = est_logement.groupby(ventes["id_mutation"]).transform("sum")
    nb_commerces = est_commerce.groupby(ventes["id_mutation"]).transform("sum")

    filtres = [
        ("Aucun logement", nb_logements > 0),
        ("Plusieurs logements", nb_logements == 1),
        ("Avec local commercial", nb_commerces == 0),
    ]
    garder = pd.Series(True, index=ventes.index)
    for etape, condition in filtres:
        garder &= condition
        avant, reste = reste, ventes.loc[garder, "id_mutation"].nunique()
        noter(etape, avant, reste)

    logements = ventes[garder & est_logement]
    # NaN > 0 vaut False : les valeurs manquantes sont retirées aussi
    for etape, colonne in [
        ("Prix manquant ou nul", "valeur_fonciere"),
        ("Surface manquante ou nulle", "surface_reelle_bati"),
    ]:
        logements = logements[logements[colonne] > 0]
        avant, reste = reste, len(logements)
        noter(etape, avant, reste)

    logements = logements.assign(
        prix_m2=logements["valeur_fonciere"] / logements["surface_reelle_bati"]
    )
    return logements[COLONNES_SORTIE].reset_index(drop=True), pd.DataFrame(bilan)


def main() -> None:
    """Nettoie le fichier brut et écrit une ligne par vente en Parquet."""
    dvf = pd.read_parquet(ENTREE)
    ventes, bilan = regrouper_ventes(dvf)

    if not ventes["id_mutation"].is_unique:
        raise ValueError("Une vente occupe encore plusieurs lignes")

    ventes.to_parquet(SORTIE, index=False)
    print(f"Mutations au départ : {dvf['id_mutation'].nunique()}")
    print(bilan.to_string(index=False))
    print(f"{len(ventes)} ventes enregistrées dans {SORTIE}")


if __name__ == "__main__":
    main()
