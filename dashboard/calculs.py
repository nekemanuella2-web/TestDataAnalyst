from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "processed"


def lire(nom):
    return pd.read_csv(DATA / (nom + ".csv"), sep=";", encoding="utf-8-sig")


def charger():
    tables = {nom: lire(nom) for nom in ["transactions", "tickets", "enquete", "campagnes", "communes", "services", "structures", "calendrier"]}
    # la région vient de la commune, les communes vides deviennent Non renseigné
    regions = tables["communes"][["commune_id", "region"]]
    for nom in ["transactions", "tickets", "enquete", "campagnes"]:
        df = tables[nom]
        df["region"] = df.merge(regions, on="commune_id", how="left")["region"].fillna("Non renseigné").values
    noms = tables["services"][["service_id", "nom_service"]]
    for nom in ["transactions", "tickets", "enquete"]:
        tables[nom] = tables[nom].merge(noms, on="service_id", how="left")
    return tables


def filtrer(tables, mois, regions, services, canaux):
    resultat = dict(tables)
    for nom in ["transactions", "tickets", "enquete", "campagnes"]:
        df = tables[nom]
        df = df[df["mois"].isin(mois)]
        if regions:
            df = df[df["region"].isin(regions)]
        # les campagnes n'ont pas de service
        if services and nom != "campagnes":
            df = df[df["nom_service"].isin(services)]
        # seul le fichier des transactions a un canal de soumission
        if canaux and nom == "transactions":
            df = df[df["canal"].isin(canaux)]
        resultat[nom] = df
    communes = tables["communes"]
    if regions:
        communes = communes[communes["region"].isin(regions)]
    resultat["communes"] = communes
    return resultat


def rapport(numerateur, denominateur, facteur=100):
    if denominateur == 0:
        return None
    return facteur * numerateur / denominateur


def campagnes_valides(campagnes):
    # même règle que src/kpi.py, il faut un budget et un nombre de personnes touchées valide
    return campagnes.dropna(subset=["personnes_touchees", "budget_fcfa"])


def kpi(tables):
    transactions = tables["transactions"]
    tickets = tables["tickets"]
    enquete = tables["enquete"]
    campagnes = campagnes_valides(tables["campagnes"])
    population = tables["communes"]["population_estimee"].sum()
    delai_connu = transactions["delai_cible_respecte"].notna().sum()
    clotures = tickets[tickets["est_cloture"]]
    notes_valides = enquete["est_satisfait"].notna().sum()

    return {
        "Part des canaux numériques": (rapport(transactions["canal_numerique"].sum(), len(transactions)), len(transactions)),
        "Transactions pour 100 000 habitants": (rapport(len(transactions), population, 100000), len(transactions)),
        "Taux d'aboutissement": (rapport(transactions["est_terminee"].sum(), len(transactions)), len(transactions)),
        "Respect du délai cible": (rapport((transactions["delai_cible_respecte"] == True).sum(), delai_connu), delai_connu),
        "Tickets pour 100 transactions": (rapport(len(tickets), len(transactions)), len(tickets)),
        "Délai médian de résolution": (clotures["delai_resolution_jours"].median() if len(clotures) else None, len(clotures)),
        "Taux de satisfaction": (rapport((enquete["est_satisfait"] == True).sum(), notes_valides), notes_valides),
        "Taux de conversion des campagnes": (rapport(campagnes["clics_ou_inscriptions"].sum(), campagnes["personnes_touchees"].sum()), len(campagnes)),
    }


# intervalle de Wilson à 95 %
def wilson(succes, total, z=1.96):
    p = succes / total
    centre = (p + z * z / (2 * total)) / (1 + z * z / total)
    marge = z * np.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return 100 * (centre - marge), 100 * (centre + marge)


def taux_par(df, groupe, colonne):
    df = df[df[colonne].notna()]
    succes = df[colonne] == True
    resultat = succes.groupby(df[groupe]).agg(["count", "sum"])
    resultat.columns = ["n", "succes"]
    resultat["taux"] = 100 * resultat["succes"] / resultat["n"]
    resultat["ic_bas"], resultat["ic_haut"] = wilson(resultat["succes"], resultat["n"])
    taux_global = 100 * succes.sum() / len(df) if len(df) else 0
    resultat["ecart"] = ""
    resultat.loc[resultat["ic_bas"] > taux_global, "ecart"] = "au-dessus"
    resultat.loc[resultat["ic_haut"] < taux_global, "ecart"] = "en dessous"
    # les groupes de moins de 30 cas ne sont pas signalés
    resultat.loc[resultat["n"] < 30, "ecart"] = ""
    return resultat.reset_index(), taux_global
