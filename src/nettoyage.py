import os
import pandas as pd

RAW = "data/raw/"
OUT = "data/processed/"
os.makedirs(OUT, exist_ok=True)

journal = []


def noter(table, action, nb_lignes, raison):
    journal.append({"table": table, "action": action, "nb_lignes": int(nb_lignes), "raison": raison})


def lire(nom):
    return pd.read_csv(RAW + nom + ".csv", sep=";", encoding="utf-8-sig")


def ajouter_periode(df, col_date):
    df[col_date] = pd.to_datetime(df[col_date])
    df["annee"] = df[col_date].dt.year
    df["trimestre"] = df[col_date].dt.year.astype(str) + "-T" + df[col_date].dt.quarter.astype(str)
    df["mois"] = df[col_date].dt.strftime("%Y-%m")
    df["mois_complet"] = df["mois"] != "2026-12"
    return df


transactions = lire("transactions_usagers")
catalogue = lire("catalogue_services_numeriques")
structures = lire("structures_publiques")
referentiel = lire("referentiel_territorial")
connectivite = lire("couverture_connectivite")
tickets = lire("tickets_assistance")
enquete = lire("enquete_satisfaction")
campagnes = lire("campagnes_sensibilisation")


# Services
services = catalogue.copy()
services["date_lancement"] = pd.to_datetime(services["date_lancement"])
services["disponible_mobile"] = services["disponible_mobile"] == "Oui"
noter("services", "aucune correction", 0, "table complète et sans doublon")


# Communes
communes = referentiel.drop(columns="distance_lome_km")
noter("communes", "suppression de distance_lome_km", len(communes),
      "les communes du Golfe (Lomé) sont à plus de 470 km de Lomé, variable non fiable")

nb_avant = len(communes)
communes = communes.merge(connectivite, on="commune_id", how="left")
if len(communes) != nb_avant:
    raise ValueError("la jointure communes connectivité a créé des lignes")
noter("communes", "ajout de la connectivité (jointure 1 pour 1 sur commune_id)", len(communes),
      "une seule mesure par commune, aucune ligne ajoutée")
noter("communes", "valeurs manquantes de connectivité laissées vides",
      communes[["couverture_4g_pct", "debit_median_mbps"]].isna().any(axis=1).sum(),
      "pas d'imputation, ces communes sont exclues des calculs qui utilisent la variable")

communes["indice_douteux"] = (communes["indice_accessibilite_numerique"] == 0) & (communes["couverture_4g_pct"] > 0)
noter("communes", "signalement indice à 0 avec une couverture 4G", communes["indice_douteux"].sum(),
      "valeur conservée mais signalée (COM011)")

communes["tranche_connectivite"] = pd.qcut(communes["indice_accessibilite_numerique"], 3,
                                           labels=["faible", "moyenne", "forte"])
noter("communes", "création de tranche_connectivite (terciles de l'indice)", len(communes),
      "pour comparer les communes par niveau de connectivité")


# Structures
structures["date_mise_service"] = pd.to_datetime(structures["date_mise_service"])
structures["postes_par_agent"] = (structures["postes_numeriques"] / structures["effectif_total"]).round(2)
structures["postes_superieurs_effectif"] = structures["postes_numeriques"] > structures["effectif_total"]
noter("structures", "signalement plus de postes que d'agents", structures["postes_superieurs_effectif"].sum(),
      "possible (postes en libre service), conservé")


# Transactions
nb = transactions.duplicated().sum()
transactions = transactions.drop_duplicates()
noter("transactions", "suppression des doublons exacts", nb, "lignes strictement identiques")

doublons_id = transactions["transaction_id"].duplicated(keep=False)
a_supprimer = doublons_id & transactions["commune_id"].isna()
transactions = transactions[~a_supprimer]
noter("transactions", "suppression de la version sans commune des identifiants en double", a_supprimer.sum(),
      "TX00847 et TX02829, l'autre version est identique avec la commune renseignée")

nb = (transactions["canal"] == "web").sum()
transactions["canal"] = transactions["canal"].replace("web", "Web")
noter("transactions", "canal 'web' remplacé par 'Web'", nb, "faute de casse")

nb = (transactions["statut_transaction"] == "Terminee").sum()
transactions["statut_transaction"] = transactions["statut_transaction"].replace("Terminee", "Terminée")
noter("transactions", "statut 'Terminee' remplacé par 'Terminée'", nb, "faute d'accent")

