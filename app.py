import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Klima- & Berechnungs-Hub", layout="wide")
st.title("🌱 Klima- & Berechnungs-Hub")

if "moor_step" not in st.session_state:
    st.session_state.moor_step = 0


def go_to_start():
    st.session_state.moor_step = 0


def go_back():
    st.session_state.moor_step = max(0, st.session_state.moor_step - 1)


def go_next():
    st.session_state.moor_step = min(2, st.session_state.moor_step + 1)


# ==========================================
# GEMEINSAME UI- & OPTIMIERUNGSHILFEN
# ==========================================
def beste_option_ermitteln(optionen, bewertungs_fn):
    bester_wert = None
    beste_opt = None
    for opt in optionen:
        wert = bewertungs_fn(opt)
        if bester_wert is None or wert > bester_wert:
            bester_wert = wert
            beste_opt = opt
    return beste_opt, bester_wert


def format_radio_option(opt, beste_opt, aktiv):
    if aktiv and opt == beste_opt:
        return f":green[{opt}]"
    return opt


def render_kleinen_gruenen_hinweis(beste_opt, aktiv):
    if aktiv and beste_opt is not None:
        st.markdown(
            f"<div style='color:#15803d; font-size:0.78rem; line-height:1.1; margin-top:-0.65rem; margin-bottom:0.55rem;'>{beste_opt}</div>",
            unsafe_allow_html=True
        )


def opt_selectbox(label, options, key, aktiv, beste_opt=None, index=None, format_func=None, beste_label=None):
    default_idx = 0
    if index is not None:
        default_idx = min(index, max(0, len(options) - 1))
    elif aktiv and beste_opt in options:
        default_idx = options.index(beste_opt)

    kwargs = {"index": default_idx, "key": key}
    if format_func is not None:
        kwargs["format_func"] = format_func

    val = st.selectbox(label, options, **kwargs)
    anzeige = beste_label if beste_label is not None else beste_opt
    render_kleinen_gruenen_hinweis(anzeige, aktiv)
    return val


# ==========================================
# BERECHNUNGSLOGIK TIERHALTUNG (TABELLENWERTE)
# ==========================================
# "Vertragsnaturschutz" ist hier bewusst entfernt, da es separat abgefragt wird
TIERHALTUNG_EINSTIEG_OPTIONEN = [
    "Wasserbüffel",
    "Robustrinder",
    "Wildgatter"
]


def tierhaltung_haltungssysteme_fuer(einstieg_art):
    if einstieg_art == "Wildgatter":
        return ["Vollweidesystem"]
    return ["Teilweidesystem", "Vollweidesystem"]


def berechne_tierhaltung_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    tier_art,
    vermarktung_art,
    haltung_system,
    produktionsziel,
    kaufkosten_gesamt,
    mit_vertragsnaturschutz=True
):
    ta = tier_art or "Wasserbüffel"
    va = vermarktung_art or ta
    hs = haltung_system or "Teilweidesystem"
    pz = produktionsziel or "Fleisch"

    bereitstellung_ha = 547.50

    if va == "Wildgatter" or ta == "Wildgatter":
        hs = "Vollweidesystem"
        tier_kosten_ha = 1532.50 if pz == "Zucht" else 1862.50
        markterloes_ha = 620.00 if pz == "Zucht" else 950.00
        vns_erloes_ha = 450.00 if mit_vertragsnaturschutz else 0.0
    else:
        vns_erloes_ha = (600.00 if hs == "Teilweidesystem" else 450.00) if mit_vertragsnaturschutz else 0.0
        if hs == "Teilweidesystem":
            if ta == "Wasserbüffel":
                tier_kosten_ha = 1551.00 if pz == "Zucht" else 1981.00
                markterloes_ha = 920.00 if pz == "Zucht" else 1450.00
            else:
                tier_kosten_ha = 1466.00 if pz == "Zucht" else 1871.00
                markterloes_ha = 820.00 if pz == "Zucht" else 1320.00
        else:
            if ta == "Wasserbüffel":
                tier_kosten_ha = 1128.00 if pz == "Zucht" else 1507.00
                markterloes_ha = 790.00 if pz == "Zucht" else 1250.00
            else:
                tier_kosten_ha = 1078.00 if pz == "Zucht" else 1437.00
                markterloes_ha = 710.00 if pz == "Zucht" else 1146.50

    erloes_ha = markterloes_ha + vns_erloes_ha
    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = bereitstellung_ha + tier_kosten_ha + kauf_annuitaet_pro_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_pro_ha) * flaechen_groesse

    return {
        "bereitstellung": bereitstellung_ha,
        "tier_kosten": tier_kosten_ha,
        "markterloes_ha": markterloes_ha,
        "vns_erloes_ha": vns_erloes_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt
    }


def max_netto_fuer_tierhaltung_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    einstieg_art=None,
    tier_art=None,
    haltung_system=None,
    produktionsziel=None,
    mit_vertragsnaturschutz=None
):
    einstieg_liste = [einstieg_art] if einstieg_art is not None else TIERHALTUNG_EINSTIEG_OPTIONEN
    vns_liste = [mit_vertragsnaturschutz] if mit_vertragsnaturschutz is not None else [True, False]
    pz_liste = [produktionsziel] if produktionsziel is not None else ["Fleisch", "Zucht"]
    bester_netto = None

    for ea in einstieg_liste:
        ta_kandidaten = ["Wildgatter"] if ea == "Wildgatter" else [ea]
        hs_erlaubt = tierhaltung_haltungssysteme_fuer(ea)
        hs_liste = [haltung_system] if (haltung_system is not None and haltung_system in hs_erlaubt) else hs_erlaubt

        for ta in ta_kandidaten:
            for hs in hs_liste:
                for pz in pz_liste:
                    for vns in vns_liste:
                        netto = berechne_tierhaltung_kosten_und_erloes(
                            flaechen_groesse=flaechen_groesse,
                            bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
                            tier_art=ta,
                            vermarktung_art=ea,
                            haltung_system=hs,
                            produktionsziel=pz,
                            kaufkosten_gesamt=kaufkosten_gesamt,
                            mit_vertragsnaturschutz=vns
                        )["netto_gesamt"]
                        if bester_netto is None or netto > bester_netto:
                            bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


