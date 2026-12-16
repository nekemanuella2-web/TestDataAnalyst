import os
import pandas as pd

DATA = "data/processed/"
OUT = "outputs/kpi/"
os.makedirs(OUT, exist_ok=True)


def lire(nom):
    return pd.read_csv(DATA + nom + ".csv", sep=";", encoding="utf-8-sig")


def taux(numerateur, denominateur, facteur=100):
    return round(facteur * numerateur / denominateur, 1)


communes = lire("communes")
transactions = lire("transactions")
tickets = lire("tickets")
enquete = lire("enquete")
campagnes = lire("campagnes")

# la région vient de la commune, les communes vides restent dans les totaux
regions = communes[["commune_id", "region"]]
for df in [transactions, tickets, enquete, campagnes]:
    df["region"] = df.merge(regions, on="commune_id", how="left")["region"].fillna("Non renseigné").values

# colonnes de comptage, pour que chaque taux vienne d'une somme
transactions["nb"] = 1
transactions["terminee"] = transactions["est_terminee"].astype(int)
transactions["rejetee"] = transactions["est_rejetee"].astype(int)
transactions["abandonnee"] = transactions["est_abandonnee"].astype(int)
transactions["numerique"] = transactions["canal_numerique"].astype(int)
transactions["delai_connu"] = transactions["delai_cible_respecte"].notna().astype(int)
transactions["dans_le_delai"] = (transactions["delai_cible_respecte"] == True).astype(int)

tickets["nb"] = 1
enquete["note_valide"] = enquete["est_satisfait"].notna().astype(int)
enquete["satisfait"] = (enquete["est_satisfait"] == True).astype(int)

# les campagnes sans budget ou sans nombre de personnes touchées valide sont retirées des deux côtés des taux
campagnes_valides = campagnes.dropna(subset=["personnes_touchees", "budget_fcfa"])


def kpi_transactions(groupe):
    t = transactions.groupby(groupe)[["nb", "terminee", "rejetee", "abandonnee", "numerique", "delai_connu", "dans_le_delai"]].sum()
    resultat = pd.DataFrame({"transactions": t["nb"]})
    resultat["part_numerique_pct"] = taux(t["numerique"], t["nb"])
    resultat["taux_aboutissement_pct"] = taux(t["terminee"], t["nb"])
    resultat["taux_rejet_pct"] = taux(t["rejetee"], t["nb"])
    resultat["taux_abandon_pct"] = taux(t["abandonnee"], t["nb"])
    resultat["respect_delai_cible_pct"] = taux(t["dans_le_delai"], t["delai_connu"])
    return resultat


def kpi_tickets(groupe):
    resultat = pd.DataFrame({"tickets": tickets.groupby(groupe).size()})
    resultat["delai_median_resolution_jours"] = tickets[tickets["est_cloture"]].groupby(groupe)["delai_resolution_jours"].median()
    return resultat


def kpi_enquete(groupe):
    e = enquete.groupby(groupe)[["note_valide", "satisfait"]].sum()
    resultat = pd.DataFrame({"reponses_valides": e["note_valide"]})
    resultat["taux_satisfaction_pct"] = taux(e["satisfait"], e["note_valide"])
    return resultat


def kpi_campagnes(groupe):
    c = campagnes_valides.groupby(groupe)[["budget_fcfa", "personnes_touchees", "clics_ou_inscriptions"]].sum()
    resultat = pd.DataFrame({"campagnes": campagnes_valides.groupby(groupe).size()})
    resultat["taux_conversion_pct"] = taux(c["clics_ou_inscriptions"], c["personnes_touchees"])
    resultat["cout_par_inscription_fcfa"] = (c["budget_fcfa"] / c["clics_ou_inscriptions"]).round(0)
    return resultat


# valeurs globales sur toute la période
nb_transactions = len(transactions)
nb_tickets = len(tickets)
population = communes["population_estimee"].sum()
mois_complets = transactions[transactions["mois_complet"]]
tickets_clotures = tickets[tickets["est_cloture"]]