transactions["delai_negatif"] = transactions["delai_traitement_jours"] < 0
transactions.loc[transactions["delai_negatif"], "delai_traitement_jours"] = None
noter("transactions", "délai négatif remplacé par une valeur vide", transactions["delai_negatif"].sum(),
      "un délai ne peut pas être négatif")

transactions["tentatives_nulles"] = transactions["tentatives_soumission"] == 0
transactions.loc[transactions["tentatives_nulles"], "tentatives_soumission"] = None
noter("transactions", "zéro tentative remplacé par une valeur vide", transactions["tentatives_nulles"].sum(),
      "une transaction suppose au moins une soumission")

noter("transactions", "délais manquants laissés vides", transactions["delai_traitement_jours"].isna().sum(),
      "pas d'imputation, seules 5 transactions terminées sont concernées (4 délais négatifs et 1 manquant)")
noter("transactions", "communes manquantes laissées vides", transactions["commune_id"].isna().sum(),
      "classées en non renseigné dans les analyses territoriales")

transactions = ajouter_periode(transactions, "date_soumission")
noter("transactions", "décembre 2026 signalé comme mois incomplet", (~transactions["mois_complet"]).sum(),
      "données arrêtées au 1er décembre, exclu des tendances mensuelles")

nb_avant = len(transactions)
transactions = transactions.merge(services[["service_id", "delai_cible_jours", "date_lancement"]],
                                  on="service_id", how="left")
if len(transactions) != nb_avant:
    raise ValueError("la jointure transactions services a créé des lignes")

transactions["avant_lancement"] = transactions["date_soumission"] < transactions["date_lancement"]
noter("transactions", "signalement des transactions avant le lancement du service",
      transactions["avant_lancement"].sum(), "SVC07, conservées mais à exclure des indicateurs de ce service")
transactions = transactions.drop(columns="date_lancement")

statut_structure = structures.set_index("structure_id")["statut"]
transactions["structure_en_travaux"] = transactions["structure_id"].map(statut_structure) == "En travaux"
noter("transactions", "signalement des transactions d'une structure en travaux",
      transactions["structure_en_travaux"].sum(), "incohérence entre le statut et l'activité de STR008")

transactions["est_terminee"] = transactions["statut_transaction"] == "Terminée"
transactions["est_rejetee"] = transactions["statut_transaction"] == "Rejetée"
transactions["est_abandonnee"] = transactions["statut_transaction"] == "Abandonnée"
transactions["est_en_cours"] = transactions["statut_transaction"] == "En cours"
transactions["canal_numerique"] = transactions["canal"].isin(["Web", "Mobile", "USSD"])
transactions["est_payant"] = transactions["montant_paye_fcfa"] > 0
transactions["assistance_requise"] = transactions["assistance_requise"] == "Oui"

transactions["delai_cible_respecte"] = None
avec_delai = transactions["est_terminee"] & transactions["delai_traitement_jours"].notna()
transactions.loc[avec_delai, "delai_cible_respecte"] = (
    transactions.loc[avec_delai, "delai_traitement_jours"] <= transactions.loc[avec_delai, "delai_cible_jours"]
)
noter("transactions", "création de delai_cible_respecte", avec_delai.sum(),
      "calculé seulement pour les transactions terminées avec un délai connu")

transactions["paiement_non_termine"] = transactions["est_payant"] & ~transactions["est_terminee"]
noter("transactions", "signalement des paiements sur transaction non terminée",
      transactions["paiement_non_termine"].sum(), "possible paiement au dépôt, conservé")


# Tickets
nb = (tickets["categorie_ticket"] == "Connexion").sum()
tickets["categorie_ticket"] = tickets["categorie_ticket"].replace("Connexion", "Problème de connexion")
noter("tickets", "catégorie 'Connexion' regroupée avec 'Problème de connexion'", nb, "même problème")

noter("tickets", "priorité 'Urgente' conservée", (tickets["priorite"] == "Urgente").sum(),
      "modalité non documentée, gardée à part plutôt que fusionnée sans preuve")

nb = (tickets["commune_id"] == "COMMUNE_INCONNUE").sum()
tickets["commune_id"] = tickets["commune_id"].replace("COMMUNE_INCONNUE", None)
noter("tickets", "'COMMUNE_INCONNUE' remplacé par une valeur vide", nb, "pas d'identifiant de commune")