# ==========================================
# BERECHNUNGSLOGIK NASSWIESE (BIOMASSE, TRANSPORT, LAGER)
# ==========================================
NASSWIESE_TRANSPORT_TABELLEN = {
    "haeck_gross": {2.5: 45.50, 5.0: 54.50, 10.0: 73.00, 20.0: 109.50, 30.0: 146.50, 50.0: 220.00},
    "haeck_klein": {2.5: 103.00, 5.0: 123.50, 10.0: 163.50, 20.0: 244.50, 30.0: 325.50, 50.0: 487.00},
    "ballen_heu": {2.5: 28.50, 5.0: 32.50, 10.0: 39.50, 20.0: 54.00, 30.0: 68.50, 50.0: 77.60},
    "pellets_briketts": {2.5: 11.50, 5.0: 13.50, 10.0: 17.00, 20.0: 24.00, 30.0: 30.50, 50.0: 44.50},
    "kohle": {2.5: 4.32, 5.0: 5.13, 10.0: 6.48, 20.0: 9.05, 30.0: 11.48, 50.0: 16.88},
}


def nasswiese_transport_gruppe(verwertung, folge, unter_folge):
    if folge in ["Pflanzenkohle"] or verwertung == "Bio-Aktivkohle":
        return "kohle"
    if folge in ["Brennstoff-Pellets / Briketts"] or verwertung in ["Biokunststoffe", "Plattformchemikalien"]:
        return "pellets_briketts"
    if folge in ["Heu", "Einstreu", "Dämm- und Baustoffe"] or unter_folge == "Ballen":
        return "ballen_heu"
    if folge in ["Silage", "Biogasproduktion", "Dünger", "Torfersatz"] or unter_folge == "Häckselgut":
        return "haeck_gross"
    return "haeck_gross"


def nasswiese_transport_kosten_ha(verwertung, folge, unter_folge, transport_bekannt, transport_km):
    gruppe = nasswiese_transport_gruppe(verwertung, folge, unter_folge)
    t_map = NASSWIESE_TRANSPORT_TABELLEN[gruppe]
    if transport_bekannt == "Ja":
        return t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
    # Wenn Transport gewünscht, aber Entfernung unbekannt: Mittelwert aus 20 km und 30 km
    return (t_map[20.0] + t_map[30.0]) / 2.0


def nasswiese_lager_optionen(verwertung, folge, unter_folge):
    # Gibt nur Optionen zurück, die einen gültigen Zahlenwert haben (keine "—" / nicht witterungsbeständig)
    if folge in ["Pflanzenkohle"] or verwertung == "Bio-Aktivkohle":
        return ["In einer Halle"]
    if folge in ["Brennstoff-Pellets / Briketts"] or verwertung in ["Biokunststoffe", "Plattformchemikalien"]:
        return ["In einer Halle"]
    if folge in ["Heu", "Einstreu"] or unter_folge == "Ballen":
        return ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
    if folge in ["Dämm- und Baustoffe"]:
        return ["In einer Halle", "In einem Altgebäude"]
    # Silage, Biogasproduktion, Dünger, Torfersatz, Häckselgut
    return ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]


def nasswiese_lager_kosten_ha(verwertung, folge, unter_folge, lagerung_geplant, lagerung_art):
    if lagerung_geplant != "Ja" or not lagerung_art:
        return 0.0
    if folge in ["Pflanzenkohle"] or verwertung == "Bio-Aktivkohle":
        return {"In einer Halle": 18.90}.get(lagerung_art, 0.0)
    if folge in ["Brennstoff-Pellets / Briketts"] or verwertung in ["Biokunststoffe", "Plattformchemikalien"]:
        return {"In einer Halle": 58.75}.get(lagerung_art, 0.0)
    if folge in ["Heu", "Einstreu"] or unter_folge == "Ballen":
        return {
            "In einer Halle": 127.50,
            "In einem Altgebäude": 55.00,
            "Auf einer freien Fläche mit Abdeckung": 26.50
        }.get(lagerung_art, 0.0)
    if folge in ["Dämm- und Baustoffe"]:
        return {
            "In einer Halle": 127.50,
            "In einem Altgebäude": 55.00
        }.get(lagerung_art, 0.0)
    return {
        "In einer Halle": 75.00,
        "Auf einer freien Fläche mit Abdeckung": 28.50
    }.get(lagerung_art, 0.0)


def berechne_nasswiese_biomasse_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    verwertung,
    folge,
    unter_folge,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt
):
    # Basiswerte (€/ha/a) aus Tabellen für Nasswiese (5,0 t TM/ha/a)
    basis_map = {
        ("Landwirtschaftliche Nutzung", "Raufutter"): (470.0, 670.0),
        ("Landwirtschaftliche Nutzung", "Heu"): (475.0, 575.0),
        ("Landwirtschaftliche Nutzung", "Silage"): (560.0, 425.0),
        ("Landwirtschaftliche Nutzung", "Einstreu"): (535.0, 450.0),
        ("Landwirtschaftliche Nutzung", "Dünger"): (610.0, 375.0),
        ("Stoffliche und industrielle Verwertung", "Papier- und Kartonherstellung"): (450.0, 1245.0),
        ("Stoffliche und industrielle Verwertung", "Faserguss-Produkte"): (1030.0, 1065.0),
        ("Stoffliche und industrielle Verwertung", "Dämm- und Baustoffe"): (945.0, 1100.0),
        ("Stoffliche und industrielle Verwertung", "Biokunststoffe"): (1630.0, 720.0),
        ("Stoffliche und industrielle Verwertung", "Torfersatz"): (795.0, 775.0),
        ("Energetische Verwertung", "Biogasproduktion"): (590.0, 400.0),
        ("Energetische Verwertung", "Brennstoff-Pellets / Briketts"): (765.8, 725.0),
        ("Energetische Verwertung", "Direkte Verbrennung"): (660.0, 280.0),
        ("Energetische Verwertung", "Pflanzenkohle"): (1300.0, 1215.0),
    }
    kosten_basis, erloes_ha = basis_map.get((verwertung, folge), (550.0, 750.0))
    transport_ha = nasswiese_transport_kosten_ha(verwertung, folge, unter_folge, transport_bekannt, transport_km)
    lager_ha = nasswiese_lager_kosten_ha(verwertung, folge, unter_folge, lagerung_geplant, lagerung_art)

    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = kosten_basis + transport_ha + lager_ha + kauf_annuitaet_pro_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_pro_ha) * flaechen_groesse

    return {
        "kosten_basis": kosten_basis,
        "transport": transport_ha,
        "lager": lager_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt
    }


