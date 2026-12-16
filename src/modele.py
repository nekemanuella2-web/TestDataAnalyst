import os
import pandas as pd

DATA = "data/processed/"
OUT = "outputs/modele/"
os.makedirs(OUT, exist_ok=True)


def lire(nom):
    return pd.read_csv(DATA + nom + ".csv", sep=";", encoding="utf-8-sig")


services = lire("services")
communes = lire("communes")
structures = lire("structures")
transactions = lire("transactions")
tickets = lire("tickets")
enquete = lire("enquete")
campagnes = lire("campagnes")

# dimension calendrier, un mois par ligne sur toute la période
mois = pd.period_range("2025-01", "2026-12", freq="M")
calendrier = pd.DataFrame({"mois": mois.strftime("%Y-%m")})
calendrier["annee"] = mois.year
calendrier["trimestre"] = mois.year.astype(str) + "-T" + mois.quarter.astype(str)
calendrier["mois_complet"] = calendrier["mois"] != "2026-12"
calendrier.to_csv(DATA + "calendrier.csv", sep=";", index=False, encoding="utf-8-sig")

dimensions = {
    "services": (services, "service_id"),
    "communes": (communes, "commune_id"),
    "structures": (structures, "structure_id"),
    "calendrier": (calendrier, "mois"),
}

faits = {
    "transactions": (transactions, "transaction_id", ["service_id", "commune_id", "structure_id", "mois"]),
    "tickets": (tickets, "ticket_id", ["service_id", "commune_id", "mois"]),
    "enquete": (enquete, "reponse_id", ["service_id", "commune_id", "mois"]),
    "campagnes": (campagnes, "campagne_id", ["commune_id", "mois"]),
}

controles = []


def noter(controle, table, cle, valeur, attendu):
    controles.append({
        "controle": controle,
        "table": table,
        "cle": cle,
        "valeur": valeur,
        "attendu": attendu,
        "resultat": "ok" if valeur == attendu else "écart",
    })


# 1. chaque clé primaire est unique
for nom, (df, cle) in dimensions.items():
    noter("clé unique", nom, cle, int(df[cle].duplicated().sum()), 0)
for nom, (df, cle, liens) in faits.items():
    noter("clé unique", nom, cle, int(df[cle].duplicated().sum()), 0)

# 2. clés étrangères vides ou inconnues
dimension_de = {"service_id": "services", "commune_id": "communes", "structure_id": "structures", "mois": "calendrier"}
orphelins = []
for nom, (df, cle, liens) in faits.items():
    for lien in liens:
        dim, cle_dim = dimensions[dimension_de[lien]]
        vides = df[lien].isna().sum()
        inconnues = (df[lien].notna() & ~df[lien].isin(dim[cle_dim])).sum()
        orphelins.append({
            "table": nom,
            "cle": lien,
            "lignes": len(df),
            "vides": int(vides),
            "inconnues": int(inconnues),
            "taux_vides_pct": round(100 * vides / len(df), 1),
        })
        noter("clé inconnue", nom, lien, int(inconnues), 0)

# 3. une jointure vers une dimension ne doit pas ajouter de lignes
for nom, (df, cle, liens) in faits.items():
    for lien in liens:
        dim, cle_dim = dimensions[dimension_de[lien]]
        joint = df.merge(dim, left_on=lien, right_on=cle_dim, how="left", suffixes=("", "_dim"))
        noter("lignes après jointure", nom, lien, len(joint), len(df))

# 4. les sous-totaux par service et par région retombent sur le total
transactions_region = transactions.merge(communes[["commune_id", "region"]], on="commune_id", how="left")
transactions_region["region"] = transactions_region["region"].fillna("Non renseigné")
noter("somme par service", "transactions", "service_id", int(transactions.groupby("service_id").size().sum()), len(transactions))
noter("somme par région", "transactions", "commune_id", int(transactions_region.groupby("region").size().sum()), len(transactions))

# la structure n'est pas dans la commune de l'usager, on compte combien de fois elles coïncident
lieu = transactions.merge(structures[["structure_id", "commune_id"]], on="structure_id", suffixes=("", "_structure"))
meme_commune = int((lieu["commune_id"] == lieu["commune_id_structure"]).sum())

controles = pd.DataFrame(controles)
orphelins = pd.DataFrame(orphelins)
controles.to_csv(OUT + "controles_modele.csv", sep=";", index=False, encoding="utf-8-sig")
orphelins.to_csv(OUT + "orphelins.csv", sep=";", index=False, encoding="utf-8-sig")

print(controles.to_string())
print()
print(orphelins.to_string())
print()
print("transactions dont la structure est dans la commune de l'usager", meme_commune)
print("contrôles en écart", (controles["resultat"] != "ok").sum())
