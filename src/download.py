"""Télécharge les DVF géolocalisées du 92 (juillet 2021 à juin 2026) en Parquet.

Source : DGFiP, retraité par Etalab (Licence Etalab 2.0)
https://www.data.gouv.fr/fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/
Les fichiers couvrent toute la France : on les lit par morceaux et on ne garde
que le département choisi, pour tenir dans 8 Go de RAM.
"""
from datetime import date
from pathlib import Path

import pandas as pd
import requests

DEPARTEMENT = "92"

BASE = (
    "https://static.data.gouv.fr/resources/"
    "demandes-de-valeurs-foncieres-geolocalisees/"
)
# Juillet 2021 à juin 2026 (décision D2)
FICHIERS = {
    "2021_s2": BASE + "20261020-113024/full-2021-s2.csv.gz",
    "2022": BASE + "20261020-114218/full-2022.csv.gz",
    "2023": BASE + "20261020-114336/full-2023.csv.gz",
    "2024": BASE + "20261020-114532/full-2024.csv.gz",
    "2025": BASE + "20261020-114721/full-2025.csv.gz",
    "2026_s1": BASE + "20261020-114825/full-2026-s1.csv.gz",
}

# Chemins relatifs à la racine du projet (aucun chemin absolu)
RACINE = Path(__file__).resolve().parent.parent
DOSSIER_RAW = RACINE / "data" / "raw"
DOSSIER_PROCESSED = RACINE / "data" / "processed"

# Seulement les colonnes utiles (limite de 8 Go de RAM)
COLONNES = [
    "id_mutation",
    "date_mutation",
    "nature_mutation",
    "valeur_fonciere",
    "code_postal",
    "code_commune",
    "nom_commune",
    "code_departement",
    "id_parcelle",
    "lot1_numero",
    "lot2_numero",
    "lot3_numero",
    "lot4_numero",
    "lot5_numero",
    "type_local",
    "surface_reelle_bati",
    "nombre_pieces_principales",
    "longitude",
    "latitude",
]

# Les codes restent en texte pour ne pas perdre le zéro initial
TYPES = {
    "id_mutation": str,
    "code_postal": str,
    "code_commune": str,
    "code_departement": str,
    "id_parcelle": str,
    "lot1_numero": str,
    "lot2_numero": str,
    "lot3_numero": str,
    "lot4_numero": str,
    "lot5_numero": str,
}

TAILLE_MORCEAU = 500_000  # lignes lues à la fois


def chemin_departement(nom: str) -> Path:
    """Chemin de l'extrait du département pour une période."""
    return DOSSIER_RAW / f"dvf_{DEPARTEMENT}_{nom}.csv.gz"


def extraire_departement(nom: str, url: str) -> Path:
    """Télécharge un fichier France entière et n'en garde que le département."""
    DOSSIER_RAW.mkdir(parents=True, exist_ok=True)
    sortie = chemin_departement(nom)
    if sortie.exists():
        print(f"{nom} : déjà extrait")
        return sortie

    complet = DOSSIER_RAW / f"france_{nom}.csv.gz"
    print(f"{nom} : téléchargement de {url}")
    with requests.get(url, stream=True, timeout=120) as reponse:
        reponse.raise_for_status()
        with open(complet, "wb") as fichier:
            for bloc in reponse.iter_content(chunk_size=1024 * 1024):
                fichier.write(bloc)

    gardes = []
    for morceau in pd.read_csv(
        complet, usecols=COLONNES, dtype=TYPES, chunksize=TAILLE_MORCEAU
    ):
        gardes.append(morceau[morceau["code_departement"] == DEPARTEMENT])
    pd.concat(gardes, ignore_index=True).to_csv(sortie, index=False)

    complet.unlink()  # le fichier France entière n'est plus utile
    print(f"{nom} : extrait enregistré dans {sortie}")
    return sortie


def charger(chemin: Path) -> pd.DataFrame:
    """Charge un extrait en ne gardant que les colonnes utiles."""
    df = pd.read_csv(chemin, usecols=COLONNES, dtype=TYPES)
    df["date_mutation"] = pd.to_datetime(df["date_mutation"])
    return df


def main() -> None:
    """Prépare tous les extraits et écrit un seul fichier Parquet brut."""
    morceaux = [
        charger(extraire_departement(nom, url)) for nom, url in FICHIERS.items()
    ]
    dvf = pd.concat(morceaux, ignore_index=True)

    DOSSIER_PROCESSED.mkdir(parents=True, exist_ok=True)
    sortie = DOSSIER_PROCESSED / f"dvf_{DEPARTEMENT}_brut.parquet"
    dvf.to_parquet(sortie, index=False)

    # Date de modification des extraits (et non la date du jour)
    plus_recent = max(chemin_departement(nom).stat().st_mtime for nom in FICHIERS)
    date_telechargement = date.fromtimestamp(plus_recent)

    print(f"{len(dvf)} lignes enregistrées dans {sortie}")
    print(f"Période : {dvf['date_mutation'].min().date()} à {dvf['date_mutation'].max().date()}")
    print(f"Données téléchargées le {date_telechargement} (data.gouv.fr, Etalab)")


if __name__ == "__main__":
    main()