# ==========================================
# HELFER FÜR TIERHALTUNGS-ABFRAGE
# ==========================================
def render_tierhaltung_auswahl(prefix, flaeche, ertrag, kaufkosten, aktiv=True):
    beste_einstieg, _ = beste_option_ermitteln(
        TIERHALTUNG_EINSTIEG_OPTIONEN,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten, einstieg_art=opt
        )
    )
    einstieg_val = opt_selectbox(
        "Tierart bzw. Nutzungsform wählen:",
        TIERHALTUNG_EINSTIEG_OPTIONEN,
        key=f"{prefix}_einstieg_art",
        aktiv=aktiv,
        beste_opt=beste_einstieg
    )

    tier_val = einstieg_val
    beste_vns_wahl, _ = beste_option_ermitteln(
        ["Ja", "Nein"],
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten,
            einstieg_art=einstieg_val, tier_art=tier_val, mit_vertragsnaturschutz=(opt == "Ja")
        )
    )
    vns_wahl_str = st.radio(
        "Vertragsnaturschutz mit einbeziehen?",
        ["Ja", "Nein"],
        format_func=lambda opt: format_radio_option(opt, beste_vns_wahl, aktiv),
        key=f"{prefix}_mit_vns"
    )
    mit_vns_val = (vns_wahl_str == "Ja")

    hs_opts = tierhaltung_haltungssysteme_fuer(einstieg_val)
    beste_hs, _ = beste_option_ermitteln(
        hs_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten,
            einstieg_art=einstieg_val, tier_art=tier_val,
            haltung_system=opt, mit_vertragsnaturschutz=mit_vns_val
        )
    )
    hs_val = opt_selectbox(
        "Welches Weide- bzw. Haltungssystem soll eingesetzt werden?",
        hs_opts,
        key=f"{prefix}_haltung_{einstieg_val}",
        aktiv=aktiv,
        beste_opt=beste_hs
    )

    pz_opts = ["Fleisch", "Zucht"]
    beste_pz, _ = beste_option_ermitteln(
        pz_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten,
            einstieg_art=einstieg_val, tier_art=tier_val,
            haltung_system=hs_val, produktionsziel=opt, mit_vertragsnaturschutz=mit_vns_val
        )
    )
    pz_val = st.radio(
        "Welches Produktionsziel verfolgen Sie?",
        pz_opts,
        format_func=lambda opt: format_radio_option(opt, beste_pz, aktiv),
        key=f"{prefix}_produktionsziel"
    )

    vns_label = " + Vertragsnaturschutz" if mit_vns_val else ""
    folge_label = f"{tier_val}{vns_label} – {hs_val} – {pz_val}"

    return {
        "einstieg_art": einstieg_val,
        "tier_art": tier_val,
        "mit_vertragsnaturschutz": mit_vns_val,
        "haltung_system": hs_val,
        "produktionsziel": pz_val,
        "folge": folge_label
    }


tab1, tab2, tab3 = st.tabs([
    "🌱 Moor-Berechnung",
    "⚡ BECCS-Berechnung",
    "📊 Vergleich & Volkswirtschaft"
])

