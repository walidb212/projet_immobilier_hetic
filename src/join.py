"""Jointure DVF + populations de référence Insee, ventes pour 1 000 habitants.

Source population : Insee, populations de référence 2023
https://www.insee.fr/fr/statistiques/8680726
"""
from pathlib import Path

import pandas as pd

DEPARTEMENT = "92"
SEUIL_VENTES = 20  # décision D10

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_PROCESSED = RACINE / "data" / "processed"
FICHIER_INSEE = RACINE / "data" / "raw" / "insee" / "donnees_communes.csv"
FICHIER_DVF = DOSSIER_PROCESSED / f"dvf_{DEPARTEMENT}_brut.parquet"
SORTIE = DOSSIER_PROCESSED / f"ventes_pour_1000_hab_{DEPARTEMENT}.parquet"


def charger_population() -> pd.DataFrame:
    """Charge les populations de référence des communes du département."""
    df = pd.read_csv(
        FICHIER_INSEE,
        sep=";",
        usecols=["DEP", "COM", "Commune", "PMUN", "PTOT"],
        dtype={"DEP": str, "COM": str},  
    )
    df = df[df["DEP"] == DEPARTEMENT]
    df = df.rename(
        columns={
            "COM": "code_commune",
            "Commune": "nom_commune",
            "PMUN": "population_municipale",
            "PTOT": "population_totale",
        }
    )
    return df.drop(columns="DEP").reset_index(drop=True)


def compter_ventes(dvf: pd.DataFrame) -> pd.DataFrame:
    """Compte les ventes de logements par commune (une vente = un id_mutation)."""
    logements = dvf[
        (dvf["nature_mutation"] == "Vente")
        & dvf["type_local"].isin(["Maison", "Appartement"])
    ]
    ventes = logements.groupby("code_commune")["id_mutation"].nunique()
    return ventes.rename("nb_ventes").reset_index()


def joindre(ventes: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """Joint ventes et population, et compte les communes sans correspondance."""
    fusion = population.merge(
        ventes, on="code_commune", how="outer", indicator=True
    )

    sans_insee = fusion[fusion["_merge"] == "right_only"]
    sans_vente = fusion[fusion["_merge"] == "left_only"]

    print(f"Communes Insee ({DEPARTEMENT}) : {len(population)}")
    print(f"Communes avec ventes dans DVF : {len(ventes)}")
    print(f"Communes DVF sans correspondance Insee : {len(sans_insee)}")
    if len(sans_insee) > 0:
        print(sans_insee["code_commune"].tolist())
    print(f"Communes Insee sans aucune vente : {len(sans_vente)}")
    if len(sans_vente) > 0:
        print(sans_vente["code_commune"].tolist())

    resultat = fusion[fusion["_merge"] != "right_only"].drop(columns="_merge")
    resultat["nb_ventes"] = resultat["nb_ventes"].fillna(0).astype(int)
    return resultat


def calculer_ventes_pour_1000(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les ventes pour 1 000 habitants et l'indicateur du seuil de ventes."""
    df = df.copy()
    df["ventes_pour_1000_hab"] = (
        df["nb_ventes"] / df["population_municipale"] * 1000
    )
    df["assez_de_ventes"] = df["nb_ventes"] >= SEUIL_VENTES
    return df


def main() -> None:
    """Joint DVF et Insee et écrit le tableau par commune en Parquet."""
    dvf = pd.read_parquet(
        FICHIER_DVF,
        columns=["id_mutation", "nature_mutation", "type_local", "code_commune"],
    )
    population = charger_population()
    ventes = compter_ventes(dvf)
    resultat = calculer_ventes_pour_1000(joindre(ventes, population))

    DOSSIER_PROCESSED.mkdir(parents=True, exist_ok=True)
    resultat.to_parquet(SORTIE, index=False)

    print(f"{len(resultat)} communes enregistrées dans {SORTIE}")
    print(resultat.sort_values("ventes_pour_1000_hab", ascending=False).head(5))


if __name__ == "__main__":
    main()