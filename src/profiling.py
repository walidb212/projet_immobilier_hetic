"""Profil du jeu de données DVF du 92 avant nettoyage (EF-02).

Dimensions et types, taux de valeurs manquantes par colonne, cardinalité de
type_local, nature_mutation et nom_commune, période couverte.
"""
from pathlib import Path

import pandas as pd

DEPARTEMENT = "92"

# Chemins relatifs à la racine du projet (aucun chemin absolu)
RACINE = Path(__file__).resolve().parent.parent
FICHIER_DVF = RACINE / "data" / "processed" / f"dvf_{DEPARTEMENT}_brut.parquet"
SORTIE = RACINE / "docs" / "profil_dvf.md"

COLONNES_CARDINALITE = ["type_local", "nature_mutation", "nom_commune"]


def profil_colonnes(dvf: pd.DataFrame) -> pd.DataFrame:
    """Type et taux de valeurs manquantes de chaque colonne."""
    return pd.DataFrame(
        {
            "colonne": dvf.columns,
            "type": [str(t) for t in dvf.dtypes],
            "manquants_pct": (dvf.isna().mean() * 100).round(1).to_numpy(),
        }
    )


def cardinalite(dvf: pd.DataFrame, colonne: str) -> pd.DataFrame:
    """Valeurs distinctes d'une colonne, avec leur effectif (manquants inclus)."""
    effectifs = dvf[colonne].value_counts(dropna=False).reset_index()
    effectifs.columns = [colonne, "lignes"]
    return effectifs


def periode(dvf: pd.DataFrame) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Première et dernière date de mutation."""
    return dvf["date_mutation"].min(), dvf["date_mutation"].max()


def tableau_markdown(df: pd.DataFrame) -> str:
    """Convertit un tableau en Markdown, sans dépendance supplémentaire."""
    entetes = "| " + " | ".join(df.columns) + " |"
    separateur = "| " + " | ".join("---" for _ in df.columns) + " |"
    lignes = ["| " + " | ".join(str(v) for v in ligne) + " |" for ligne in df.to_numpy()]
    return "\n".join([entetes, separateur, *lignes])


def rediger_profil(dvf: pd.DataFrame) -> str:
    """Assemble le profil complet en Markdown."""
    debut, fin = periode(dvf)
    parties = [
        f"# Profil du jeu de données DVF du {DEPARTEMENT} (avant nettoyage)",
        f"- **Lignes** : {len(dvf):,}".replace(",", " "),
        f"- **Colonnes** : {dvf.shape[1]}",
        f"- **Période couverte** : du {debut.date()} au {fin.date()}",
        "## Types et valeurs manquantes",
        tableau_markdown(profil_colonnes(dvf)),
    ]
    for colonne in COLONNES_CARDINALITE:
        valeurs = cardinalite(dvf, colonne)
        parties.append(f"## {colonne} : {len(valeurs)} valeurs distinctes")
        # nom_commune a une trentaine de valeurs : on affiche les 40 plus fréquentes
        parties.append(tableau_markdown(valeurs.head(40)))
    return "\n\n".join(parties) + "\n"


def main() -> None:
    """Lit le Parquet brut, affiche le profil et l'enregistre dans docs/."""
    dvf = pd.read_parquet(FICHIER_DVF)
    texte = rediger_profil(dvf)

    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(texte, encoding="utf-8")

    print(texte)
    print(f"Profil enregistré dans {SORTIE}")


if __name__ == "__main__":
    main()