# ==========================================
# TAB 1: MOOR-WIEDERVERNÄSSUNG
# ==========================================
with tab1:
    st.header("Moor-Wiedervernässung & Paludikultur")

    flaechen_groesse = st.session_state.get("moor_flaeche_val", 10.0)
    bundesland = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    moor_typ = st.session_state.get("moor_typ_val", "Hochmoor")
    besitz_status = st.session_state.get("moor_besitz_val", "Bereits im Besitz")
    vorher_nutzung = st.session_state.get("moor_vorher_val", "Grünland")
    bisherige_ertraege_pro_ha = st.session_state.get("moor_ertrag_val", 800.0)
    kaufkosten_gesamt = st.session_state.get("moor_kaufkosten_val", 0.0)

    bewirtschaftung = st.session_state.get("moor_bewirtschaftung_val", "Nasswiese")
    etablierungs_art = st.session_state.get("moor_etablierung_val", "Natürliche Sukzession")
    etablierungs_detail = st.session_state.get("moor_etablierung_detail_val", None)

    mahd_zeitpunkt = st.session_state.get("moor_mahd_zeitpunkt_val", "Sommermahd")
    ernteform_biomasse = st.session_state.get("moor_ernteform_val", None)
    schwarzerle_umtrieb = st.session_state.get("moor_schwarzerle_umtrieb_val", "Langumtrieb")
    verwertung = st.session_state.get("moor_verwertung_val", None)
    folge_auswahl = st.session_state.get("moor_folge_val", None)
    unter_folge_auswahl = st.session_state.get("moor_unter_folge_val", None)
    ballen_winter_option = st.session_state.get("moor_ballen_winter_val", None)
    tier_art = st.session_state.get("moor_tier_art_val", "Wasserbüffel")
    tier_vermarktung_art = st.session_state.get("moor_tier_vermarktung_art_val", "Wasserbüffel")
    tier_haltungssystem = st.session_state.get("moor_tier_haltung_val", "Teilweidesystem")
    tier_produktionsziel = st.session_state.get("moor_tier_produktionsziel_val", "Fleisch")
    tier_mit_vns = st.session_state.get("moor_tier_mit_vns_val", True)
    erntetechnik = st.session_state.get("moor_erntetechnik_val", None)

    transport_gewuenscht = st.session_state.get("moor_transport_gewuenscht_val", "Nein")
    transport_bekannt = st.session_state.get("moor_transport_bekannt_val", "Nein")
    transport_km = st.session_state.get("moor_transport_km_val", 20.0)
    lagerung_geplant = st.session_state.get("moor_lagerung_geplant_val", "Nein")
    lagerung_art = st.session_state.get("moor_lagerung_art_val", None)

    if st.session_state.moor_step >= 1:
        info_teile = [
            f"**Bundesland:** {bundesland}",
            f"**Fläche:** {flaechen_groesse:.1f} ha",
            f"**Moortyp:** {moor_typ}",
            f"**Status:** {besitz_status}",
            f"**Vorher:** {vorher_nutzung}"
        ]
        if st.session_state.moor_step == 2:
            info_teile.append(f"**Bewirtschaftung:** {bewirtschaftung}")
        st.info("📌 **Aktuelle Auswahl:** " + "  |  ".join(info_teile))

    # --- SCHRITT 0 ---
    if st.session_state.moor_step == 0:
        st.success("💡 **Hinweis:** Optionen in :green[**grüner Schrift**] kennzeichnen jeweils die Option mit dem höchsten wirtschaftlichen Erlös.")
        st.subheader("Schritt 1 von 3: Startmaske – Fläche & Ausgangslage")

        bundesland_optionen = ["Schleswig-Holstein", "Bayern", "Niedersachsen", "Mecklenburg-Vorpommern"]
        bundesland_input = st.selectbox(
            "In welchem Bundesland liegt das Moor?",
            bundesland_optionen,
            index=bundesland_optionen.index(bundesland) if bundesland in bundesland_optionen else 0,
            key="input_bundesland"
        )
        flaeche_input = st.number_input(
            "Wie viel Hektar (ha) möchten Sie wiedervernässen?",
            min_value=0.1,
            value=float(flaechen_groesse),
            step=0.1,
            key="input_flaeche"
        )
        moor_typ_input = st.selectbox(
            "Um welchen Moortyp handelt es sich?",
            ["Hochmoor", "Niedermoor", "Weiß ich nicht"],
            index=["Hochmoor", "Niedermoor", "Weiß ich nicht"].index(moor_typ),
            key="input_moortyp"
        )
        besitz_input = st.radio(
            "Besitzen Sie die Fläche bereits oder müssen Sie sie kaufen?",
            ["Bereits im Besitz", "Muss gekauft werden"],
            index=["Bereits im Besitz", "Muss gekauft werden"].index(besitz_status),
            key="input_besitz"
        )

        kaufkosten_tmp = 0.0
        vorbesitzer_ertrag_bekannt = False
        ertrag_step1_tmp = float(bisherige_ertraege_pro_ha)
        kaufpreis_bundesland_map = {
            "Schleswig-Holstein": 26875.0,
            "Bayern": 60864.0,
            "Niedersachsen": 33497.0,
            "Mecklenburg-Vorpommern": 21822.0
        }

        if besitz_input == "Muss gekauft werden":
            preis_bekannt = st.radio("Kennen Sie den Kaufpreis für das Grundstück?", ["Ja", "Nein"], key="input_preis_bekannt")
            if preis_bekannt == "Ja":
                kaufpreis_pro_ha = st.number_input(
                    "Kaufpreis (€/ha):",
                    min_value=0.0,
                    value=float(kaufpreis_bundesland_map[bundesland_input]),
                    step=500.0,
                    key="input_kaufpreis_ha"
                )
                kaufkosten_tmp = kaufpreis_pro_ha * flaeche_input
            else:
                richtwert_ha = kaufpreis_bundesland_map[bundesland_input]
                kaufkosten_tmp = richtwert_ha * flaeche_input
                st.info(f"Kein Kaufpreis bekannt – für **{bundesland_input}** wird mit **{richtwert_ha:,.0f} €/ha** gerechnet.")

            vorbesitzer_ertrag_bekannt = st.checkbox(
                "Kennen Sie die bisherigen Erträge pro ha und Jahr vom Vorbesitzer?",
                value=st.session_state.get("moor_vorbesitzer_bekannt_val", False),
                key="input_vorbesitzer_bekannt"
            )
            if vorbesitzer_ertrag_bekannt:
                ertrag_step1_tmp = st.number_input(
                    "Bisherige Erträge vom Vorbesitzer (€/ha):",
                    min_value=0.0,
                    value=float(bisherige_ertraege_pro_ha),
                    step=50.0,
                    key="input_vorbesitzer_ertrag_ha"
                )

        vorher_input = st.selectbox(
            "Was war die Fläche vorher?",
            ["Ackerland", "Grünland"],
            index=["Ackerland", "Grünland"].index(vorher_nutzung),
            key="input_vorher"
        )

        st.markdown("---")
        if st.button("Weiter →", type="primary", key="btn_weiter_0"):
            st.session_state.moor_bundesland_val = bundesland_input
            st.session_state.moor_flaeche_val = flaeche_input
            st.session_state.moor_typ_val = moor_typ_input
            st.session_state.moor_besitz_val = besitz_input
            st.session_state.moor_kaufkosten_val = kaufkosten_tmp
            st.session_state.moor_vorbesitzer_bekannt_val = vorbesitzer_ertrag_bekannt
            if besitz_input == "Muss gekauft werden" and vorbesitzer_ertrag_bekannt:
                st.session_state.moor_ertrag_val = ertrag_step1_tmp
            st.session_state.moor_vorher_val = vorher_input
            go_next()
            st.rerun()

    # --- SCHRITT 1 ---
    elif st.session_state.moor_step == 1:
        nav_col1, nav_col2, _ = st.columns([1, 1, 4])
        with nav_col1:
            st.button("← Schritt zurück", on_click=go_back, key="btn_zurueck_1")
        with nav_col2:
            st.button("🏠 Zur Startseite", on_click=go_to_start, key="btn_start_1")

        st.subheader("Schritt 2 von 3: Bisherige Erträge & Bewirtschaftung")
        ertrag_tmp = bisherige_ertraege_pro_ha
        if besitz_status == "Bereits im Besitz":
            ertrag_tmp = st.number_input(
                "Wie hoch waren die bisherigen Erträge auf der Fläche (€/ha und Jahr)?",
                min_value=0.0,
                value=float(bisherige_ertraege_pro_ha),
                step=50.0,
                key="input_bisher_ertrag"
            )

        bew_optionen = [
            "Nasswiese",
            "Tierhaltung",
            "Rohrglanzgras",
            "Schwarzerle",
            "Schilf",
            "Rohrkolben",
            "Torfmoos",
            "Photo-Voltaik",
            "Seggen"
        ]
        aktuelle_bew = bewirtschaftung if bewirtschaftung in bew_optionen else "Nasswiese"
        bew_tmp = st.selectbox(
            "Wie möchten Sie wirtschaften?",
            bew_optionen,
            index=bew_optionen.index(aktuelle_bew),
            key="input_bewirtschaftung"
        )

        etab_tmp = None
        etab_detail_tmp = None
        if bew_tmp not in ["Tierhaltung", "Photo-Voltaik", "Nasswiese"]:
            etab_optionen = ["Natürliche Sukzession", "Erstetablierung"]
            etab_tmp = st.radio(
                "Möchten Sie natürliche Sukzession oder eine Erstetablierung durchführen?",
                etab_optionen,
                index=0 if etablierungs_art != "Erstetablierung" else 1,
                key="input_etablierung"
            )
            if etab_tmp == "Erstetablierung":
                etab_detail_tmp = st.radio(
                    "Wie erfolgt die Erstetablierung?",
                    ["Aussaat", "Anpflanzung mit Jungpflanzen"],
                    index=0 if etablierungs_detail != "Anpflanzung mit Jungpflanzen" else 1,
                    key="input_etablierung_detail"
                )

        st.markdown("---")
        if st.button("Weiter →", type="primary", key="btn_weiter_1"):
            st.session_state.moor_ertrag_val = ertrag_tmp
            st.session_state.moor_bewirtschaftung_val = bew_tmp
            st.session_state.moor_etablierung_val = etab_tmp
            st.session_state.moor_etablierung_detail_val = etab_detail_tmp
            go_next()
            st.rerun()

    # --- SCHRITT 2 ---
    elif st.session_state.moor_step == 2:
        nav_col1, nav_col2, _ = st.columns([1, 1, 4])
        with nav_col1:
            st.button("← Schritt zurück", on_click=go_back, key="btn_zurueck_2")
        with nav_col2:
            st.button("🏠 Zur Startseite", on_click=go_to_start, key="btn_start_2")

        st.subheader("Schritt 3 von 3: Nutzung, Transport, Lagerung & Auswertung")

        verwertung_tmp = None
        folge_tmp = None
        unter_folge_tmp = None
        tier_art_tmp = tier_art
        tier_vermarktung_art_tmp = tier_vermarktung_art
        tier_haltung_tmp = tier_haltungssystem
        tier_produktionsziel_tmp = tier_produktionsziel
        tier_mit_vns_tmp = tier_mit_vns

        transport_gewuenscht_tmp = "Nein"
        transport_bekannt_tmp = "Nein"
        transport_km_tmp = 20.0
        lagerung_geplant_tmp = "Nein"
        lagerung_art_tmp = None

        if bewirtschaftung == "Tierhaltung":
            verwertung_tmp = "Tierhaltung"
            th_res = render_tierhaltung_auswahl(
                "direkt_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, aktiv=True
            )
            tier_vermarktung_art_tmp = th_res["einstieg_art"]
            tier_art_tmp = th_res["tier_art"]
            tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
            tier_haltung_tmp = th_res["haltung_system"]
            tier_produktionsziel_tmp = th_res["produktionsziel"]
            folge_tmp = th_res["folge"]

        elif bewirtschaftung == "Nasswiese":
            verwertung_tmp = st.selectbox(
                "Welche Nutzung auf der Nasswiese streben Sie an?",
                [
                    "Tierhaltung",
                    "Landwirtschaftliche Nutzung",
                    "Stoffliche und industrielle Verwertung",
                    "Energetische Verwertung"
                ],
                key="sel_verwertung_nasswiese"
            )

            if verwertung_tmp == "Tierhaltung":
                th_res = render_tierhaltung_auswahl(
                    "nasswiese_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, aktiv=True
                )
                tier_vermarktung_art_tmp = th_res["einstieg_art"]
                tier_art_tmp = th_res["tier_art"]
                tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
                tier_haltung_tmp = th_res["haltung_system"]
                tier_produktionsziel_tmp = th_res["produktionsziel"]
                folge_tmp = th_res["folge"]

            elif verwertung_tmp == "Landwirtschaftliche Nutzung":
                folge_tmp = st.selectbox(
                    "Welche landwirtschaftliche Nutzung soll erfolgen?",
                    ["Raufutter", "Heu", "Silage", "Einstreu", "Dünger"],
                    key="nasswiese_landwirtschaft"
                )

            elif verwertung_tmp == "Stoffliche und industrielle Verwertung":
                folge_tmp = st.selectbox(
                    "Welche stoffliche und industrielle Verwertung soll erfolgen?",
                    [
                        "Papier- und Kartonherstellung",
                        "Faserguss-Produkte",
                        "Dämm- und Baustoffe",
                        "Biokunststoffe",
                        "Torfersatz"
                    ],
                    key="nasswiese_stofflich"
                )

            elif verwertung_tmp == "Energetische Verwertung":
                folge_tmp = st.selectbox(
                    "Welche energetische Verwertung soll erfolgen?",
                    [
                        "Biogasproduktion",
                        "Brennstoff-Pellets / Briketts",
                        "Direkte Verbrennung",
                        "Pflanzenkohle"
                    ],
                    key="nasswiese_energetisch"
                )
                if folge_tmp == "Direkte Verbrennung":
                    unter_folge_tmp = st.radio(
                        "In welcher Form erfolgt die direkte Verbrennung?",
                        ["Häckselgut", "Ballen"],
                        key="nasswiese_direkt_verbrennung_form"
                    )

            ist_nasswiese_tier = (verwertung_tmp == "Tierhaltung")
            if not ist_nasswiese_tier:
                st.markdown("---")
                st.subheader("Transport & Lagerung (Nasswiese)")

                transport_gewuenscht_tmp = st.radio(
                    "Möchten Sie die Biomasse / das Produkt transportieren?",
                    ["Nein", "Ja"],
                    key="nasswiese_transport_gewuenscht"
                )
                if transport_gewuenscht_tmp == "Ja":
                    transport_bekannt_tmp = st.radio(
                        "Wissen Sie, wie weit transportiert werden soll?",
                        ["Ja", "Nein"],
                        key="nasswiese_transport_bekannt"
                    )
                    if transport_bekannt_tmp == "Ja":
                        transport_km_tmp = st.selectbox(
                            "Transportentfernung (km):",
                            [5.0, 10.0, 20.0, 30.0, 50.0],
                            index=2,
                            format_func=lambda x: f"{x:g} km",
                            key="nasswiese_transport_km"
                        )
                    else:
                        st.info("Entfernung unbekannt – es wird mit dem Mittelwert aus **20 km** und **30 km** gerechnet.")

                lagerung_geplant_tmp = st.radio(
                    "Möchten Sie lagern?",
                    ["Nein", "Ja"],
                    key="nasswiese_lagerung_geplant"
                )
                if lagerung_geplant_tmp == "Ja":
                    gueltige_lager_opts = nasswiese_lager_optionen(verwertung_tmp, folge_tmp, unter_folge_tmp)
                    lagerung_art_tmp = st.selectbox(
                        "Wo möchten Sie lagern?",
                        gueltige_lager_opts,
                        key="nasswiese_lagerung_art"
                    )

        st.session_state.moor_verwertung_val = verwertung_tmp
        st.session_state.moor_folge_val = folge_tmp
        st.session_state.moor_unter_folge_val = unter_folge_tmp
        st.session_state.moor_tier_art_val = tier_art_tmp
        st.session_state.moor_tier_vermarktung_art_val = tier_vermarktung_art_tmp
        st.session_state.moor_tier_haltung_val = tier_haltung_tmp
        st.session_state.moor_tier_produktionsziel_val = tier_produktionsziel_tmp
        st.session_state.moor_tier_mit_vns_val = tier_mit_vns_tmp
        st.session_state.moor_transport_gewuenscht_val = transport_gewuenscht_tmp
        st.session_state.moor_transport_bekannt_val = transport_bekannt_tmp
        st.session_state.moor_transport_km_val = transport_km_tmp
        st.session_state.moor_lagerung_geplant_val = lagerung_geplant_tmp
        st.session_state.moor_lagerung_art_val = lagerung_art_tmp

        verwertung = verwertung_tmp
        folge_auswahl = folge_tmp
        unter_folge_auswahl = unter_folge_tmp
        tier_art = tier_art_tmp
        tier_vermarktung_art = tier_vermarktung_art_tmp
        tier_haltungssystem = tier_haltung_tmp
        tier_produktionsziel = tier_produktionsziel_tmp
        tier_mit_vns = tier_mit_vns_tmp
        transport_gewuenscht = transport_gewuenscht_tmp
        transport_bekannt = transport_bekannt_tmp
        transport_km = transport_km_tmp
        lagerung_geplant = lagerung_geplant_tmp
        lagerung_art = lagerung_art_tmp

    # ==========================================
    # BERECHNUNGSLOGIK MOOR
    # ==========================================
    moor_basis_co2 = {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}[moor_typ]
    vorher_aufschlag = 1.15 if vorher_nutzung == "Ackerland" else 1.0
    co2_minderung_moor = flaechen_groesse * moor_basis_co2 * vorher_aufschlag
    kauf_annuitaet_jahr = kaufkosten_gesamt / 10.0

    if bewirtschaftung == "Tierhaltung" or (bewirtschaftung == "Nasswiese" and verwertung == "Tierhaltung"):
        tier_daten = berechne_tierhaltung_kosten_und_erloes(
            flaechen_groesse=flaechen_groesse,
            bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
            tier_art=tier_art,
            vermarktung_art=tier_vermarktung_art,
            haltung_system=tier_haltungssystem,
            produktionsziel=tier_produktionsziel,
            kaufkosten_gesamt=kaufkosten_gesamt,
            mit_vertragsnaturschutz=tier_mit_vns
        )
        kosten_bauer_jahr = flaechen_groesse * (tier_daten["bereitstellung"] + tier_daten["tier_kosten"]) + kauf_annuitaet_jahr
        kosten_volk_jahr = flaechen_groesse * (850.0 + tier_daten["bereitstellung"] + tier_daten["tier_kosten"]) + kauf_annuitaet_jahr
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + tier_daten["erloes_ha"])
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr

    elif bewirtschaftung == "Nasswiese":
        nw_daten = berechne_nasswiese_biomasse_kosten_und_erloes(
            flaechen_groesse=flaechen_groesse,
            bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
            verwertung=verwertung,
            folge=folge_auswahl,
            unter_folge=unter_folge_auswahl,
            transport_bekannt=transport_bekannt if transport_gewuenscht == "Ja" else None,
            transport_km=transport_km,
            lagerung_geplant=lagerung_geplant,
            lagerung_art=lagerung_art,
            kaufkosten_gesamt=kaufkosten_gesamt
        )
        t_zusatz = nw_daten["transport"] if transport_gewuenscht == "Ja" else 0.0
        kosten_bauer_jahr = flaechen_groesse * (nw_daten["kosten_basis"] + t_zusatz + nw_daten["lager"]) + kauf_annuitaet_jahr
        kosten_volk_jahr = flaechen_groesse * (850.0 + nw_daten["kosten_basis"] + nw_daten["lager"]) + kauf_annuitaet_jahr
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + nw_daten["erloes_ha"])
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr

    else:
        kosten_bauer_jahr = flaechen_groesse * 650.0 + kauf_annuitaet_jahr
        kosten_volk_jahr = flaechen_groesse * 1500.0 + kauf_annuitaet_jahr
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + 850.0)
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr

    kosten_pro_t_bauer = (kosten_bauer_jahr / co2_minderung_moor) if co2_minderung_moor > 0 else 0.0
    kosten_pro_t_volk = (kosten_volk_jahr / co2_minderung_moor) if co2_minderung_moor > 0 else 0.0

    if st.session_state.moor_step == 2:
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.metric(label="Abgeschiedenes / Eingespartes CO₂", value=f"{co2_minderung_moor:,.1f} t/Jahr")
            st.metric(label="Gesamtkosten / Jahr (Bauer)", value=f"{kosten_bauer_jahr:,.2f} €")
            st.metric(label="Gesamtkosten / Jahr (Volkswirtschaft)", value=f"{kosten_volk_jahr:,.2f} €")
        with col2:
            st.metric(label="Kosten pro Tonne CO₂ (Bauer)", value=f"{kosten_pro_t_bauer:,.2f} € / t CO₂")
            st.metric(label="Kosten pro Tonne CO₂ (Volkswirtschaft)", value=f"{kosten_pro_t_volk:,.2f} € / t CO₂")
            st.metric(label="Netto-Ertrag (Erlös - Kosten Bauer)", value=f"{netto_ertrag_moor:,.2f} €/Jahr")


