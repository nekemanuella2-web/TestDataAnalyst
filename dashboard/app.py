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
VUES = ["Vue exécutive", "Adoption et transactions", "Qualité de service", "Expérience et territoires",
        "Campagnes de sensibilisation", "Recommandations", "Méthodologie"]

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');
html, body, [class*="css"], div[data-testid="stMarkdownContainer"] {{ font-family: 'Poppins', sans-serif; }}
.block-container {{ padding: 1rem 2.25rem 3rem; max-width: 100%; }}
header[data-testid="stHeader"] {{ background: transparent; height: 0; }}
div[data-testid="stToolbar"], div[data-testid="stDecoration"] {{ display: none; }}
div[data-testid="stSidebarCollapsedControl"], button[data-testid="stExpandSidebarButton"] {{ visibility: visible; z-index: 1000; }}
.bandeau {{ background: {SARCELLE}; border-bottom: 4px solid {OR}; border-radius: 10px; padding: 1.1rem 1.6rem; margin-bottom: 0.8rem; }}
.bandeau .surtitre {{ color: {OR}; font-size: 0.8rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }}
.bandeau h1 {{ color: white; font-size: 1.8rem; font-weight: 700; margin: 0.2rem 0; padding: 0; }}
.bandeau .periode {{ color: #D8E3E1; font-size: 0.85rem; }}
div[data-testid="stButtonGroup"] button {{ border-radius: 8px !important; }}
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {{ background: {SARCELLE} !important; color: white !important; }}
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] p {{ color: white !important; }}
.position {{ color: #5D726E; font-size: 0.8rem; font-style: italic; margin: 0.2rem 0 1rem; }}
.position strong {{ color: {SARCELLE}; font-style: normal; }}
.carte-kpi {{ background: white; border: 1px solid #D8E3E1; border-top: 4px solid {SARCELLE}; border-radius: 10px; padding: 0.8rem 1rem; margin-bottom: 0.8rem; min-height: 120px; }}
.carte-kpi .valeur {{ font-size: 1.7rem; font-weight: 700; }}
.carte-kpi .libelle {{ color: {ENCRE}; font-size: 0.85rem; font-weight: 600; }}
.carte-kpi .effectif {{ color: #5D726E; font-size: 0.75rem; }}
.encart {{ border-radius: 8px; padding: 0.6rem 1rem; margin: -0.3rem 0 1.2rem; font-size: 0.88rem; color: {ENCRE}; }}
.encart.constat {{ background: #E0EFEA; border-left: 4px solid {SARCELLE}; }}
.encart.precision {{ background: #FFF6DB; border-left: 4px solid {OR}; }}
.encart.vigilance {{ background: #FBE7DE; border-left: 4px solid {ORANGE}; }}
.source {{ color: #5D726E; font-size: 0.78rem; border-top: 1px solid #D8E3E1; margin-top: 1.5rem; padding-top: 0.5rem; }}
.priorite {{ background: white; border: 1px solid #D8E3E1; border-left: 6px solid {SARCELLE}; border-radius: 10px; padding: 0.9rem 1.2rem; margin-bottom: 0.8rem; }}
.priorite .badge {{ display: inline-block; color: white; font-size: 0.75rem; font-weight: 700; border-radius: 6px; padding: 0.15rem 0.6rem; margin-right: 0.6rem; }}
.priorite .titre {{ color: {SARCELLE}; font-weight: 700; font-size: 1.05rem; }}
.priorite .pilote {{ color: #5D726E; font-size: 0.8rem; font-weight: 600; margin: 0.2rem 0 0.4rem; }}
.priorite p {{ color: {ENCRE}; font-size: 0.88rem; margin: 0.2rem 0; }}
.pied {{ color: #5D726E; font-size: 0.75rem; border-top: 1px solid #D8E3E1; margin-top: 2rem; padding-top: 0.6rem; }}
</style>""", unsafe_allow_html=True)


@st.cache_data
def donnees():
    return charger()


def mise_en_forme(fig, hauteur=380):
    fig.update_layout(height=hauteur, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      legend_title_text="", font=dict(family="Poppins, sans-serif", color=ENCRE), title_font=dict(color=SARCELLE, size=15),
                      colorway=COULEURS)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E6ECEA")
    return fig


def nombre(valeur, decimales=1, unite=""):
    if valeur is None or pd.isna(valeur):
        return "n.d."
    texte = f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")
    return texte + unite


def carte_kpi(colonne, libelle, valeur, effectif, couleur=SARCELLE):
    colonne.markdown(f"""<div class="carte-kpi" style="border-top-color:{couleur}">
<div class="valeur" style="color:{couleur}">{valeur}</div>
<div class="libelle">{libelle}</div>
<div class="effectif">{effectif}</div></div>""", unsafe_allow_html=True)


# encarts placés sous les graphiques
def constat(texte, zone=st):
    zone.markdown(f'<div class="encart constat"><strong>Constat.</strong> {texte}</div>', unsafe_allow_html=True)


def precision(texte, zone=st):
    zone.markdown(f'<div class="encart precision"><strong>Précision méthodologique.</strong> {texte}</div>', unsafe_allow_html=True)


def vigilance(texte, zone=st):
    zone.markdown(f'<div class="encart vigilance"><strong>Vigilance.</strong> {texte}</div>', unsafe_allow_html=True)


def source(texte):
    st.markdown(f'<div class="source"><strong>Source.</strong> {texte}</div>', unsafe_allow_html=True)


def telecharger(df, nom, libelle, zone=st):
    # UTF-8 avec BOM et points-virgules pour une ouverture directe dans Excel
    zone.download_button(libelle, df.to_csv(sep=";", index=False).encode("utf-8-sig"), file_name=nom, mime="text/csv", icon=":material/download:")


def graphique(fig, hauteur=380, zone=st):
    zone.plotly_chart(mise_en_forme(fig, hauteur), width="stretch")


tables = donnees()
tous_les_mois = tables["calendrier"]["mois"].tolist()

# ---------------- filtres ----------------
st.sidebar.markdown(f"<div style='color:{OR};font-weight:700;font-size:0.8rem;letter-spacing:0.06em'>TOGO AI LAB</div>"
                    f"<div style='color:{SARCELLE};font-weight:700;font-size:1.2rem'>Services publics numériques</div>", unsafe_allow_html=True)
st.sidebar.divider()
# changer ce numéro donne de nouvelles clés aux filtres, qui reviennent alors à leur valeur par défaut
version = st.session_state.get("version_filtres", 0)
debut, fin = st.sidebar.select_slider("Période", options=tous_les_mois, value=(tous_les_mois[0], tous_les_mois[-1]), key=f"periode_{version}")
mois = tous_les_mois[tous_les_mois.index(debut): tous_les_mois.index(fin) + 1]
regions = st.sidebar.multiselect("Région", sorted(tables["transactions"]["region"].unique()), placeholder="Toutes", key=f"regions_{version}")
services = st.sidebar.multiselect("Service", sorted(tables["services"]["nom_service"]), placeholder="Tous", key=f"services_{version}")
canaux = st.sidebar.multiselect("Canal de soumission", sorted(tables["transactions"]["canal"].unique()), placeholder="Tous", key=f"canaux_{version}")
if st.sidebar.button("Réinitialiser les filtres", icon=":material/refresh:", width="stretch"):
    st.session_state["version_filtres"] = version + 1
    st.rerun()
st.sidebar.caption("Décembre 2026 est incomplet. Il compte dans les totaux mais pas dans les courbes mensuelles.")

f = filtrer(tables, mois, regions, services, canaux)
transactions = f["transactions"]
tickets = f["tickets"]
enquete = f["enquete"]
campagnes = f["campagnes"]
communes = f["communes"]


# ---------------- navigation ----------------
def changer_vue(pas):
    actuelle = st.session_state.get("vue_active", 0)
    if not isinstance(actuelle, int):
        actuelle = 0
    st.session_state["vue_active"] = min(max(actuelle + pas, 0), len(VUES) - 1)


if "vue_active" not in st.session_state:
    st.session_state["vue_active"] = 0
choix = st.session_state["vue_active"] if isinstance(st.session_state["vue_active"], int) else 0

st.markdown(f"""<div class="bandeau"><div class="surtitre">Togo AI Lab · Services publics numériques</div>
<h1>{VUES[choix]}</h1><div class="periode">Période {debut} à {fin} · données fictives, à ne pas présenter comme des statistiques officielles</div></div>""", unsafe_allow_html=True)

gauche, milieu, droite = st.columns([0.5, 20, 0.5])
gauche.button("◀", key="vue_precedente", on_click=changer_vue, args=(-1,), help="Vue précédente", width="stretch")
# seule la vue choisie est calculée, ce qui garde l'application rapide
choix = milieu.segmented_control("Vue", options=list(range(len(VUES))), format_func=lambda i: VUES[i],
                                 key="vue_active", label_visibility="collapsed")
droite.button("▶", key="vue_suivante", on_click=changer_vue, args=(1,), help="Vue suivante", width="stretch")
choix = choix if isinstance(choix, int) else 0
vue = VUES[choix]
st.markdown(f'<div class="position">{vue} · vue <strong>{choix + 1}</strong> / {len(VUES)}</div>', unsafe_allow_html=True)

if len(transactions) == 0 and vue not in ["Recommandations", "Méthodologie"]:
    st.warning("Aucune transaction ne correspond aux filtres choisis.")
    st.stop()


# ---------------- 1. vue exécutive ----------------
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
    respect = valeurs["Respect du délai cible"][0]
    constat(f"{nombre(valeurs['Part des canaux numériques'][0], 0)} % des démarches passent par un canal numérique, mais seules "
            f"{nombre(respect, 0)} % des démarches terminées respectent leur délai cible et {nombre(valeurs['Taux de satisfaction'][0], 0)} % des usagers sont satisfaits.")

    par_mois = transactions[transactions["mois_complet"]].groupby("mois").size().reset_index(name="transactions")
    fig = px.line(par_mois, x="mois", y="transactions", markers=True, color_discrete_sequence=[SARCELLE],
                  title=f"Transactions par mois, mois complets, n = {nombre(par_mois['transactions'].sum(), 0)}")
    fig.update_yaxes(rangemode="tozero")
    graphique(fig)
    if len(par_mois):
        constat(f"En moyenne {nombre(par_mois['transactions'].mean(), 0)} transactions par mois, entre {par_mois['transactions'].min()} et "
                f"{par_mois['transactions'].max()}. Le volume ne montre pas de tendance nette.")

    # un groupe est signalé si tout son intervalle de confiance est hors du taux global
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
        alertes = pd.DataFrame(alertes)
        st.dataframe(alertes, hide_index=True, width="stretch")
        vigilance(f"{len(alertes)} groupe(s) nettement hors norme avec les filtres choisis. Une alerte invite à regarder de plus près, elle ne prouve pas une cause.")
        telecharger(alertes, "alertes.csv", "Télécharger les alertes")
    else:
        st.info("Aucun groupe nettement hors norme avec les filtres choisis.")
    precision("Une alerte est levée quand tout l'intervalle de confiance de Wilson à 95 % d'un groupe est au-dessus ou en dessous du taux global. "
              "Les groupes de moins de 30 cas ne sont pas signalés. Les filtres de service et de canal ne s'appliquent pas aux campagnes.")
    source("transactions, tickets, enquête et campagnes nettoyés (data/processed), formules de docs/fiches_kpi.md.")


# ---------------- 2. adoption et transactions ----------------
elif vue == "Adoption et transactions":
    gauche, droite = st.columns(2)
    par_mois = transactions[transactions["mois_complet"]].groupby("mois").size().reset_index(name="transactions")
    fig = px.bar(par_mois, x="mois", y="transactions", color_discrete_sequence=[SARCELLE],
                 title=f"Transactions par mois, mois complets, n = {nombre(par_mois['transactions'].sum(), 0)}")
    graphique(fig, zone=gauche)
    if len(par_mois):
        pic = par_mois.loc[par_mois["transactions"].idxmax()]
        constat(f"Le mois le plus chargé est {pic['mois']} avec {pic['transactions']} transactions, pour une moyenne de {nombre(par_mois['transactions'].mean(), 0)}.", gauche)

    # le dernier trimestre 2026 est incomplet, on le retire de la tendance
    complets = transactions[transactions["mois_complet"] & (transactions["trimestre"] != "2026-T4")]
    par_trimestre = complets.groupby("trimestre")["canal_numerique"].agg(["sum", "count"]).reset_index()
    par_trimestre["part"] = 100 * par_trimestre["sum"] / par_trimestre["count"]
    fig = px.line(par_trimestre, x="trimestre", y="part", markers=True, color_discrete_sequence=[SARCELLE],
                  title=f"Part des canaux numériques par trimestre (%), n = {nombre(par_trimestre['count'].sum(), 0)}")
    fig.update_yaxes(range=[0, 100], title="%")
    graphique(fig, zone=droite)
    if len(par_trimestre) > 1:
        premier, dernier = par_trimestre.iloc[0], par_trimestre.iloc[-1]
        constat(f"La part du numérique passe de {nombre(premier['part'], 1, ' %')} en {premier['trimestre']} à {nombre(dernier['part'], 1, ' %')} "
                f"en {dernier['trimestre']}. Sur toute la période, l'écart entre 2025 et 2026 n'est pas significatif.", droite)

    gauche, droite = st.columns(2)
    par_service = transactions.groupby("nom_service").size().reset_index(name="transactions").sort_values("transactions")
    fig = px.bar(par_service, x="transactions", y="nom_service", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Transactions par service, n = {nombre(len(transactions), 0)}")
    fig.update_yaxes(title="")
    graphique(fig, 450, gauche)
    constat(f"{par_service.iloc[-1]['nom_service']} est le service le plus utilisé ({par_service.iloc[-1]['transactions']} transactions), "
            f"{par_service.iloc[0]['nom_service']} le moins utilisé ({par_service.iloc[0]['transactions']}).", gauche)

    statuts = transactions.groupby(["canal", "statut_transaction"]).size().reset_index(name="transactions")
    statuts["part"] = 100 * statuts["transactions"] / statuts.groupby("canal")["transactions"].transform("sum")
    fig = px.bar(statuts, x="canal", y="part", color="statut_transaction", category_orders={"statut_transaction": ORDRE_STATUTS},
                 color_discrete_sequence=COULEURS, title="Statut des transactions par canal (%)")
    fig.update_yaxes(title="%")
    fig.update_xaxes(title="")
    graphique(fig, 450, droite)
    terminees = statuts[statuts["statut_transaction"] == "Terminée"]
    if len(terminees):
        constat(f"La part de démarches terminées va de {nombre(terminees['part'].min(), 1, ' %')} à {nombre(terminees['part'].max(), 1, ' %')} "
                "selon le canal. Le canal ne change presque pas l'issue d'une démarche.", droite)

    population = communes.groupby("region")["population_estimee"].sum()
    par_region = transactions[transactions["region"] != "Non renseigné"].groupby("region").size().to_frame("transactions")
    par_region["pour_100000"] = 100000 * par_region["transactions"] / population.reindex(par_region.index)
    par_region = par_region.reset_index().sort_values("pour_100000")
    fig = px.bar(par_region, x="pour_100000", y="region", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Transactions pour 100 000 habitants par région, n = {nombre(par_region['transactions'].sum(), 0)}")
    fig.update_xaxes(title="transactions pour 100 000 habitants")
    fig.update_yaxes(title="")
    graphique(fig, 320)
    precision("Le nombre de transactions par commune ne suit pas la population (corrélation proche de zéro). "
              "Le taux pour 100 000 habitants reflète donc surtout la taille de la population et se lit avec prudence.")
    telecharger(transactions.drop(columns=["nom_service"]), "transactions_filtrees.csv", "Télécharger les transactions filtrées")
    source("transactions_usagers, référentiel territorial pour la population. La commune d'une transaction est celle de l'usager.")


# ---------------- 3. qualité de service ----------------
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
    graphique(fig, 450, gauche)
    if len(delais):
        depasses = (delais["reel"] > delais["cible"]).sum()
        constat(f"Le délai médian réel est de {nombre(terminees['delai_traitement_jours'].median(), 0)} jours. "
                f"Il dépasse la cible pour {depasses} service(s) sur {len(delais)}, surtout ceux qui promettent un jour.", gauche)

    respect, taux_global = taux_par(transactions, "nom_service", "delai_cible_respecte")
    respect = respect.sort_values("taux")
    fig = px.bar(respect, x="taux", y="nom_service", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Respect du délai cible par service (%), global {nombre(taux_global, 1, ' %')}")
    fig.update_xaxes(title="%", range=[0, 100])
    fig.update_yaxes(title="")
    graphique(fig, 450, droite)
    if len(respect):
        constat(f"Le respect va de {nombre(respect.iloc[0]['taux'], 1, ' %')} pour {respect.iloc[0]['nom_service']} à "
                f"{nombre(respect.iloc[-1]['taux'], 1, ' %')} pour {respect.iloc[-1]['nom_service']}. L'écart suit la cible plus que le service.", droite)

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
    graphique(fig, 800)
    faibles = structures[structures["ecart"] == "en dessous"]
    if len(faibles):
        vigilance(f"{', '.join(faibles['structure_id'])} termine(nt) nettement moins de démarches que la moyenne "
                  f"({', '.join(nombre(t, 1, ' %') for t in faibles['taux'])} contre {nombre(taux_global, 1, ' %')}).")
    else:
        constat("Aucune structure n'est nettement en dessous de la moyenne avec les filtres choisis.")

    gauche, droite = st.columns(2)
    issues = transactions.groupby("nom_service")[["est_rejetee", "est_abandonnee"]].mean().mul(100).reset_index()
    issues = issues.rename(columns={"est_rejetee": "rejet", "est_abandonnee": "abandon"})
    pire_abandon = issues.sort_values("abandon").iloc[-1]
    issues = issues.melt(id_vars="nom_service", var_name="issue", value_name="taux")
    fig = px.bar(issues, x="taux", y="nom_service", color="issue", barmode="group", orientation="h", color_discrete_sequence=[ORANGE, SARCELLE],
                 title=f"Rejets et abandons par service (%), n = {nombre(len(transactions), 0)}")
    fig.update_xaxes(title="%")
    fig.update_yaxes(title="")
    graphique(fig, 500, gauche)
    constat(f"{pire_abandon['nom_service']} a le plus d'abandons, {nombre(pire_abandon['abandon'], 1, ' %')}, "
            f"contre {nombre(100 * transactions['est_abandonnee'].mean(), 1, ' %')} en moyenne.", gauche)

    categories = tickets.groupby("categorie_ticket").size().reset_index(name="tickets").sort_values("tickets")
    fig = px.bar(categories, x="tickets", y="categorie_ticket", orientation="h", color_discrete_sequence=[SARCELLE],
                 title=f"Tickets par catégorie, n = {nombre(len(tickets), 0)}")
    fig.update_yaxes(title="")
    graphique(fig, 500, droite)
    if len(categories):
        constat(f"{categories.iloc[-1]['categorie_ticket']} est la première cause de tickets, avec "
                f"{nombre(100 * categories.iloc[-1]['tickets'] / len(tickets), 0)} % du total. Les catégories restent proches les unes des autres.", droite)

    ordre = ["Critique", "Haute", "Moyenne", "Faible"]
    clotures = tickets[tickets["est_cloture"] & tickets["priorite"].isin(ordre)]
    fig = px.box(clotures, x="priorite", y="delai_resolution_jours", points=False, color_discrete_sequence=[SARCELLE],
                 category_orders={"priorite": ordre},
                 title=f"Délai de résolution des tickets par priorité (jours), n = {nombre(len(clotures), 0)}")
    fig.update_xaxes(title="")
    fig.update_yaxes(title="jours")
    graphique(fig)
    medianes = clotures.groupby("priorite")["delai_resolution_jours"].median()
    if "Critique" in medianes and "Faible" in medianes:
        vigilance(f"Un ticket critique est résolu en {nombre(medianes['Critique'], 0)} jours en médiane, un ticket faible en "
                  f"{nombre(medianes['Faible'], 0)} jours. La priorité n'est pas appliquée en pratique.")
    precision("Le respect du délai cible ne porte que sur les démarches terminées dont le délai est connu. Le délai des tickets est recalculé "
              "à partir des dates, car la colonne notée en heures contient des jours. Les tickets en attente sont exclus. Le filtre de canal ne s'applique pas aux tickets.")
    source("transactions_usagers, catalogue des services pour les délais cibles, tickets_assistance.")


# ---------------- 4. expérience et territoires ----------------
elif vue == "Expérience et territoires":
    gauche, droite = st.columns(2)
    for zone, groupe, titre in [(gauche, "region", "région"), (droite, "tranche_age", "tranche d'âge")]:
        resultat, taux_global = taux_par(enquete, groupe, "est_satisfait")
        resultat = resultat[resultat[groupe] != "Non renseigné"].sort_values("taux")
        fig = px.scatter(resultat, x="taux", y=groupe, error_x=resultat["ic_haut"] - resultat["taux"],
                         error_x_minus=resultat["taux"] - resultat["ic_bas"], color_discrete_sequence=[SARCELLE],
                         title=f"Satisfaction par {titre} avec intervalle à 95 %, n = {nombre(resultat['n'].sum(), 0)}")
        fig.add_vline(x=taux_global, line_dash="dash", line_color="black")
        fig.update_traces(marker=dict(size=11))
        fig.update_xaxes(title="% de satisfaits (note 4 ou 5)")
        fig.update_yaxes(title="")
        graphique(fig, zone=zone)
        if len(resultat):
            hauts = resultat[resultat["ecart"] == "au-dessus"][groupe].tolist()
            texte = f"La satisfaction globale est de {nombre(taux_global, 1, ' %')}. "
            texte += f"{', '.join(hauts)} se détache(nt) nettement au-dessus." if hauts else "Aucun groupe ne se détache nettement."
            constat(texte, zone)

    resultat, taux_global = taux_par(enquete, "nom_service", "est_satisfait")
    resultat = resultat.sort_values("taux")
    fig = px.scatter(resultat, x="taux", y="nom_service", error_x=resultat["ic_haut"] - resultat["taux"],
                     error_x_minus=resultat["taux"] - resultat["ic_bas"], color_discrete_sequence=[SARCELLE],
                     title=f"Satisfaction par service avec intervalle à 95 %, n = {nombre(resultat['n'].sum(), 0)}")
    fig.add_vline(x=taux_global, line_dash="dash", line_color="black")
    fig.update_traces(marker=dict(size=11))
    fig.update_xaxes(title="% de satisfaits (note 4 ou 5)")
    fig.update_yaxes(title="")
    graphique(fig, 450)
    constat("Les intervalles de tous les services se chevauchent. Aucun service n'est nettement plus ou moins apprécié, "
            "et la facilité d'utilisation reste le facteur le plus lié à la satisfaction.")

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
    graphique(fig, 420)
    if len(par_commune) > 5:
        rho = par_commune["indice_accessibilite_numerique"].corr(par_commune["tickets_pour_100"], method="spearman")
        constat(f"La corrélation de Spearman entre l'indice et les tickets est de {nombre(rho, 2)}. "
                "Les communes mieux connectées ont un peu moins de difficultés, sans que la connexion change le niveau d'usage.")

    # chaque taux est recalculé à partir des sommes de la région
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
    synthese = pd.DataFrame(lignes)
    st.subheader("Synthèse par région")
    st.dataframe(synthese, hide_index=True, width="stretch")
    telecharger(synthese, "synthese_regions.csv", "Télécharger la synthèse par région")
    precision("L'enquête n'est pas un tirage au hasard et ne se relie pas aux transactions. Avec environ 12 réponses par commune, la satisfaction "
              "se lit par région, service ou âge. La connectivité a été mesurée une seule fois par commune, en 2024, 2025 ou 2026.")
    source("enquete_satisfaction, couverture_connectivite, tickets_assistance et transactions_usagers.")


# ---------------- 5. campagnes ----------------
elif vue == "Campagnes de sensibilisation":
    if services or canaux:
        st.info("Les campagnes n'ont ni service ni canal de soumission. Les filtres de service et de canal ne s'appliquent pas à cette vue.")
    valides = campagnes_valides(campagnes)
    exclues = len(campagnes) - len(valides)
    if len(valides) == 0:
        st.warning("Aucune campagne valide ne correspond aux filtres choisis.")
        st.stop()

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
        graphique(fig, zone=gauche)
        fig = px.bar(resultat.sort_values("conversion"), x="conversion", y=groupe, orientation="h",
                     color_discrete_sequence=[TURQUOISE], title=f"Conversion par {titre} (%)")
        fig.update_yaxes(title="")
        fig.update_xaxes(title="%")
        graphique(fig, zone=milieu)
        fig = px.bar(resultat.sort_values("cout"), x="cout", y=groupe, orientation="h",
                     color_discrete_sequence=[ORANGE], title=f"Coût par inscription par {titre} (FCFA)")
        fig.update_yaxes(title="")
        fig.update_xaxes(title="FCFA")
        graphique(fig, zone=droite)
        meilleur = resultat.sort_values("conversion").iloc[-1]
        cher = resultat.sort_values("cout").iloc[-1]
        constat(f"Par {titre}, {meilleur[groupe]} convertit le mieux ({nombre(meilleur['conversion'], 1, ' %')}) et "
                f"{cher[groupe]} coûte le plus cher ({nombre(cher['cout'], 0, ' FCFA')} par inscription).")

    if exclues:
        st.caption(f"{exclues} campagne(s) exclue(s) faute de budget ou de nombre de personnes touchées valide.")
        st.dataframe(campagnes[~campagnes.index.isin(valides.index)][["campagne_id", "date_debut", "region", "canal_diffusion", "theme", "budget_fcfa", "personnes_touchees"]],
                     hide_index=True, width="stretch")
    vigilance("Après une campagne, les transactions de la commune augmentent un peu, mais l'écart n'est pas significatif. "
              "On ne peut pas attribuer une hausse d'usage aux campagnes, faute de groupe témoin.")
    precision("La conversion et le coût sont calculés à partir des sommes, pas en moyenne des campagnes. La colonne de conversion mélange clics et inscriptions.")
    source("campagnes_sensibilisation, transactions_usagers pour la comparaison avant et après.")


# ---------------- 6. recommandations ----------------
elif vue == "Recommandations":
    st.markdown("Cinq priorités d'action, classées de la plus urgente à la moins urgente. Elles s'appuient sur les analyses de toute la période, sans filtre, "
                "et restent à valider avec les directions concernées. Les cibles sont des propositions.")
    priorites = [
        ("Revoir les délais cibles", "direction du numérique et responsables de services", SARCELLE,
         "Tous les dossiers sont traités en quatre jours environ, alors que quatre services promettent un jour. Seules 38 % des démarches respectent leur cible.",
         "Fixer des cibles à partir du délai observé et accélérer d'abord les paiements et la prise de rendez-vous.", "60 % des démarches dans le délai"),
        ("Créer une file d'urgence pour l'assistance", "équipe d'assistance", ORANGE,
         "Un ticket critique attend vingt jours, comme un ticket faible, et 16 % des tickets attendent encore.",
         "Traiter à part les tickets critiques et suivre chaque mois leur délai de résolution.", "tickets critiques résolus en 3 jours"),
        ("Appuyer les structures STR014 et STR035", "tutelle des deux structures", TURQUOISE,
         "Elles terminent à peine une démarche sur deux, contre 65,6 % en moyenne, et STR014 rejette plus que les autres.",
         "Analyser leurs rejets et abandons, puis renforcer le personnel et l'organisation.", "65 % de démarches terminées"),
        ("Simplifier les parcours", "équipes en charge des services", OR,
         "La satisfaction n'est que de 43 % et la facilité d'utilisation est le facteur qui lui est le plus lié.",
         "Commencer par la prise de rendez-vous, la plus abandonnée, et par les paiements, en testant les parcours avec des usagers.", "50 % d'usagers satisfaits"),
        ("Réorienter la sensibilisation", "équipe communication", VIOLET,
         "Le thème Accompagnement usagers convertit le mieux et la radio coûte le plus cher. Les communes peu connectées ont plus de tickets.",
         "Privilégier l'accompagnement de proximité dans les communes peu connectées, réduire la radio et prévoir des communes témoins.", "10 % de conversion"),
    ]
    for i, (titre, pilote, couleur, base, action, cible) in enumerate(priorites, 1):
        teinte = ENCRE if couleur == OR else "white"
        st.markdown(f"""<div class="priorite" style="border-left-color:{couleur}">
<span class="badge" style="background:{couleur};color:{teinte}">PRIORITÉ {i}</span><span class="titre">{titre}</span>
<div class="pilote">Pilote · {pilote}</div>
<p><strong>Constat.</strong> {base}</p>
<p><strong>Action.</strong> {action}</p>
<p><strong>Cible proposée.</strong> {cible}</p></div>""", unsafe_allow_html=True)
    precision("Ces recommandations décrivent des associations observées dans des données fictives. Elles ne prouvent pas de lien de cause à effet.")
    source("notebooks/analyses.ipynb, synthèse et priorités.")


# ---------------- 7. méthodologie ----------------
elif vue == "Méthodologie":
    st.subheader("Sources")
    st.markdown("""| Fichier | Lignes après nettoyage | Une ligne correspond à |
|---|---:|---|
| transactions_usagers | 4 200 | une démarche |
| tickets_assistance | 1 450 | un ticket d'assistance |
| enquete_satisfaction | 1 250 | une réponse à l'enquête |
| campagnes_sensibilisation | 90 | une campagne |
| catalogue_services_numeriques | 12 | un service |
| structures_publiques | 50 | une structure |
| referentiel_territorial et couverture_connectivite | 100 | une commune |""")
    st.subheader("Les huit indicateurs")
    st.markdown("""| Indicateur | Formule |
|---|---|
| Part des canaux numériques | transactions Web, Mobile ou USSD / transactions |
| Transactions pour 100 000 habitants | transactions / population estimée × 100 000 |
| Taux d'aboutissement | transactions terminées / transactions |
| Respect du délai cible | terminées dans le délai / terminées dont le délai est connu |
| Tickets pour 100 transactions | tickets / transactions × 100 |
| Délai médian de résolution | médiane des jours entre ouverture et clôture des tickets clôturés |
| Taux de satisfaction | réponses notées 4 ou 5 / réponses avec une note valide |
| Taux de conversion des campagnes | somme des inscriptions / somme des personnes touchées |""")
    precision("Chaque taux est le rapport de deux sommes, jamais une moyenne de taux. Les fiches complètes sont dans docs/fiches_kpi.md.")
    st.subheader("Principales corrections")
    st.markdown("""1. 18 lignes en double retirées des transactions.
2. Libellés harmonisés pour les canaux, statuts, catégories de tickets et réponses de l'enquête.
3. Délais négatifs, notes hors échelle et personnes touchées négatives mis à vide et signalés, sans imputation.
4. Délai des tickets recalculé à partir des dates, car la colonne notée en heures contient des jours.
5. Les 34 étapes sont consignées dans docs/journal_transformations.csv et les fichiers bruts ne sont pas modifiés.""")
    st.subheader("Limites")
    st.markdown("""1. Les données sont fictives et ne sont pas des statistiques officielles.
2. L'identifiant usager n'est pas fiable, l'enquête ne peut pas être reliée aux transactions.
3. La commune d'une transaction est celle de l'usager, pas celle de la structure.
4. La connectivité a été mesurée une seule fois par commune, à des années différentes.
5. Décembre 2026 est incomplet et sort des courbes.
6. Sans groupe témoin, l'effet des campagnes ne peut pas être prouvé.
7. Les liens observés sont des associations et non des causes.""")
    st.subheader("Reproduire les résultats")
    st.code("""python src/nettoyage.py
python src/modele.py
python src/kpi.py
python dashboard/controle.py
streamlit run dashboard/app.py""", language="bash")
    source("README.md, docs/cadrage.md, docs/modele_donnees.md et docs/fiches_kpi.md.")

st.markdown("""<div class="pied">Togo AI Lab · Test Data Analyst 2026 · réalisé par NEKE Manuella Yayra Adjogan · données fictives, janvier 2025 à décembre 2026</div>""", unsafe_allow_html=True)