globales = [
    ["Volume de transactions", "Adoption", round(len(mois_complets) / mois_complets["mois"].nunique(), 0), "transactions par mois", len(mois_complets), mois_complets["mois"].nunique()],
    ["Part des canaux numériques", "Adoption", taux(transactions["numerique"].sum(), nb_transactions), "%", transactions["numerique"].sum(), nb_transactions],
    ["Transactions pour 100 000 habitants", "Adoption", taux(nb_transactions, population, 100000), "pour 100 000 habitants", nb_transactions, population],
    ["Taux d'aboutissement", "Qualité de service", taux(transactions["terminee"].sum(), nb_transactions), "%", transactions["terminee"].sum(), nb_transactions],
    ["Taux de rejet", "Qualité de service", taux(transactions["rejetee"].sum(), nb_transactions), "%", transactions["rejetee"].sum(), nb_transactions],
    ["Taux d'abandon", "Qualité de service", taux(transactions["abandonnee"].sum(), nb_transactions), "%", transactions["abandonnee"].sum(), nb_transactions],
    ["Respect du délai cible", "Qualité de service", taux(transactions["dans_le_delai"].sum(), transactions["delai_connu"].sum()), "%", transactions["dans_le_delai"].sum(), transactions["delai_connu"].sum()],
    ["Tickets pour 100 transactions", "Assistance", taux(nb_tickets, nb_transactions), "pour 100 transactions", nb_tickets, nb_transactions],
    ["Délai médian de résolution", "Assistance", tickets_clotures["delai_resolution_jours"].median(), "jours", None, len(tickets_clotures)],
    ["Taux de satisfaction", "Expérience", taux(enquete["satisfait"].sum(), enquete["note_valide"].sum()), "%", enquete["satisfait"].sum(), enquete["note_valide"].sum()],
    ["Taux de conversion des campagnes", "Sensibilisation", taux(campagnes_valides["clics_ou_inscriptions"].sum(), campagnes_valides["personnes_touchees"].sum()), "%", campagnes_valides["clics_ou_inscriptions"].sum(), campagnes_valides["personnes_touchees"].sum()],
    ["Coût par inscription", "Sensibilisation", round(campagnes_valides["budget_fcfa"].sum() / campagnes_valides["clics_ou_inscriptions"].sum(), 0), "FCFA", campagnes_valides["budget_fcfa"].sum(), campagnes_valides["clics_ou_inscriptions"].sum()],
]
globales = pd.DataFrame(globales, columns=["indicateur", "dimension", "valeur", "unite", "numerateur", "denominateur"])
globales.to_csv(OUT + "kpi_global.csv", sep=";", index=False, encoding="utf-8-sig")

# par mois, décembre 2026 exclu car incomplet
par_mois = kpi_transactions("mois").join(kpi_tickets("mois")).join(kpi_enquete("mois"))
par_mois = par_mois[par_mois.index != "2026-12"]
par_mois["tickets_pour_100_transactions"] = taux(par_mois["tickets"], par_mois["transactions"])
par_mois.to_csv(OUT + "kpi_mois.csv", sep=";", encoding="utf-8-sig")

# par service
par_service = kpi_transactions("service_id").join(kpi_tickets("service_id")).join(kpi_enquete("service_id"))
par_service["tickets_pour_100_transactions"] = taux(par_service["tickets"], par_service["transactions"])
par_service.to_csv(OUT + "kpi_service.csv", sep=";", encoding="utf-8-sig")

# par canal de soumission
par_canal = kpi_transactions("canal").drop(columns="part_numerique_pct")
par_canal.to_csv(OUT + "kpi_canal.csv", sep=";", encoding="utf-8-sig")

# par région, avec la population pour l'usage rapporté aux habitants
population_region = communes.groupby("region")["population_estimee"].sum()
par_region = kpi_transactions("region").join(kpi_tickets("region")).join(kpi_enquete("region")).join(kpi_campagnes("region"))
par_region["tickets_pour_100_transactions"] = taux(par_region["tickets"], par_region["transactions"])
par_region["population"] = population_region
par_region["transactions_pour_100000_habitants"] = taux(par_region["transactions"], par_region["population"], 100000)
par_region.to_csv(OUT + "kpi_region.csv", sep=";", encoding="utf-8-sig")

# campagnes par canal de diffusion et par thème
kpi_campagnes("canal_diffusion").to_csv(OUT + "kpi_campagnes_canal.csv", sep=";", encoding="utf-8-sig")
kpi_campagnes("theme").to_csv(OUT + "kpi_campagnes_theme.csv", sep=";", encoding="utf-8-sig")

pd.set_option("display.width", 200)
print(globales.to_string())
print()
print(par_region.to_string())