# ==========================================
# TAB 2: BECCS-BERECHNUNG
# ==========================================
with tab2:
    st.header("BECCS-Berechnung (Carbon Capture & Storage)")
    beccs_technologie = st.selectbox("Technologie zur CO₂-Abscheidung:", ["Aminwäsche (Post-Combustion)", "Oxyfuel-Verfahren", "Druckwechseladsorption (PSA)"], key="beccs_tech")
    bauflaeche = st.number_input("Baufläche der BECCS-Anlage (m²):", min_value=0.0, value=2500.0, step=100.0, key="beccs_flaeche")
    biomasse_herkunft = st.selectbox("Herkunft der Biomasse:", ["Regional (< 50 km)", "National (50 - 200 km)", "International (> 200 km)"], key="beccs_herkunft")
    biomasse_art = st.selectbox("Woraus besteht die Biomasse (Zusammensetzung):", ["Forstrestholz / Altholz", "Landwirtschaftliche Reststoffe (Stroh)", "Spezielle Energiepflanzen (Miscanthus)"], key="beccs_art")
    biomasse_menge = st.number_input("Biomasse-Einsatz (t/Jahr):", min_value=0.0, value=5000.0, step=100.0, key="beccs_biomasse")
    abscheide_grad = st.slider("CO₂-Abscheidegrad (%):", min_value=50, max_value=100, value=90, key="beccs_grad")
    co2_preis = st.number_input("Aktueller CO₂-Zertifikatspreis (€/t CO₂):", min_value=0.0, value=120.0, step=5.0, key="beccs_preis")

    tech_kosten_faktor = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}[beccs_technologie]
    herkunft_faktor = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}[biomasse_herkunft]
    biomasse_faktor = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}[biomasse_art]

    flaechen_kosten_jahr = bauflaeche * 15.0
    co2_abgeschieden = biomasse_menge * 1.2 * (abscheide_grad / 100)
    gesamtkosten_jahr_beccs = ((tech_kosten_faktor + herkunft_faktor + biomasse_faktor) * co2_abgeschieden + flaechen_kosten_jahr) if co2_abgeschieden > 0 else 0.0
    kosten_pro_tonne_beccs = (gesamtkosten_jahr_beccs / co2_abgeschieden) if co2_abgeschieden > 0 else 0.0
    co2_erloes_beccs = co2_abgeschieden * co2_preis
    gewinn_verlust_beccs = co2_erloes_beccs - gesamtkosten_jahr_beccs
    beccs_volk_kosten_jahr = gesamtkosten_jahr_beccs * 0.4

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Abgeschiedenes CO₂", value=f"{co2_abgeschieden:,.1f} t/Jahr")
        st.metric(label="Gesamtkosten / Jahr (Firma)", value=f"{gesamtkosten_jahr_beccs:,.2f} €")
    with col2:
        st.metric(label="Kosten pro Tonne CO₂", value=f"{kosten_pro_tonne_beccs:,.2f} € / t CO₂")
        st.metric(label="Netto-Ertrag (Erlös - Kosten)", value=f"{gewinn_verlust_beccs:,.2f} €/Jahr")