tickets = ajouter_periode(tickets, "date_ouverture")
tickets["date_cloture"] = pd.to_datetime(tickets["date_cloture"])
tickets = tickets.rename(columns={"delai_resolution_heures": "delai_resolution_brut"})
tickets["delai_resolution_jours"] = (tickets["date_cloture"] - tickets["date_ouverture"]).dt.days
noter("tickets", "délai de résolution recalculé en jours à partir des dates",
      tickets["delai_resolution_jours"].notna().sum(),
      "la colonne en heures correspond au nombre de jours, colonne d'origine gardée sous delai_resolution_brut")
noter("tickets", "délais bruts à moins 5 remplacés par le calcul depuis les dates",
      (tickets["delai_resolution_brut"] < 0).sum(), "valeur impossible, les dates sont présentes")

noter("tickets", "signalement des tickets de décembre 2026", (~tickets["mois_complet"]).sum(),
      "mois incomplet")

tickets["est_cloture"] = tickets["statut_ticket"] != "En attente"
tickets["est_resolu"] = tickets["statut_ticket"] == "Résolu"


# Enquête
enquete["satisfaction_hors_echelle"] = ~enquete["satisfaction_globale"].between(1, 5)
enquete.loc[enquete["satisfaction_hors_echelle"], "satisfaction_globale"] = None
noter("enquete", "satisfaction hors de 1 à 5 remplacée par une valeur vide",
      enquete["satisfaction_hors_echelle"].sum(), "valeur 7 hors échelle")

enquete["facilite_hors_echelle"] = ~enquete["facilite_utilisation"].between(1, 5)
enquete.loc[enquete["facilite_hors_echelle"], "facilite_utilisation"] = None
noter("enquete", "facilité hors de 1 à 5 remplacée par une valeur vide",
      enquete["facilite_hors_echelle"].sum(), "valeur 0 hors échelle")

nb = (enquete["recommanderait_service"] == "Incertain").sum()
enquete["recommanderait_service"] = enquete["recommanderait_service"].replace("Incertain", "Ne sait pas")
noter("enquete", "'Incertain' regroupé avec 'Ne sait pas'", nb, "même réponse")

noter("enquete", "communes manquantes laissées vides", enquete["commune_id"].isna().sum(),
      "classées en non renseigné")

enquete = ajouter_periode(enquete, "date_reponse")
enquete["est_satisfait"] = None
note_valide = enquete["satisfaction_globale"].notna()
enquete.loc[note_valide, "est_satisfait"] = enquete.loc[note_valide, "satisfaction_globale"] >= 4
noter("enquete", "création de est_satisfait (note 4 ou 5)", note_valide.sum(), "notes valides seulement")


# Campagnes
campagnes["personnes_touchees_invalide"] = campagnes["personnes_touchees"] < 0
campagnes.loc[campagnes["personnes_touchees_invalide"], "personnes_touchees"] = None
noter("campagnes", "personnes touchées à moins 100 remplacées par une valeur vide",
      campagnes["personnes_touchees_invalide"].sum(), "valeur de remplissage, pas un vrai chiffre")

noter("campagnes", "budgets manquants laissés vides", campagnes["budget_fcfa"].isna().sum(),
      "exclus des calculs de coût")

campagnes = ajouter_periode(campagnes, "date_debut")
campagnes["taux_interaction"] = campagnes["interactions"] / campagnes["personnes_touchees"]
campagnes["taux_conversion"] = campagnes["clics_ou_inscriptions"] / campagnes["personnes_touchees"]
campagnes["cout_par_inscription"] = campagnes["budget_fcfa"] / campagnes["clics_ou_inscriptions"]
noter("campagnes", "création des taux d'interaction, de conversion et du coût par inscription", len(campagnes),
      "vides quand une composante manque")


# Enregistrement
tables = {
    "services": services,
    "communes": communes,
    "structures": structures,
    "transactions": transactions,
    "tickets": tickets,
    "enquete": enquete,
    "campagnes": campagnes,
}
for nom, df in tables.items():
    df.to_csv(OUT + nom + ".csv", sep=";", index=False, encoding="utf-8-sig")
    print(nom, df.shape)

journal = pd.DataFrame(journal)
journal.index = journal.index + 1
journal.to_csv("docs/journal_transformations.csv", sep=";", index_label="etape", encoding="utf-8-sig")
print()
print(journal.to_string())
