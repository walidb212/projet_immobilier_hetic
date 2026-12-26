"""Télécharge les DVF géolocalisées d'un département et les sauvegarde en Parquet.

Source : DGFiP, retraité par Etalab (Licence Etalab 2.0)
https://files.data.gouv.fr/geo-dvf/
"""
from datetime import date
from pathlib import Path

import pandas as pd
import requests

DEPARTEMENT = "44"

ANNEES = [2021, 2022, 2023, 2024, 2025]

URL = (
    "https://files.data.gouv.fr/geo-dvf/latest/csv/"
    "{annee}/departements/{dep}.csv.gz"
)


RACINE = Path(__file__).resolve().parent.parent
DOSSIER_RAW = RACINE / "data" / "raw"
DOSSIER_PROCESSED = RACINE / "data" / "processed"


COLONNES = [
    "id_mutation",
    "date_mutation",
    "nature_mutation",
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
]


TYPES = {
    "id_mutation": str,
    "code_postal": str,
    "code_commune": str,
    "code_departement": str,
}


def telecharger(annee: int) -> Path:
    """Télécharge le fichier d'une année (sauf s'il existe déjà)."""
    DOSSIER_RAW.mkdir(parents=True, exist_ok=True)
    chemin = DOSSIER_RAW / f"dvf_{DEPARTEMENT}_{annee}.csv.gz"
    if chemin.exists():
        print(f"{annee} : déjà téléchargé")
        return chemin
    url = URL.format(annee=annee, dep=DEPARTEMENT)
    print(f"{annee} : téléchargement de {url}")
    reponse = requests.get(url, timeout=120)
    reponse.raise_for_status()
    chemin.write_bytes(reponse.content)
    return chemin


def charger(chemin: Path) -> pd.DataFrame:
    """Charge un fichier en ne gardant que les colonnes utiles."""
    df = pd.read_csv(chemin, usecols=COLONNES, dtype=TYPES)
    df["date_mutation"] = pd.to_datetime(df["date_mutation"])
    return df


def main() -> None:
    """Télécharge toutes les années et écrit un seul fichier Parquet."""
    morceaux = [charger(telecharger(annee)) for annee in ANNEES]
    dvf = pd.concat(morceaux, ignore_index=True)

    DOSSIER_PROCESSED.mkdir(parents=True, exist_ok=True)
    sortie = DOSSIER_PROCESSED / f"dvf_{DEPARTEMENT}.parquet"
    dvf.to_parquet(sortie, index=False)

    print(f"{len(dvf)} lignes enregistrées dans {sortie}")
    print(f"Téléchargé le {date.today()} depuis files.data.gouv.fr (Etalab)")


if __name__ == "__main__":
    main()