# ==========================================
# TAB 3: 10-JAHRES-VERGLEICH
# ==========================================
with tab3:
    st.header("📊 10-Jahres-Vergleich: Moor & BECCS")
    jahre = list(range(1, 11))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=jahre, y=[netto_ertrag_moor * j for j in jahre], mode="lines", name="Moor: Erträge Bauern", line=dict(color="green", dash="dash")))
    fig.add_trace(go.Scatter(x=jahre, y=[kosten_volk_jahr * j for j in jahre], mode="lines", name="Moor: Kosten Volkswirtschaft", line=dict(color="green", dash="solid")))
    fig.add_trace(go.Scatter(x=jahre, y=[gesamtkosten_jahr_beccs * j for j in jahre], mode="lines", name="BECCS: Kosten Firma", line=dict(color="blue", dash="dash")))
    fig.add_trace(go.Scatter(x=jahre, y=[beccs_volk_kosten_jahr * j for j in jahre], mode="lines", name="BECCS: Kosten Volkswirtschaft", line=dict(color="blue", dash="solid")))
    fig.update_layout(title="Entwicklung über 10 Jahre (€)", xaxis_title="Jahre", yaxis_title="Euro (€)", template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

# ==============================================================================
# ERGÄNZUNGSMODUL: NOCH FEHLENDE OPTIONEN, AUFBEREITUNGEN & VOLLSTÄNDIGE LOGIK
# ==============================================================================
# Kann entweder als eigenes Testskript gestartet oder in den Hauptcode integriert werden.

import streamlit as st
from typing import Optional

# ------------------------------------------------------------------------------
# 1. FEHLENDE NASSWIESEN-OPTIONEN & AUFBEREITUNGEN (AUS DEN BILDERN)
# ------------------------------------------------------------------------------
NASSWIESE_ERWEITERTE_PFADE = {
    "Tierhaltung": [
        ("Wasserbüffel", "Teilweidesystem", "Fleisch"),
        ("Wasserbüffel", "Teilweidesystem", "Zucht"),
        ("Wasserbüffel", "Vollweidesystem", "Fleisch"),
        ("Wasserbüffel", "Vollweidesystem", "Zucht"),
        ("Robustrinder", "Teilweidesystem", "Fleisch"),
        ("Robustrinder", "Teilweidesystem", "Zucht"),
        ("Robustrinder", "Vollweidesystem", "Fleisch"),
        ("Robustrinder", "Vollweidesystem", "Zucht"),
        ("Wildgatter", "Vollweidesystem", "Fleisch"),
        ("Wildgatter", "Vollweidesystem", "Zucht"),
    ],
    "Landwirtschaftliche Nutzung": [
        ("Raufutter", None, 470.00, 670.00, "ballen_heu"),
        ("Heu", None, 475.00, 575.00, "ballen_heu"),
        ("Silage", None, 560.00, 425.00, "haeck_gross"),
        ("Einstreu", None, 535.00, 450.00, "ballen_heu"),
        ("Dünger", None, 610.00, 375.00, "haeck_gross"),
        ("Proteinkonzentrat als Futter", None, 1460.00, 0.0, "haeck_gross"),
        ("Pressen am Feldrand", None, 675.00, 425.00, "ballen_heu"),
        ("Pelletierung mobil (Nasswiesenheu)", None, 1372.50, 725.00, "pellets_briketts"),
        ("Brikettierung (Nasswiesenheu)", None, 775.00, 650.00, "pellets_briketts"),
    ],
    "Stoffliche und industrielle Verwertung": [
        ("Papier- und Kartonherstellung", None, 450.00, 1245.00, "ballen_heu"),
        ("Faserguss-Produkte", None, 1030.00, 1065.00, "ballen_heu"),
        ("Dämm- und Baustoffe", None, 945.00, 1100.00, "ballen_heu"),
        ("Biokunststoffe", None, 1630.00, 720.00, "pellets_briketts"),
        ("Torfersatz", None, 795.00, 775.00, "haeck_gross"),
        ("Einweggeschirr", None, 570.00, 500.00, "ballen_heu"),
    ],
    "Energetische Verwertung": [
        ("Biogasproduktion", None, 590.00, 400.00, "haeck_gross"),
        ("Brennstoff-Pellets / Briketts", None, 765.80, 725.00, "pellets_briketts"),
        ("Direkte Verbrennung", "Häckselgut", 660.00, 280.00, "haeck_gross"),
        ("Direkte Verbrennung", "Ballen", 660.00, 280.00, "ballen_heu"),
        ("Pflanzenkohle", None, 1300.00, 1215.00, "kohle"),
    ],
}

NASSWIESE_TRANSPORT_MATRIZEN = {
    "haeck_gross": {2.5: 45.50, 5.0: 54.50, 10.0: 73.00, 20.0: 109.50, 30.0: 146.50, 50.0: 220.00},
    "haeck_klein": {2.5: 103.00, 5.0: 123.50, 10.0: 163.50, 20.0: 244.50, 30.0: 325.50, 50.0: 487.00},
    "ballen_heu": {2.5: 28.50, 5.0: 32.50, 10.0: 39.50, 20.0: 54.00, 30.0: 68.50, 50.0: 77.60},
    "pellets_briketts": {2.5: 11.50, 5.0: 13.50, 10.0: 17.00, 20.0: 24.00, 30.0: 30.50, 50.0: 44.50},
    "kohle": {2.5: 4.32, 5.0: 5.13, 10.0: 6.48, 20.0: 9.05, 30.0: 11.48, 50.0: 16.88},
}


def nasswiese_transport_kosten_erweitert(
    gruppe: str,
    transport_gewuenscht: bool,
    transport_bekannt: bool,
    transport_km: float
) -> float:
    if not transport_gewuenscht:
        return 0.0
    t_map = NASSWIESE_TRANSPORT_MATRIZEN.get(gruppe, NASSWIESE_TRANSPORT_MATRIZEN["haeck_gross"])
    if transport_bekannt and transport_km in t_map:
        return t_map[transport_km]
    # Vorgabe: Bei unbekannter Entfernung Mittelwert aus 20 km und 30 km
    return (t_map[20.0] + t_map[30.0]) / 2.0


def nasswiese_lager_kosten_erweitert(
    gruppe: str,
    lagerung_geplant: bool,
    lagerung_art: Optional[str]
) -> float:
    if not lagerung_geplant or not lagerung_art:
        return 0.0
    if gruppe == "kohle":
        return {"In einer Halle": 18.90}.get(lagerung_art, 0.0)
    if gruppe == "pellets_briketts":
        return {"In einer Halle": 58.75}.get(lagerung_art, 0.0)
    if gruppe == "ballen_heu":
        return {
            "In einer Halle": 127.50,
            "In einem Altgebäude": 55.00,
            "Auf einer freien Fläche mit Abdeckung": 26.50,
        }.get(lagerung_art, 0.0)
    # Häcksel / Silage / Biogas / Dünger / Torfersatz
    return {
        "In einer Halle": 75.00,
        "Auf einer freien Fläche mit Abdeckung": 28.50,
    }.get(lagerung_art, 0.0)


def max_netto_fuer_nasswiese_teilbaum(
    flaechen_groesse: float,
    bisherige_ertraege_pro_ha: float,
    kaufkosten_gesamt: float,
    verwertung: Optional[str] = None,
    folge: Optional[str] = None,
    unter_folge: Optional[str] = None,
    transport_gewuenscht: Optional[bool] = None,
    transport_bekannt: Optional[bool] = None,
    transport_km: Optional[float] = None,
    lagerung_geplant: Optional[bool] = None,
    lagerung_art: Optional[str] = None,
) -> float:
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    v_liste = [verwertung] if verwertung else [
        k for k in NASSWIESE_ERWEITERTE_PFADE.keys() if k != "Tierhaltung"
    ]
    tg_liste = [transport_gewuenscht] if transport_gewuenscht is not None else [True, False]
    tb_liste = [transport_bekannt] if transport_bekannt is not None else [True, False]
    km_liste = [transport_km] if transport_km is not None else [5.0, 10.0, 20.0, 30.0, 50.0]
    lg_liste = [lagerung_geplant] if lagerung_geplant is not None else [True, False]

    bester = None
    for v in v_liste:
        for eintrag in NASSWIESE_ERWEITERTE_PFADE.get(v, []):
            f, uf, k_basis, e_basis, grp = eintrag
            if folge is not None and f != folge:
                continue
            if unter_folge is not None and uf != unter_folge:
                continue
            for tg in tg_liste:
                for tb in tb_liste:
                    for km in km_liste:
                        t_kost = nasswiese_transport_kosten_erweitert(grp, tg, tb, km)
                        for lg in lg_liste:
                            la_opts = ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
                            la_kandidaten = [lagerung_art] if lagerung_art else la_opts
                            for la in la_kandidaten:
                                l_kost = nasswiese_lager_kosten_erweitert(grp, lg, la)
                                if lg and la_kost == 0.0:
                                    continue
                                netto = ((bisherige_ertraege_pro_ha + e_basis) - (k_basis + t_kost + l_kost + kauf_ann_ha)) * flaechen_groesse
                                if bester is None or netto > bester:
                                    bester = netto
    return bester if bester is not None else 0.0


# ------------------------------------------------------------------------------
# 2. NOCH FEHLENDE BASIS-WERTE FÜR WEITERE PALUDIKULTUREN (PLATZHALTER)
# ------------------------------------------------------------------------------
WEITERE_PALUDIKULTUR_BASIS = {
    "Torfmoos": {
        "nutzung_erloes_ha": 1400.0,
        "kosten_bauer_ha": 950.0,
        "kosten_volk_ha": 1800.0,
        "verwertungen": [
            "Kultursubstrate herstellen",
            "Saatgut ernten",
            "Verbands- & Hygieneartikel",
            "Dämm- & Verpackungsmaterial",
            "Absorptionsmittel & Wasserfilter",
        ],
    },
    "Photo-Voltaik": {
        "nutzung_erloes_ha": 2200.0,
        "kosten_bauer_ha": 1100.0,
        "kosten_volk_ha": 1950.0,
        "verwertungen": ["Moor-Photovoltaik (Stromerzeugung)"],
    },
    "Seggen": {
        "nutzung_erloes_ha": 700.0,
        "kosten_bauer_ha": 520.0,
        "kosten_volk_ha": 1370.0,
        "verwertungen": [
            "Thermische Verwertung",
            "Pferdeheu",
            "Einstreu",
            "Bau- & Dämmstoffe",
            "Gartenbausubstrate",
            "Kohle",
        ],
    },
}


# ------------------------------------------------------------------------------
# 3. KURZVORSCHAU DER NOCH FEHLENDEN PUNKTE IN DER UI
# ------------------------------------------------------------------------------
def render_fehlende_punkte_uebersicht():
    st.subheader("Noch fehlende Bausteine im Gesamt-Code")
    st.markdown(
        """
        1. **Volle Rückübernahme der anderen Kulturen**: `Rohrglanzgras`, `Schwarzerle`, `Schilf` und `Rohrkolben` inklusive aller `max_netto_fuer_*_teilbaum`-Funktionen wieder in den Hauptcode einfügen.
        2. **Feinere Differenzierung bei Nasswiese**: *Pressen am Feldrand*, *Pelletierung mobil*, *Brikettierung*, *Nasswiesenheu (Brennstoff für Heizwerk)*, *Einweggeschirr* und *Proteinkonzentrat als Futter* sowie `beste_option_ermitteln` auf alle Nasswiesen-Dropdowns/-Radios anwenden.
        3. **Eigene Kosten-/Erlösmodelle für Torfmoos, Photo-Voltaik & Seggen**: Derzeit sind diese in `WEITERE_PALUDIKULTUR_BASIS` nur als Basis-Platzhalter hinterlegt.
        """
    )


if __name__ == "__main__":
    st.set_page_config(page_title="Fehlende Bausteine – Übersicht", layout="wide")
    st.title("🧩 Fehlende Bausteine & Ergänzungen")
    render_fehlende_punkte_uebersicht()
