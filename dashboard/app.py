import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from calculs import charger, filtrer, kpi, taux_par, campagnes_valides, rapport

st.set_page_config(page_title="Services publics numériques, Togo AI Lab", layout="wide")

# palette des rapports Togo AI Lab
SARCELLE = "#0B4F4A"
OR = "#F4B400"
TURQUOISE = "#14877D"
ORANGE = "#D9622B"
VIOLET = "#7A4FA0"
ENCRE = "#16302C"
GRIS = "#8A9A97"
COULEURS = [SARCELLE, OR, TURQUOISE, ORANGE, VIOLET]
ORDRE_STATUTS = ["Terminée", "En cours", "Rejetée", "Abandonnée"]


@st.cache_data
def donnees():
    return charger()


st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');
html, body, [class*="css"], div[data-testid="stMarkdownContainer"] {{ font-family: 'Poppins', sans-serif; }}
.block-container {{ padding: 1.5rem 2.25rem 3rem; max-width: 100%; }}
.bandeau {{ background: {SARCELLE}; border-bottom: 4px solid {OR}; border-radius: 10px; padding: 1.1rem 1.6rem; margin-bottom: 1.2rem; }}
.bandeau .surtitre {{ color: {OR}; font-size: 0.8rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }}
.bandeau h1 {{ color: white; font-size: 1.8rem; font-weight: 700; margin: 0.2rem 0; padding: 0; }}
.bandeau .periode {{ color: #D8E3E1; font-size: 0.85rem; }}
.carte-kpi {{ background: white; border: 1px solid #D8E3E1; border-top: 4px solid {SARCELLE}; border-radius: 10px; padding: 0.8rem 1rem; margin-bottom: 0.8rem; min-height: 120px; }}
.carte-kpi .valeur {{ font-size: 1.7rem; font-weight: 700; }}
.carte-kpi .libelle {{ color: {ENCRE}; font-size: 0.85rem; font-weight: 600; }}
.carte-kpi .effectif {{ color: #5D726E; font-size: 0.75rem; }}
.constats {{ background: white; border: 1px solid #D8E3E1; border-left: 5px solid {OR}; border-radius: 10px; padding: 0.9rem 1.3rem; margin: 0.5rem 0 1.2rem; }}
.constats .titre {{ color: {SARCELLE}; font-weight: 700; margin-bottom: 0.3rem; }}
.constats p {{ color: {ENCRE}; font-size: 0.9rem; margin: 0.25rem 0; }}
.pied {{ color: #5D726E; font-size: 0.75rem; border-top: 1px solid #D8E3E1; margin-top: 2rem; padding-top: 0.6rem; }}
</style>""", unsafe_allow_html=True)


def mise_en_forme(fig, hauteur=380):
    fig.update_layout(height=hauteur, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      legend_title_text="", font=dict(family="Poppins, sans-serif", color=ENCRE), title_font=dict(color=SARCELLE, size=15),
                      colorway=COULEURS)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E6ECEA")
    return fig


def carte_kpi(colonne, libelle, valeur, effectif, couleur=SARCELLE):
    colonne.markdown(f"""<div class="carte-kpi" style="border-top-color:{couleur}">
<div class="valeur" style="color:{couleur}">{valeur}</div>
<div class="libelle">{libelle}</div>
<div class="effectif">{effectif}</div></div>""", unsafe_allow_html=True)


def constats(lignes):
    texte = "".join(f"<p>{ligne}</p>" for ligne in lignes)
    st.markdown(f"""<div class="constats"><div class="titre">Constats sur toute la période, sans filtre</div>{texte}</div>""", unsafe_allow_html=True)


def nombre(valeur, decimales=1, unite=""):
    if valeur is None or pd.isna(valeur):
        return "n.d."
    texte = f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")
    return texte + unite


def definitions(texte):
    with st.expander("Définitions et limites"):
        st.markdown(texte)


tables = donnees()
tous_les_mois = tables["calendrier"]["mois"].tolist()

# filtres communs à toutes les vues
st.sidebar.markdown(f"<div style='color:{OR};font-weight:700;font-size:0.8rem;letter-spacing:0.06em'>TOGO AI LAB</div>"
                    f"<div style='color:{SARCELLE};font-weight:700;font-size:1.2rem'>Services publics numériques</div>", unsafe_allow_html=True)
vue = st.sidebar.radio("Vue", ["Vue exécutive", "Adoption et transactions", "Qualité de service", "Expérience et territoires", "Campagnes de sensibilisation"])
st.sidebar.divider()
debut, fin = st.sidebar.select_slider("Période", options=tous_les_mois, value=(tous_les_mois[0], tous_les_mois[-1]))
mois = tous_les_mois[tous_les_mois.index(debut): tous_les_mois.index(fin) + 1]
regions = st.sidebar.multiselect("Région", sorted(tables["transactions"]["region"].unique()), placeholder="Toutes")
services = st.sidebar.multiselect("Service", sorted(tables["services"]["nom_service"]), placeholder="Tous")
canaux = st.sidebar.multiselect("Canal de soumission", sorted(tables["transactions"]["canal"].unique()), placeholder="Tous")
st.sidebar.caption("Décembre 2026 est incomplet. Il compte dans les totaux mais pas dans les courbes mensuelles.")

f = filtrer(tables, mois, regions, services, canaux)
transactions = f["transactions"]
tickets = f["tickets"]
enquete = f["enquete"]
campagnes = f["campagnes"]
communes = f["communes"]

st.markdown(f"""<div class="bandeau"><div class="surtitre">Togo AI Lab · Services publics numériques</div>
<h1>{vue}</h1><div class="periode">Période {debut} à {fin} · données fictives, à ne pas présenter comme des statistiques officielles</div></div>""", unsafe_allow_html=True)

if len(transactions) == 0:
    st.warning("Aucune transaction ne correspond aux filtres choisis.")
    st.stop()


# ---------------- Vue exécutive ----------------
if vue == "Vue exécutive":
    valeurs = kpi(f)
    unites = {
        "Part des canaux numériques": (" %", 1, "transactions"),
        "Transactions pour 100 000 habitants": ("", 1, "transactions"),
        "Taux d'aboutissement": (" %", 1, "transactions"),
        "Respect du délai cible": (" %", 1, "transactions terminées avec délai"),
        "Tickets pour 100 transactions": ("", 1, "tickets"),
        "Délai médian de résolution": (" jours", 0, "tickets clôturés"),
        "Taux de satisfaction": (" %", 1, "réponses valides"),
        "Taux de conversion des campagnes": (" %", 1, "campagnes"),
    }
    colonnes = st.columns(4) + st.columns(4)
    for i, (colonne, (nom, (valeur, n))) in enumerate(zip(colonnes, valeurs.items())):
        unite, decimales, base = unites[nom]
        carte_kpi(colonne, nom, nombre(valeur, decimales, unite), f"n = {nombre(n, 0)} {base}", COULEURS[i % 4])

    constats([
        "Huit démarches sur dix passent par un canal numérique, mais cette part ne progresse pas entre 2025 et 2026.",
        "Seules 38 % des démarches terminées respectent leur délai cible. Le délai réel est d'environ quatre jours pour tous les services, ce sont les cibles à un jour qui sont hors d'atteinte.",
        "Un ticket critique attend vingt jours, autant qu'un ticket de priorité faible.",
        "Moins d'un usager sur deux est satisfait. La région Maritime est la seule nettement au-dessus de la moyenne.",
    ])

    par_mois = transactions[transactions["mois_complet"]].groupby("mois").size().reset_index(name="transactions")
    fig = px.line(par_mois, x="mois", y="transactions", markers=True, color_discrete_sequence=[SARCELLE],
                  title=f"Transactions par mois, mois complets, n = {nombre(par_mois['transactions'].sum(), 0)}")
    fig.update_yaxes(rangemode="tozero")
    st.plotly_chart(mise_en_forme(fig), width="stretch")

    # alertes, un groupe est signalé si tout son intervalle de confiance est hors du taux global
    st.subheader("Alertes")
    alertes = []
    controles = [
        (transactions, "structure_id", "est_terminee", "Aboutissement", "Structure"),
        (transactions, "structure_id", "est_rejetee", "Rejet", "Structure"),
        (transactions, "nom_service", "est_abandonnee", "Abandon", "Service"),
        (transactions, "nom_service", "est_terminee", "Aboutissement", "Service"),
        (enquete, "region", "est_satisfait", "Satisfaction", "Région"),
    ]
    for df, groupe, colonne, indicateur, niveau in controles:
        resultat, taux_global = taux_par(df, groupe, colonne)
        for _, ligne in resultat[resultat["ecart"] != ""].iterrows():
            alertes.append({
                "Niveau": niveau,
                "Groupe": ligne[groupe],
                "Indicateur": indicateur,
                "Taux": nombre(ligne["taux"], 1, " %"),
                "Intervalle à 95 %": f"{nombre(ligne['ic_bas'])} à {nombre(ligne['ic_haut'], 1, ' %')}",
                "Taux global": nombre(taux_global, 1, " %"),
                "Écart": ligne["ecart"],
                "n": int(ligne["n"]),
            })
    if alertes:
        st.dataframe(pd.DataFrame(alertes), hide_index=True, width="stretch")
    else:
        st.info("Aucun groupe nettement hors norme avec les filtres choisis.")

    definitions("""Les huit indicateurs sont ceux de docs/fiches_kpi.md. Chaque taux est le rapport de deux sommes, jamais une moyenne de taux.
Une alerte est levée quand tout l'intervalle de confiance de Wilson à 95 % d'un groupe est au-dessus ou en dessous du taux global. Les groupes de moins de 30 cas ne sont pas signalés. Une alerte invite à regarder de plus près, elle ne prouve pas une cause.
Les filtres de service et de canal ne s'appliquent pas aux campagnes, qui n'ont ni l'un ni l'autre. Le filtre de canal ne s'applique qu'aux transactions.
Le nombre de transactions par commune ne suit pas la population, le taux pour 100 000 habitants reflète donc surtout la taille de la population.""")


# ---------------- Adoption et transactions ----------------
elif vue == "Adoption et transactions":
    gauche, droite = st.columns(2)

    par_mois = transactions[transactions["mois_complet"]].groupby("mois").size().reset_index(name="transactions")
    fig = px.bar(par_mois, x="mois", y="transactions", color_discrete_sequence=[SARCELLE],
                 title=f"Transactions par mois, mois complets, n = {nombre(par_mois['transactions'].sum(), 0)}")
    gauche.plotly_chart(mise_en_forme(fig), width="stretch")

    # le dernier trimestre 2026 est incomplet, on le retire de la tendance
    complets = transactions[transactions["mois_complet"] & (transactions["trimestre"] != "2026-T4")]
    par_trimestre = complets.groupby("trimestre")["canal_numerique"].agg(["sum", "count"]).reset_index()
    par_trimestre["part"] = 100 * par_trimestre["sum"] / par_trimestre["count"]
    fig = px.line(par_trimestre, x="trimestre", y="part", markers=True, color_discrete_sequence=[SARCELLE],
                  title=f"Part des canaux numériques par trimestre (%), n = {nombre(par_trimestre['count'].sum(), 0)}")
    fig.update_yaxes(range=[0, 100], title="%")
    droite.plotly_chart(mise_en_forme(fig), width="stretch")

    gauche, droite = st.columns(2)
    par_service = transactions.groupby("nom_service").size().reset_index(name="transactions").sort_values("transactions")
    fig = px.bar(par_service, x="transactions", y="nom_service", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Transactions par service, n = {nombre(len(transactions), 0)}")
    fig.update_yaxes(title="")
    gauche.plotly_chart(mise_en_forme(fig, 450), width="stretch")

    statuts = transactions.groupby(["canal", "statut_transaction"]).size().reset_index(name="transactions")
    statuts["part"] = 100 * statuts["transactions"] / statuts.groupby("canal")["transactions"].transform("sum")
    fig = px.bar(statuts, x="canal", y="part", color="statut_transaction", category_orders={"statut_transaction": ORDRE_STATUTS},
                 color_discrete_sequence=COULEURS, title="Statut des transactions par canal (%)")
    fig.update_yaxes(title="%")
    fig.update_xaxes(title="")
    droite.plotly_chart(mise_en_forme(fig, 450), width="stretch")

    population = communes.groupby("region")["population_estimee"].sum()
    par_region = transactions[transactions["region"] != "Non renseigné"].groupby("region").size().to_frame("transactions")
    par_region["pour_100000"] = 100000 * par_region["transactions"] / population.reindex(par_region.index)
    par_region = par_region.reset_index().sort_values("pour_100000")
    fig = px.bar(par_region, x="pour_100000", y="region", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Transactions pour 100 000 habitants par région, n = {nombre(par_region['transactions'].sum(), 0)}")
    fig.update_xaxes(title="transactions pour 100 000 habitants")
    fig.update_yaxes(title="")
    st.plotly_chart(mise_en_forme(fig, 320), width="stretch")

    constats([
        "La part du numérique est stable, 77,5 % en 2025 et 78,5 % en 2026, sans écart réel.",
        "Le Web arrive en tête devant le Mobile. Le guichet assisté garde encore une démarche sur cinq.",
        "L'usage est réparti presque également entre les douze services.",
        "Le nombre de transactions par commune ne suit pas la population, la comparaison entre régions est donc à lire avec prudence.",
    ])

    definitions("""Les canaux numériques sont le Web, le Mobile et l'USSD. Le guichet assisté est le seul canal non numérique.
Les courbes ne gardent que les mois complets, décembre 2026 et le dernier trimestre 2026 en sont retirés.
La commune d'une transaction est celle de l'usager et non celle de la structure. Les transactions sans commune ne sont pas réparties par région.
Le nombre de transactions par commune ne suit pas la population, la comparaison pour 100 000 habitants est donc à lire avec prudence.""")


# ---------------- Qualité de service ----------------
elif vue == "Qualité de service":
    terminees = transactions[transactions["est_terminee"] & transactions["delai_traitement_jours"].notna()]
    delais = terminees.groupby("nom_service").agg(
        cible=("delai_cible_jours", "first"),
        reel=("delai_traitement_jours", "median"),
        n=("transaction_id", "count"),
    ).reset_index().sort_values("cible")

    gauche, droite = st.columns(2)
    fig = go.Figure()
    for _, ligne in delais.iterrows():
        fig.add_trace(go.Scatter(x=[ligne["cible"], ligne["reel"]], y=[ligne["nom_service"]] * 2, mode="lines",
                                 line=dict(color="#cfcfcf", width=3), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=delais["cible"], y=delais["nom_service"], mode="markers", name="délai cible", marker=dict(color=ORANGE, size=11)))
    fig.add_trace(go.Scatter(x=delais["reel"], y=delais["nom_service"], mode="markers", name="délai médian réel", marker=dict(color=SARCELLE, size=11)))
    fig.update_layout(title=f"Délai cible et délai réel par service (jours), n = {nombre(len(terminees), 0)}")
    fig.update_xaxes(title="jours")
    gauche.plotly_chart(mise_en_forme(fig, 450), width="stretch")

    respect, taux_global = taux_par(transactions, "nom_service", "delai_cible_respecte")
    respect = respect.sort_values("taux")
    fig = px.bar(respect, x="taux", y="nom_service", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Respect du délai cible par service (%), global {nombre(taux_global, 1, ' %')}")
    fig.update_xaxes(title="%", range=[0, 100])
    fig.update_yaxes(title="")
    droite.plotly_chart(mise_en_forme(fig, 450), width="stretch")

    structures, taux_global = taux_par(transactions, "structure_id", "est_terminee")
    structures = structures.sort_values("taux")
    structures["couleur"] = structures["ecart"].replace({"en dessous": "nettement en dessous", "au-dessus": "nettement au-dessus", "": "écart non significatif"})
    fig = px.scatter(structures, x="taux", y="structure_id", color="couleur", error_x=structures["ic_haut"] - structures["taux"],
                     error_x_minus=structures["taux"] - structures["ic_bas"],
                     color_discrete_map={"nettement en dessous": ORANGE, "nettement au-dessus": SARCELLE, "écart non significatif": GRIS},
                     title=f"Aboutissement par structure avec intervalle à 95 %, global {nombre(taux_global, 1, ' %')}")
    fig.add_vline(x=taux_global, line_dash="dash", line_color="black")
    fig.update_xaxes(title="% de transactions terminées")
    fig.update_yaxes(title="", tickfont=dict(size=9))
    st.plotly_chart(mise_en_forme(fig, 800), width="stretch")

    gauche, droite = st.columns(2)
    issues = transactions.groupby("nom_service")[["est_rejetee", "est_abandonnee"]].mean().mul(100).reset_index()
    issues = issues.rename(columns={"est_rejetee": "rejet", "est_abandonnee": "abandon"}).melt(id_vars="nom_service", var_name="issue", value_name="taux")
    fig = px.bar(issues, x="taux", y="nom_service", color="issue", barmode="group", orientation="h", color_discrete_sequence=[ORANGE, SARCELLE],
                 title=f"Rejets et abandons par service (%), n = {nombre(len(transactions), 0)}")
    fig.update_xaxes(title="%")
    fig.update_yaxes(title="")
    gauche.plotly_chart(mise_en_forme(fig, 500), width="stretch")

    categories = tickets.groupby("categorie_ticket").size().reset_index(name="tickets").sort_values("tickets")
    fig = px.bar(categories, x="tickets", y="categorie_ticket", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Tickets par catégorie, n = {nombre(len(tickets), 0)}")
    fig.update_yaxes(title="")
    droite.plotly_chart(mise_en_forme(fig, 500), width="stretch")

    clotures = tickets[tickets["est_cloture"] & tickets["priorite"].isin(["Critique", "Haute", "Moyenne", "Faible"])]
    fig = px.box(clotures, x="priorite", y="delai_resolution_jours", points=False, color_discrete_sequence=[SARCELLE],
                 category_orders={"priorite": ["Critique", "Haute", "Moyenne", "Faible"]},
                 title=f"Délai de résolution des tickets par priorité (jours), n = {nombre(len(clotures), 0)}")
    fig.update_xaxes(title="")
    fig.update_yaxes(title="jours")
    st.plotly_chart(mise_en_forme(fig), width="stretch")

    constats([
        "Le délai réel médian est de quatre jours pour onze services sur douze, alors que les cibles vont de un à sept jours.",
        "Les quatre services avec une cible à un jour la respectent dans 13 à 19 % des cas seulement.",
        "Les structures STR014 et STR035 terminent à peine une démarche sur deux, contre 65,6 % en moyenne.",
        "La priorité d'un ticket ne change pas son délai de résolution, environ trois semaines.",
    ])

    definitions("""Le respect du délai cible ne porte que sur les transactions terminées dont le délai est connu. Le délai réel est d'environ quatre jours pour tous les services, l'écart vient donc surtout de la cible.
Le motif d'un rejet et l'étape d'un abandon ne sont pas connus.
Le délai de résolution est recalculé à partir des dates d'ouverture et de clôture, car la colonne d'origine notée en heures contient des jours. Les tickets en attente n'ont pas de date de clôture et sont exclus. La priorité Urgente, avec 4 tickets, n'est pas affichée.
Un ticket n'est relié à aucune transaction. Le filtre de canal ne s'applique pas aux tickets.""")


# ---------------- Expérience et territoires ----------------
elif vue == "Expérience et territoires":
    gauche, droite = st.columns(2)
    for colonne, groupe, titre in [(gauche, "region", "région"), (droite, "tranche_age", "tranche d'âge")]:
        resultat, taux_global = taux_par(enquete, groupe, "est_satisfait")
        resultat = resultat[resultat[groupe] != "Non renseigné"].sort_values("taux")
        fig = px.scatter(resultat, x="taux", y=groupe, error_x=resultat["ic_haut"] - resultat["taux"],
                         error_x_minus=resultat["taux"] - resultat["ic_bas"], color_discrete_sequence=[SARCELLE],
                         title=f"Satisfaction par {titre} avec intervalle à 95 %, n = {nombre(resultat['n'].sum(), 0)}")
        fig.add_vline(x=taux_global, line_dash="dash", line_color="black")
        fig.update_traces(marker=dict(size=11))
        fig.update_xaxes(title="% de satisfaits (note 4 ou 5)")
        fig.update_yaxes(title="")
        colonne.plotly_chart(mise_en_forme(fig), width="stretch")

    resultat, taux_global = taux_par(enquete, "nom_service", "est_satisfait")
    resultat = resultat.sort_values("taux")
    fig = px.scatter(resultat, x="taux", y="nom_service", error_x=resultat["ic_haut"] - resultat["taux"],
                     error_x_minus=resultat["taux"] - resultat["ic_bas"], color_discrete_sequence=[SARCELLE],
                     title=f"Satisfaction par service avec intervalle à 95 %, n = {nombre(resultat['n'].sum(), 0)}")
    fig.add_vline(x=taux_global, line_dash="dash", line_color="black")
    fig.update_traces(marker=dict(size=11))
    fig.update_xaxes(title="% de satisfaits (note 4 ou 5)")
    fig.update_yaxes(title="")
    st.plotly_chart(mise_en_forme(fig, 450), width="stretch")

    # une ligne par commune pour comparer connectivité et assistance
    par_commune = communes.set_index("commune_id")[["commune", "region", "indice_accessibilite_numerique", "population_estimee"]].copy()
    par_commune["transactions"] = transactions.groupby("commune_id").size()
    par_commune["tickets"] = tickets.groupby("commune_id").size()
    par_commune = par_commune.fillna({"transactions": 0, "tickets": 0})
    par_commune = par_commune[par_commune["transactions"] > 0]
    par_commune["tickets_pour_100"] = 100 * par_commune["tickets"] / par_commune["transactions"]
    fig = px.scatter(par_commune.reset_index(), x="indice_accessibilite_numerique", y="tickets_pour_100", hover_name="commune",
                     color="region", color_discrete_sequence=COULEURS,
                     title=f"Connectivité et tickets pour 100 transactions, {len(par_commune)} communes")
    fig.update_xaxes(title="indice d'accessibilité numérique")
    fig.update_yaxes(title="tickets pour 100 transactions")
    st.plotly_chart(mise_en_forme(fig, 420), width="stretch")

    # tableau récapitulatif, chaque taux recalculé à partir des sommes de la région
    lignes = []
    for region, groupe in transactions[transactions["region"] != "Non renseigné"].groupby("region"):
        tickets_region = tickets[tickets["region"] == region]
        enquete_region = enquete[enquete["region"] == region]
        notes = enquete_region["est_satisfait"].notna().sum()
        lignes.append({
            "Région": region,
            "Transactions": len(groupe),
            "Part numérique": nombre(rapport(groupe["canal_numerique"].sum(), len(groupe)), 1, " %"),
            "Aboutissement": nombre(rapport(groupe["est_terminee"].sum(), len(groupe)), 1, " %"),
            "Tickets pour 100": nombre(rapport(len(tickets_region), len(groupe))),
            "Satisfaction": nombre(rapport((enquete_region["est_satisfait"] == True).sum(), notes), 1, " %"),
            "Réponses": notes,
        })
    st.subheader("Synthèse par région")
    st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch")

    constats([
        "43 % des répondants sont satisfaits. La région Maritime atteint 54 %, les autres restent entre 38 et 43 %.",
        "Les services et les tranches d'âge ne montrent pas de différence réelle.",
        "La facilité d'utilisation est le facteur le plus lié à la satisfaction.",
        "La connectivité n'est pas liée à l'usage, mais les communes mieux connectées ont un peu moins de tickets.",
    ])

    definitions("""Un usager est satisfait quand il donne 4 ou 5 sur 5. Les notes hors de l'échelle 1 à 5 sont exclues.
L'enquête n'est pas un tirage au hasard et ne peut pas être reliée aux transactions. Avec environ 12 réponses par commune, la satisfaction se lit par région, service ou âge, pas par commune.
La connectivité a été mesurée une seule fois par commune, en 2024, 2025 ou 2026. Le lien avec les tickets est une association faible, pas une cause.
Le filtre de canal ne s'applique qu'aux transactions.""")


# ---------------- Campagnes de sensibilisation ----------------
elif vue == "Campagnes de sensibilisation":
    if services or canaux:
        st.info("Les campagnes n'ont ni service ni canal de soumission. Les filtres de service et de canal ne s'appliquent pas à cette vue.")
    valides = campagnes_valides(campagnes)
    exclues = len(campagnes) - len(valides)

    colonnes = st.columns(4)
    carte_kpi(colonnes[0], "Campagnes valides", nombre(len(valides), 0), f"{exclues} exclue(s)", SARCELLE)
    carte_kpi(colonnes[1], "Personnes touchées", nombre(valides["personnes_touchees"].sum(), 0), "somme des campagnes valides", OR)
    carte_kpi(colonnes[2], "Conversion", nombre(rapport(valides["clics_ou_inscriptions"].sum(), valides["personnes_touchees"].sum()), 1, " %"), "clics ou inscriptions / personnes touchées", TURQUOISE)
    carte_kpi(colonnes[3], "Coût par inscription", nombre(rapport(valides["budget_fcfa"].sum(), valides["clics_ou_inscriptions"].sum(), 1), 0, " FCFA"), "budget / clics ou inscriptions", ORANGE)

    for groupe, titre in [("canal_diffusion", "canal de diffusion"), ("theme", "thème")]:
        resultat = valides.groupby(groupe)[["budget_fcfa", "personnes_touchees", "clics_ou_inscriptions"]].sum()
        resultat["campagnes"] = valides.groupby(groupe).size()
        resultat["conversion"] = 100 * resultat["clics_ou_inscriptions"] / resultat["personnes_touchees"]
        resultat["cout"] = resultat["budget_fcfa"] / resultat["clics_ou_inscriptions"]
        resultat = resultat.reset_index()

        gauche, milieu, droite = st.columns(3)
        fig = px.bar(resultat.sort_values("personnes_touchees"), x="personnes_touchees", y=groupe, orientation="h",
                     color_discrete_sequence=[SARCELLE], title=f"Personnes touchées par {titre}")
        fig.update_yaxes(title="")
        gauche.plotly_chart(mise_en_forme(fig), width="stretch")
        fig = px.bar(resultat.sort_values("conversion"), x="conversion", y=groupe, orientation="h",
                     color_discrete_sequence=[SARCELLE], title=f"Conversion par {titre} (%)")
        fig.update_yaxes(title="")
        fig.update_xaxes(title="%")
        milieu.plotly_chart(mise_en_forme(fig), width="stretch")
        fig = px.bar(resultat.sort_values("cout"), x="cout", y=groupe, orientation="h",
                     color_discrete_sequence=[ORANGE], title=f"Coût par inscription par {titre} (FCFA)")
        fig.update_yaxes(title="")
        fig.update_xaxes(title="FCFA")
        droite.plotly_chart(mise_en_forme(fig), width="stretch")

    if exclues:
        st.caption(f"{exclues} campagne(s) exclue(s) faute de budget ou de nombre de personnes touchées valide.")
        st.dataframe(campagnes[~campagnes.index.isin(valides.index)][["campagne_id", "date_debut", "region", "canal_diffusion", "theme", "budget_fcfa", "personnes_touchees"]],
                     hide_index=True, width="stretch")

    constats([
        "Les campagnes convertissent 8,3 % des personnes touchées.",
        "Le thème Accompagnement usagers convertit le mieux, 11,1 %, et le paiement en ligne le moins, 6,6 %.",
        "La radio est le canal le plus cher, environ 3 400 FCFA par inscription contre 2 300 FCFA pour le SMS, le terrain et la télévision.",
        "La hausse des transactions après une campagne n'est pas significative, on ne peut pas conclure à un effet.",
    ])

    definitions("""La conversion est la somme des clics ou inscriptions divisée par la somme des personnes touchées. Le coût par inscription est la somme des budgets divisée par la somme des clics ou inscriptions. Ce ne sont pas des moyennes de taux par campagne.
Les campagnes sans budget ou avec un nombre de personnes touchées invalide sont exclues des deux côtés du calcul.
La colonne de conversion mélange clics et inscriptions. Une conversion ne prouve pas que la campagne a fait augmenter l'usage, faute de groupe de comparaison.""")

st.markdown("""<div class="pied">Togo AI Lab · Test Data Analyst 2026 · réalisé par NEKE Manuella Yayra Adjogan · données fictives, janvier 2025 à décembre 2026</div>""", unsafe_allow_html=True)
