import streamlit as st
import plotly.graph_objects as go


# ==========================================
# HILFSFUNKTIONEN FÜR TIERHALTUNG
# ==========================================
def tierhaltung_haltungssysteme_fuer(tier_art):
    if tier_art == "Wildgatter":
        return ["Vollweidesystem"]
    return ["Vollweidesystem", "Teilweidesystem"]


def berechne_tierhaltung_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    tier_art,
    vermarktung_art,
    haltung_system,
    produktionsziel,
    kaufkosten_gesamt=0.0
):
    """
    Berechnet Kosten (bereitstellung + tier_kosten) und Brutto-Erlöse pro ha und Jahr
    für Tierhaltung (Wasserbüffel, Robustrinder, Wildgatter) unter 'Eigene Flächen (Weide)'
    und 'Vertragsnaturschutz' (Werte exakt laut Tabelle).
    """
    hs = "Vollweide" if haltung_system in ["Vollweidesystem", "Vollweide"] else "Teilweide"
    pz = produktionsziel if produktionsziel in ["Fleisch", "Zucht"] else "Fleisch"
    ta = tier_art if tier_art in ["Wasserbüffel", "Robustrinder", "Wildgatter"] else "Wasserbüffel"

    # 1) Vertragsnaturschutz (Werte exakt aus der Tabelle: 547,50 € Bereitstellung + Tierkosten)
    if vermarktung_art == "Vertragsnaturschutz":
        vns_tabelle = {
            ("Wasserbüffel", "Vollweide", "Fleisch"): (547.50, 1507.00, 1700.00),
            ("Wasserbüffel", "Vollweide", "Zucht"):   (547.50, 1128.00, 1240.00),
            ("Wasserbüffel", "Teilweide", "Fleisch"): (547.50, 1981.00, 2050.00),
            ("Wasserbüffel", "Teilweide", "Zucht"):   (547.50, 1551.00, 1520.00),
            ("Robustrinder", "Vollweide", "Fleisch"): (547.50, 1437.00, 1596.50),
            ("Robustrinder", "Vollweide", "Zucht"):   (547.50, 1078.00, 1160.00),
            ("Robustrinder", "Teilweide", "Fleisch"): (547.50, 1871.00, 1920.00),
            ("Robustrinder", "Teilweide", "Zucht"):   (547.50, 1466.00, 1420.00),
            ("Wildgatter",   "Vollweide", "Fleisch"): (547.50, 1862.50, 1400.00),
            ("Wildgatter",   "Vollweide", "Zucht"):   (547.50, 1532.50, 1070.00),
        }
        # Fallback für Wildgatter falls Teilweide übergeben wird
        key = (ta, "Vollweide" if ta == "Wildgatter" else hs, pz)
        bereitstellung, tier_kosten, erloes_ha = vns_tabelle.get(key, (547.50, 1507.00, 1700.00))
        return {
            "bereitstellung": bereitstellung,
            "tier_kosten": tier_kosten,
            "erloes_ha": erloes_ha
        }

    # 2) Eigene Flächen (Weide) / Wildgatter ohne Vertragsnaturschutz (Markterlöse ohne VNS-Zuschlag)
    eigene_tabelle = {
        ("Wasserbüffel", "Vollweide", "Fleisch"): (547.50, 1507.00, 1250.00),
        ("Wasserbüffel", "Vollweide", "Zucht"):   (547.50, 1128.00, 790.00),
        ("Wasserbüffel", "Teilweide", "Fleisch"): (547.50, 1981.00, 1450.00),
        ("Wasserbüffel", "Teilweide", "Zucht"):   (547.50, 1551.00, 920.00),
        ("Robustrinder", "Vollweide", "Fleisch"): (547.50, 1437.00, 1146.50),
        ("Robustrinder", "Vollweide", "Zucht"):   (547.50, 1078.00, 710.00),
        ("Robustrinder", "Teilweide", "Fleisch"): (547.50, 1871.00, 1320.00),
        ("Robustrinder", "Teilweide", "Zucht"):   (547.50, 1466.00, 820.00),
        ("Wildgatter",   "Vollweide", "Fleisch"): (547.50, 1862.50, 950.00),
        ("Wildgatter",   "Vollweide", "Zucht"):   (547.50, 1532.50, 620.00),
    }
    key = (ta, "Vollweide" if ta == "Wildgatter" else hs, pz)
    bereitstellung, tier_kosten, erloes_ha = eigene_tabelle.get(key, (547.50, 1507.00, 1250.00))
    return {
        "bereitstellung": bereitstellung,
        "tier_kosten": tier_kosten,
        "erloes_ha": erloes_ha
    }


def max_netto_fuer_tierhaltung_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    tier_art=None,
    vermarktung_art=None,
    haltung_system=None,
    produktionsziel=None
):
    """Ermittelt den maximalen Netto-Ertrag im Teilbaum der Tierhaltung für die Best-Option-Markierung."""
    kauf_annuitaet = kaufkosten_gesamt / 10.0
    ta_liste = [tier_art] if tier_art else ["Wasserbüffel", "Robustrinder", "Wildgatter"]
    va_liste = [vermarktung_art] if vermarktung_art else ["Eigene Flächen (Weide)", "Vertragsnaturschutz"]
    pz_liste = [produktionsziel] if produktionsziel else ["Fleisch", "Zucht"]

    bester_netto = -1e12
    for ta in ta_liste:
        hs_liste = [haltung_system] if haltung_system else tierhaltung_haltungssysteme_fuer(ta)
        for va in va_liste:
            for hs in hs_liste:
                for pz in pz_liste:
                    daten = berechne_tierhaltung_kosten_und_erloes(
                        flaechen_groesse=flaechen_groesse,
                        bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
                        tier_art=ta,
                        vermarktung_art=va,
                        haltung_system=hs,
                        produktionsziel=pz,
                        kaufkosten_gesamt=kaufkosten_gesamt
                    )
                    kosten = flaechen_groesse * (daten["bereitstellung"] + daten["tier_kosten"]) + kauf_annuitaet
                    erloes = flaechen_groesse * (bisherige_ertraege_pro_ha + daten["erloes_ha"])
                    bester_netto = max(bester_netto, erloes - kosten)

    return bester_netto


# ==========================================
# HAUPT-APP / TABS
# ==========================================
st.set_page_config(page_title="Moor & BECCS Rechner", layout="wide")

if "moor_step" not in st.session_state:
    st.session_state.moor_step = 2

tab1, tab2, tab3 = st.tabs(["🌱 Moor-Bewirtschaftung", "🏭 BECCS-Berechnung", "📊 10-Jahres-Vergleich"])


# ==========================================
# TAB 1: MOOR-BEWIRTSCHAFTUNG
# ==========================================
with tab1:
    st.header("Moor-Bewirtschaftung (Paludikultur & Tierhaltung)")

    col_in1, col_in2 = st.columns(2)
    with col_in1:
        moor_typ = st.selectbox(
            "Moortyp:",
            ["Niedermoor", "Hochmoor", "Weiß ich nicht"],
            key="moor_typ"
        )
        vorher_nutzung = st.selectbox(
            "Bisherige Nutzung:",
            ["Grünland", "Ackerland", "Brache"],
            key="moor_vorher_nutzung"
        )
        flaechen_groesse = st.number_input(
            "Flächengröße (ha):",
            min_value=0.1,
            value=10.0,
            step=0.5,
            key="moor_flaechen_groesse"
        )
    with col_in2:
        bisherige_ertraege_pro_ha = st.number_input(
            "Bisherige Erträge / Förderungen (€/ha/Jahr):",
            min_value=0.0,
            value=0.0,
            step=50.0,
            key="moor_bisherige_ertraege"
        )
        kaufkosten_gesamt = st.number_input(
            "Einmalige Flächenkauf- / Investitionskosten (€ gesamt):",
            min_value=0.0,
            value=0.0,
            step=500.0,
            key="moor_kaufkosten"
        )
        bewirtschaftung = st.selectbox(
            "Gewünschte Bewirtschaftungsform:",
            [
                "Tierhaltung",
                "Nasswiese",
                "Schilf",
                "Rohrkolben",
                "Rohrglanzgras",
                "Schwarzerle",
                "Torfmoos",
                "Seggen",
                "Photo-Voltaik"
            ],
            key="moor_bewirtschaftung"
        )

    # Initialisierung der Zustandsvariablen
    etablierungs_art = st.session_state.get("moor_etablierung_art_val", "Erstetablierung")
    etablierungs_detail = st.session_state.get("moor_etablierung_detail_val", "Anpflanzung mit Jungpflanzen")
    mahd_zeitpunkt = st.session_state.get("moor_mahd_zeitpunkt_val", "Wintermahd")
    ernteform_biomasse = st.session_state.get("moor_ernteform_val", "Häckselgut")
    schwarzerle_umtrieb = st.session_state.get("moor_schwarzerle_umtrieb_val", "Langumtrieb")
    verwertung = st.session_state.get("moor_verwertung_val", None)
    folge_auswahl = st.session_state.get("moor_folge_val", None)
    unter_folge_auswahl = st.session_state.get("moor_unter_folge_val", None)
    ballen_winter_option = st.session_state.get("moor_ballen_winter_val", "Keine zusätzliche Verarbeitung")
    tier_art = st.session_state.get("moor_tier_art_val", "Wasserbüffel")
    tier_vermarktung_art = st.session_state.get("moor_tier_vermarktung_art_val", "Eigene Flächen (Weide)")
    tier_haltungssystem = st.session_state.get("moor_tier_haltung_val", "Vollweidesystem")
    tier_produktionsziel = st.session_state.get("moor_tier_produktionsziel_val", "Fleisch")
    erntetechnik = st.session_state.get("moor_erntetechnik_val", None)
    transport_geplant = st.session_state.get("moor_transport_geplant_val", "Nein")
    transport_bekannt = st.session_state.get("moor_transport_bekannt_val", "Nein")
    transport_km = st.session_state.get("moor_transport_km_val", 10.0)
    lagerung_geplant = st.session_state.get("moor_lagerung_geplant_val", "Nein")
    lagerung_art = st.session_state.get("moor_lagerung_art_val", "Auf einer freien Fläche mit Abdeckung")

    if st.session_state.moor_step == 2:
        st.markdown("---")
        st.subheader("Detailkonfiguration der Bewirtschaftung")

        mahd_tmp = mahd_zeitpunkt
        ernteform_tmp = ernteform_biomasse
        umtrieb_tmp = schwarzerle_umtrieb
        verwertung_tmp = verwertung
        folge_tmp = folge_auswahl
        unter_folge_tmp = unter_folge_auswahl
        ballen_winter_tmp = ballen_winter_option
        tier_art_tmp = tier_art
        tier_vermarktung_art_tmp = tier_vermarktung_art
        tier_haltung_tmp = tier_haltungssystem
        tier_produktionsziel_tmp = tier_produktionsziel
        erntetechnik_tmp = erntetechnik
        transport_geplant_tmp = transport_geplant
        transport_bekannt_tmp = transport_bekannt
        transport_km_tmp = transport_km
        lagerung_geplant_tmp = lagerung_geplant
        lagerung_art_tmp = lagerung_art

        ist_schilf = (bewirtschaftung == "Schilf")
        ist_rohrkolben = (bewirtschaftung == "Rohrkolben")
        ist_rgg = (bewirtschaftung == "Rohrglanzgras")
        ist_erle = (bewirtschaftung == "Schwarzerle")
        ist_torfmoos = (bewirtschaftung == "Torfmoos")
        hat_opt_highlight = ist_schilf or ist_rohrkolben or ist_rgg
        ballen_endprodukt_gewuenscht = False

        # Fallback-Hilfsfunktionen falls nicht anderweitig im Gesamtprojekt definiert
        if "format_radio_option" not in globals():
            def format_radio_option(opt, beste_opt, aktiv):
                if aktiv and beste_opt is not None and opt == beste_opt:
                    return f"{opt} ⭐ (Empfohlen)"
                return opt

        if "opt_selectbox" not in globals():
            def opt_selectbox(label, options, key, aktiv=False, beste_opt=None, index=0, format_func=None, beste_label=None):
                def _fmt(x):
                    base = format_func(x) if format_func else str(x)
                    if aktiv and beste_opt is not None and x == beste_opt:
                        return f"{base} ⭐ (Empfohlen)"
                    return base
                safe_idx = index if 0 <= index < len(options) else 0
                return st.selectbox(label, options, index=safe_idx, format_func=_fmt, key=key)

        if "beste_option_ermitteln" not in globals():
            def beste_option_ermitteln(options, score_fn):
                best_opt = None
                best_val = -1e18
                for opt in options:
                    val = score_fn(opt)
                    if val > best_val:
                        best_val = val
                        best_opt = opt
                return best_opt, best_val

        # A) Halmgut-Kulturen (Schilf, Rohrkolben, Rohrglanzgras, Seggen)
        if bewirtschaftung in ["Schilf", "Rohrkolben", "Rohrglanzgras", "Seggen"]:
            mahd_tmp = st.radio(
                "Wann soll geerntet werden?",
                ["Wintermahd", "Sommermahd"],
                index=0 if mahd_zeitpunkt != "Sommermahd" else 1,
                key=f"mahd_zeitpunkt_{bewirtschaftung}"
            )
            ernte_opts = ["Häckselgut", "Rundballen", "Quaderballen", "Bunde", "Loses Langgut"]
            if mahd_tmp == "Wintermahd":
                ernte_opts.extend([
                    "Pelletierte Form (mobile Pelletierungsmaschine)",
                    "Brikettierte Form (mobile Brikettierungsmaschine)"
                ])
            ernteform_tmp = st.selectbox(
                "In welcher Form soll die Biomasse geerntet werden?",
                ernte_opts,
                key=f"ernteform_{bewirtschaftung}_{mahd_tmp}"
            )

            # 1) Häckselgut
            if ernteform_tmp == "Häckselgut":
                verwertung_tmp = st.selectbox(
                    "Welche Verwertung für Häckselgut streben Sie an?",
                    ["Energetische Verwertung", "Bau- und Werkstoffe", "Gartenbau und Landwirtschaft"],
                    key=f"haeckselfeld_bereich_{bewirtschaftung}_{mahd_tmp}"
                )
                if verwertung_tmp == "Energetische Verwertung":
                    energie_optionen = ["Direkte Verbrennung", "Pellets und Briketts"]
                    if mahd_tmp == "Sommermahd":
                        energie_optionen.append("Biogasanlage")
                    folge_tmp = st.selectbox(
                        "Welche energetische Verwertung soll erfolgen?",
                        energie_optionen,
                        key=f"haeckselfeld_energie_{bewirtschaftung}_{mahd_tmp}"
                    )
                elif verwertung_tmp == "Bau- und Werkstoffe":
                    if bewirtschaftung == "Schilf" and mahd_tmp == "Sommermahd":
                        stoff_optionen = [
                            "Dämmplatten",
                            "Faserplatten und Biokunststoffe",
                            "Papier- und Kartonherstellung"
                        ]
                    elif bewirtschaftung in ["Rohrkolben", "Rohrglanzgras"] and mahd_tmp == "Sommermahd":
                        stoff_optionen = ["Faserplatten und Biokunststoffe"]
                    else:
                        stoff_optionen = [
                            "Einblasdämmung",
                            "Dämmplatten & Leichtbaumatten",
                            "Zuschlagstoff für Lehm- und Kalkputze",
                            "Faserplatten und Biokunststoffe",
                            "Papier- und Kartonherstellung"
                        ]
                    folge_tmp = st.selectbox(
                        "Welche Verwertung im Bereich Bau- und Werkstoffe soll erfolgen?",
                        stoff_optionen,
                        key=f"haeckselfeld_stoff_{bewirtschaftung}_{mahd_tmp}"
                    )
                elif verwertung_tmp == "Gartenbau und Landwirtschaft":
                    if bewirtschaftung in ["Rohrkolben", "Rohrglanzgras"] and mahd_tmp == "Sommermahd":
                        garten_optionen = ["Torf- und Kompostersatz", "Mulchmaterial"]
                    else:
                        garten_optionen = ["Torf- und Kompostersatz", "Mulchmaterial", "Pflanzenkohle & Aktivkohle"]
                        if mahd_tmp == "Wintermahd":
                            garten_optionen.insert(2, "Tiereinstreu")
                    folge_tmp = st.selectbox(
                        "Welche Nutzung im Bereich Gartenbau und Landwirtschaft soll erfolgen?",
                        garten_optionen,
                        key=f"haeckselfeld_garten_{bewirtschaftung}_{mahd_tmp}"
                    )

            # 2) Rundballen / Quaderballen
            elif ernteform_tmp in ["Rundballen", "Quaderballen"]:
                if mahd_tmp == "Wintermahd":
                    ballen_opt_list = ["Keine zusätzliche Verarbeitung", "Pellets", "Briketts", "Pressen"]
                    ballen_winter_tmp = st.selectbox(
                        "Welche Weiterverarbeitung / Pressung für die Ballen (Wintermahd) ist geplant?",
                        ballen_opt_list,
                        key=f"ballen_winter_opt_{bewirtschaftung}"
                    )
                    if ballen_winter_tmp != "Keine zusätzliche Verarbeitung":
                        ballen_endprodukt_gewuenscht = True
                        verwertung_tmp = ballen_winter_tmp
                        folge_tmp = ballen_winter_tmp

                if not ballen_endprodukt_gewuenscht:
                    if bewirtschaftung == "Rohrkolben":
                        basis_verwertung = (
                            ["Werkstoffe", "Gartenbausubstrate", "Plattformchemikalien"]
                            if mahd_tmp == "Sommermahd"
                            else ["Dämmen und Bauen", "Werkstoffe", "Thermische Verwertung", "Samen", "Fasern", "Gartenbausubstrate", "Einstreu", "Plattformchemikalien"]
                        )
                    elif bewirtschaftung == "Schilf":
                        basis_verwertung = (
                            ["Dämmplatten", "Kultursubstrate", "Plattformchemikalien"]
                            if mahd_tmp == "Sommermahd"
                            else ["Dämmen", "Werkstoffe", "Thermische Verwertung", "Kultursubstrate", "Einstreu", "Bio-Aktivkohle", "Plattformchemikalien"]
                        )
                    elif bewirtschaftung == "Seggen":
                        basis_verwertung = ["Thermische Verwertung", "Pferdeheu", "Einstreu", "Bau- & Dämmstoffe", "Gartenbausubstrate", "Kohle"]
                    else:
                        basis_verwertung = (
                            ["Pferdeheu", "Raufutter", "Proteinkonzentrat", "Bau- & Dämmstoffe"]
                            if mahd_tmp == "Sommermahd"
                            else ["Einstreu", "Thermische Verwertung", "Bau- & Dämmstoffe"]
                        )
                    verwertung_tmp = st.selectbox(
                        f"Welche Verwertung für {ernteform_tmp} streben Sie an?",
                        basis_verwertung,
                        key=f"ballen_verwertung_{bewirtschaftung}_{mahd_tmp}"
                    )

            # 3) Bunde
            elif ernteform_tmp == "Bunde":
                if bewirtschaftung == "Schilf":
                    basis_verwertung = (
                        ["Dämmplatten", "Kultursubstrate", "Plattformchemikalien"]
                        if mahd_tmp == "Sommermahd"
                        else ["Dachreed", "Dämmen", "Werkstoffe", "Thermische Verwertung", "Kultursubstrate", "Einstreu", "Bio-Aktivkohle", "Plattformchemikalien"]
                    )
                elif bewirtschaftung == "Seggen":
                    basis_verwertung = ["Thermische Verwertung", "Pferdeheu", "Einstreu", "Bau- & Dämmstoffe", "Gartenbausubstrate", "Kohle"]
                else:
                    basis_verwertung = (
                        ["Pferdeheu", "Raufutter", "Proteinkonzentrat", "Bau- & Dämmstoffe"]
                        if mahd_tmp == "Sommermahd"
                        else ["Einstreu", "Thermische Verwertung", "Bau- & Dämmstoffe"]
                    )
                verwertung_tmp = st.selectbox(
                    "Welche Verwertung für Bunde streben Sie an?",
                    basis_verwertung,
                    key=f"bunde_verwertung_{bewirtschaftung}_{mahd_tmp}"
                )

            # 4) Loses Langgut
            elif ernteform_tmp == "Loses Langgut":
                verwertung_tmp = st.selectbox(
                    "Wie soll das lose Langgut genutzt werden?",
                    ["Direkte Nutzung", "Weiterverarbeitung"],
                    key=f"langgut_bereich_{bewirtschaftung}_{mahd_tmp}"
                )
                if verwertung_tmp == "Direkte Nutzung":
                    direkt_optionen = (
                        ["Raufutter", "Heu", "Silage", "Dünger", "Mulchmaterial"]
                        if mahd_tmp == "Sommermahd"
                        else ["Heu", "Einstreu", "Dünger", "Mulchmaterial"]
                    )
                    folge_tmp = st.selectbox(
                        "Welche direkte Nutzung soll erfolgen?",
                        direkt_optionen,
                        key=f"langgut_direkt_{bewirtschaftung}_{mahd_tmp}"
                    )
                else:
                    weiter_optionen = (
                        ["Biogassubstrat"]
                        if mahd_tmp == "Sommermahd"
                        else ["Stationäre Pelletieranlage", "Briketts", "Einblasdämmung", "Biogassubstrat", "Pflanzenkohle"]
                    )
                    if bewirtschaftung == "Schilf" and mahd_tmp == "Wintermahd":
                        weiter_optionen.append("Sortierung zu Dachreetbunden")
                    folge_tmp = st.selectbox(
                        "Welche Weiterverarbeitung soll erfolgen?",
                        weiter_optionen,
                        key=f"langgut_weiter_{bewirtschaftung}_{mahd_tmp}"
                    )

            # 5) Pelletierte oder Brikettierte Form
            else:
                pellet_optionen = [
                    "Verbrennen",
                    "Tiereinstreu",
                    "Organischer Dünger",
                    "Torfersatz in Kultursubstraten",
                    "Mulch-Pellets",
                    "Biokunststoffe & Spritzguss",
                    "Faserplatten & Dämmstoffe",
                    "Pflanzenkohle & Aktivkohle",
                    "Papier herstellen"
                ]
                verwertung_tmp = st.selectbox(
                    f"Welche Verwertung für '{ernteform_tmp}' streben Sie an?",
                    pellet_optionen,
                    key=f"pellet_brikett_verwertung_{bewirtschaftung}_{mahd_tmp}"
                )
                folge_tmp = verwertung_tmp

        # B) Schwarzerle
        elif bewirtschaftung == "Schwarzerle":
            umtrieb_tmp = st.radio(
                "Welche Umtriebszeit wählen Sie bei der Schwarzerle?",
                ["Langumtrieb", "Kurzumtrieb"],
                index=0 if schwarzerle_umtrieb != "Kurzumtrieb" else 1,
                key="schwarzerle_umtrieb_art"
            )
            if umtrieb_tmp == "Langumtrieb":
                verwertung_tmp = st.selectbox(
                    "Welche Verwertung streben Sie im Langumtrieb an?",
                    ["Mit Stammholz", "Nur Brenn-/Industrieholz"],
                    key="sel_verwertung_schwarzerle_lang"
                )
            else:
                verwertung_tmp = st.selectbox(
                    "Welche Verwertung steht im Kurzumtrieb zur Verfügung?",
                    ["Industrie-/Brennholz"],
                    key="sel_verwertung_schwarzerle_kurz"
                )

        # C) Torfmoos
        elif bewirtschaftung == "Torfmoos":
            verwertung_tmp = st.selectbox(
                "Was möchten Sie mit Torfmoos tun?",
                [
                    "Kultursubstrate herstellen",
                    "Saatgut ernten",
                    "Verbands- & Hygieneartikel",
                    "Dämm- & Verpackungsmaterial",
                    "Absorptionsmittel & Wasserfilter"
                ],
                key="sel_verwertung_torfmoos"
            )

        # D) Nasswiese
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
                tier_vermarktung_art_tmp = st.selectbox(
                    "Wie erfolgt die Flächen- bzw. Weidenutzung?",
                    ["Eigene Flächen (Weide)", "Vertragsnaturschutz"],
                    key="nasswiese_tier_vermarktung_form"
                )

                # Auf dieser Ebene sind Wasserbüffel, Robustrinder und Wildgatter als Option verfügbar
                tier_art_tmp = st.radio(
                    "Welche Tier- bzw. Haltungsart möchten Sie wählen?",
                    ["Wasserbüffel", "Robustrinder", "Wildgatter"],
                    key="nasswiese_tierart"
                )

                if tier_art_tmp == "Wildgatter":
                    tier_haltung_tmp = st.selectbox(
                        "Welches Weide- bzw. Haltungssystem wird eingesetzt?",
                        ["Vollweidesystem"],
                        key="nasswiese_tierhaltung_system_wildgatter"
                    )
                else:
                    hs_opts = tierhaltung_haltungssysteme_fuer(tier_art_tmp)
                    tier_haltung_tmp = st.selectbox(
                        "Welches Weide- bzw. Haltungssystem wird eingesetzt?",
                        hs_opts,
                        key="nasswiese_tierhaltung_system_tiere"
                    )

                tier_produktionsziel_tmp = st.radio(
                    "Welches Produktionsziel verfolgen Sie?",
                    ["Fleisch", "Zucht"],
                    key="nasswiese_tier_produktionsziel"
                )
                folge_tmp = f"{tier_art_tmp} – {tier_vermarktung_art_tmp} – {tier_haltung_tmp} – {tier_produktionsziel_tmp}"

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

        # E) Tierhaltung (direkt gewählt)
        elif bewirtschaftung == "Tierhaltung":
            verwertung_tmp = "Tierhaltung"

            va_opts = ["Eigene Flächen (Weide)", "Vertragsnaturschutz"]
            beste_va, _ = beste_option_ermitteln(
                va_opts,
                lambda opt: max_netto_fuer_tierhaltung_teilbaum(
                    flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt,
                    vermarktung_art=opt
                )
            )
            tier_vermarktung_art_tmp = opt_selectbox(
                "Wie möchten Sie die Flächen- und Weidenutzung gestalten?",
                va_opts,
                key="tierhaltung_vermarktung_art_direkt",
                aktiv=True,
                beste_opt=beste_va
            )

            # Nach Wahl von Vertragsnaturschutz (oder Eigene Flächen) wird als nächster Schritt abgefragt,
            # welche Tiere bzw. Haltungsart (Wasserbüffel, Robustrinder, Wildgatter) gehalten werden.
            tier_art_opts = ["Wasserbüffel", "Robustrinder", "Wildgatter"]
            beste_ta, _ = beste_option_ermitteln(
                tier_art_opts,
                lambda opt: max_netto_fuer_tierhaltung_teilbaum(
                    flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt,
                    tier_art=opt, vermarktung_art=tier_vermarktung_art_tmp
                )
            )
            tier_art_tmp = st.radio(
                "Welche Tier- bzw. Haltungsart möchten Sie wählen?",
                tier_art_opts,
                format_func=lambda opt: format_radio_option(opt, beste_ta, True),
                key="tierhaltung_art_direkt"
            )

            if tier_art_tmp == "Wildgatter":
                tier_haltung_tmp = opt_selectbox(
                    "Welches Weidesystem soll eingesetzt werden?",
                    ["Vollweidesystem"],
                    key="tierhaltung_system_direkt_Wildgatter",
                    aktiv=True,
                    beste_opt="Vollweidesystem"
                )
            else:
                hs_opts = tierhaltung_haltungssysteme_fuer(tier_art_tmp)
                beste_hs, _ = beste_option_ermitteln(
                    hs_opts,
                    lambda opt: max_netto_fuer_tierhaltung_teilbaum(
                        flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt,
                        tier_art=tier_art_tmp, vermarktung_art=tier_vermarktung_art_tmp, haltung_system=opt
                    )
                )
                tier_haltung_tmp = opt_selectbox(
                    "Welches Weidesystem soll eingesetzt werden?",
                    hs_opts,
                    key="tierhaltung_system_direkt_Tiere",
                    aktiv=True,
                    beste_opt=beste_hs
                )

            pz_opts = ["Fleisch", "Zucht"]
            beste_pz, _ = beste_option_ermitteln(
                pz_opts,
                lambda opt: max_netto_fuer_tierhaltung_teilbaum(
                    flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt,
                    tier_art=tier_art_tmp, vermarktung_art=tier_vermarktung_art_tmp,
                    haltung_system=tier_haltung_tmp, produktionsziel=opt
                )
            )
            tier_produktionsziel_tmp = st.radio(
                "Welches Produktionsziel verfolgen Sie?",
                pz_opts,
                format_func=lambda opt: format_radio_option(opt, beste_pz, True),
                key="tierhaltung_produktionsziel_direkt"
            )
            folge_tmp = f"{tier_art_tmp} – {tier_vermarktung_art_tmp} – {tier_haltung_tmp} – {tier_produktionsziel_tmp}"

        # Allgemeine Folgeabfragen (nur wenn bei Ballen nicht schon eine Weiterverarbeitung gewählt wurde)
        if not ballen_endprodukt_gewuenscht:
            if verwertung_tmp in ["Dämmen und Bauen", "Bau- & Dämmstoffe"]:
                daemm_opts = ["Einblasdämmung", "Dämmmatten", "Dämmplatten", "Plattenwerkstoffe"]
                folge_tmp = st.selectbox(
                    "Welche Dämm- bzw. Bauprodukte möchten Sie herstellen?",
                    daemm_opts,
                    key="folge_daemmung"
                )

            if bewirtschaftung == "Schilf" and verwertung_tmp == "Dämmen":
                folge_tmp = st.selectbox(
                    "Was möchten Sie aus Schilf zum Dämmen herstellen?",
                    ["Dämmplatten", "Putzträger"],
                    key="folge_schilf_daemmen"
                )

            if verwertung_tmp == "Werkstoffe":
                werkstoff_opts = ["Formteile"] if (bewirtschaftung == "Rohrkolben" and mahd_tmp == "Sommermahd") else ["Plattenwerkstoffe", "Formteile"]
                folge_tmp = st.selectbox(
                    "Welche Werkstoffvariante möchten Sie herstellen?",
                    werkstoff_opts,
                    key="folge_werkstoffe"
                )

            if verwertung_tmp == "Thermische Verwertung" and ernteform_tmp != "Häckselgut":
                if bewirtschaftung == "Schilf":
                    thermisch_schilf_optionen = ["Verbrennung", "Ethanol"]
                    if mahd_tmp != "Sommermahd":
                        thermisch_schilf_optionen.extend(["Briketts", "Pellets"])
                    folge_tmp = st.selectbox(
                        "Wie möchten Sie das Schilf thermisch nutzen?",
                        thermisch_schilf_optionen,
                        key=f"folge_thermisch_schilf_{mahd_tmp}"
                    )
                else:
                    folge_tmp = st.selectbox(
                        "Wie möchten Sie die Biomasse thermisch nutzen?",
                        ["Briketts", "Pellets", "Trockenmasse / Direktverbrennung", "Biogas"],
                        key="folge_thermisch"
                    )

            if verwertung_tmp in ["Samen", "Saatgut ernten", "Fasern"]:
                folge_tmp = st.selectbox(
                    "Wie möchten Sie Samen bzw. Fasern nutzen?",
                    [
                        "Samen zur Weitervermehrung nutzen",
                        "Fasern als Füllfaser verwenden",
                        "Fasern als Dämmfaser verwenden"
                    ],
                    key="folge_samen_fasern"
                )

            if bewirtschaftung == "Torfmoos" and verwertung_tmp == "Kultursubstrate herstellen":
                folge_tmp = st.selectbox(
                    "Welches Substrat-Ziel verfolgen Sie bei Torfmoos?",
                    [
                        "Fossiler Weißtorf (Vergleich / Ersatz)",
                        "Spezialsubstrate für die Orchideenzucht"
                    ],
                    key="folge_torfmoos_substrat"
                )

        ist_schilf_ethanol = (
            bewirtschaftung == "Schilf"
            and verwertung_tmp == "Thermische Verwertung"
            and folge_tmp == "Ethanol"
        )
        ist_schilf_biogasanlage = (
            bewirtschaftung == "Schilf"
            and verwertung_tmp == "Energetische Verwertung"
            and folge_tmp == "Biogasanlage"
        )
        keine_ernte_und_kein_transport = ist_schilf_ethanol or ist_schilf_biogasanlage

        ohne_maschinenfrage = (
            (bewirtschaftung == "Schilf" and ernteform_tmp in ["Häckselgut", "Rundballen", "Quaderballen", "Loses Langgut"])
            or bewirtschaftung in ["Rohrkolben", "Rohrglanzgras", "Schwarzerle"]
        )

        ist_tierhaltung = (
            bewirtschaftung == "Tierhaltung"
            or (bewirtschaftung == "Nasswiese" and verwertung_tmp == "Tierhaltung")
        )

        if (
            bewirtschaftung not in ["Photo-Voltaik", "Tierhaltung", "Schwarzerle"]
            and not ist_tierhaltung
            and not keine_ernte_und_kein_transport
            and not ohne_maschinenfrage
        ):
            erntetechnik_tmp = st.selectbox(
                "Wie sieht es mit Erntemaschinen aus?",
                [
                    "Eigene Maschinen vorhanden, die auf der Fläche fahren können",
                    "Zugang zu einem Maschinenring",
                    "Vorhandene Maschinen können angepasst werden",
                    "Spezialtechnik kaufen",
                    "Spezialfirmen beauftragen"
                ],
                key="moor_erntetechnik"
            )

        hat_transport_gut = (
            not keine_ernte_und_kein_transport
            and not ist_erle
            and not ist_tierhaltung
            and (
                ist_torfmoos
                or ist_rohrkolben
                or ist_rgg
                or ernteform_tmp in [
                    "Häckselgut",
                    "Rundballen",
                    "Quaderballen",
                    "Bunde",
                    "Loses Langgut",
                    "Pelletierte Form (mobile Pelletierungsmaschine)",
                    "Brikettierte Form (mobile Brikettierungsmaschine)"
                ]
                or verwertung_tmp == "Dachreed"
                or folge_tmp in [
                    "Sortierung zu Dachreetbunden",
                    "Pellets",
                    "Briketts",
                    "Pellets und Briketts",
                    "Stationäre Pelletieranlage",
                    "Brennstoff-Pellets / Briketts"
                ]
                or unter_folge_tmp in ["Häckselgut", "Ballen"]
            )
        )

        hat_lager_option = (
            bewirtschaftung not in ["Photo-Voltaik", "Tierhaltung", "Schwarzerle"]
            and not ist_tierhaltung
            and (ist_torfmoos or ist_rohrkolben or ist_rgg or ernteform_tmp not in ["Bunde", "Loses Langgut"])
        )

        if hat_transport_gut:
            st.markdown("---")
            st.subheader("Transport")
            transport_geplant_tmp = st.radio(
                "Soll ein Transport vom Hof zur Verwertungsstelle stattfinden?",
                ["Ja", "Nein"],
                index=0 if transport_geplant == "Ja" else 1,
                key="moor_transport_geplant"
            )
            if transport_geplant_tmp == "Ja":
                distanz_optionen = [2.5, 5.0, 10.0, 20.0, 30.0, 50.0, "Weiß ich nicht"]
                km_idx = distanz_optionen.index(transport_km) if transport_km in distanz_optionen else 6
                transport_km_tmp = st.selectbox(
                    "Transportentfernung vom Hof zur Verwertungsstelle (km):",
                    distanz_optionen,
                    index=km_idx,
                    format_func=lambda x: x if isinstance(x, str) else f"{x:g} km",
                    key="moor_transport_km"
                )
                transport_bekannt_tmp = "Nein" if transport_km_tmp == "Weiß ich nicht" else "Ja"
            else:
                transport_bekannt_tmp = "Nein"

        if hat_lager_option:
            st.markdown("---")
            st.subheader("Lagerung")
            lagerung_geplant_tmp = st.radio(
                "Möchten Sie die Produkte lagern?",
                ["Ja", "Nein"],
                index=0 if lagerung_geplant == "Ja" else 1,
                key="moor_lagerung_geplant"
            )
            if lagerung_geplant_tmp == "Ja":
                ist_pellet_oder_brikett = (
                    ernteform_tmp in [
                        "Pelletierte Form (mobile Pelletierungsmaschine)",
                        "Brikettierte Form (mobile Brikettierungsmaschine)"
                    ]
                    or folge_tmp in [
                        "Pellets",
                        "Briketts",
                        "Pellets und Briketts",
                        "Stationäre Pelletieranlage",
                        "Brennstoff-Pellets / Briketts"
                    ]
                    or ballen_winter_tmp in ["Pellets", "Briketts"]
                )
                if ist_pellet_oder_brikett:
                    lager_optionen = ["In einer Halle"]
                elif ernteform_tmp == "Häckselgut":
                    lager_optionen = ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]
                else:
                    lager_optionen = [
                        "In einer Halle",
                        "In einem Altgebäude",
                        "Auf einer freien Fläche mit Abdeckung"
                    ]
                la_idx = lager_optionen.index(lagerung_art) if lagerung_art in lager_optionen else 0
                lagerung_art_tmp = st.selectbox(
                    "Wie sollen die Produkte gelagert werden?",
                    lager_optionen,
                    index=la_idx,
                    key="moor_lagerung_art"
                )

        # Werte in Session State übernehmen
        st.session_state.moor_mahd_zeitpunkt_val = mahd_tmp
        st.session_state.moor_ernteform_val = ernteform_tmp
        st.session_state.moor_schwarzerle_umtrieb_val = umtrieb_tmp
        st.session_state.moor_verwertung_val = verwertung_tmp
        st.session_state.moor_folge_val = folge_tmp
        st.session_state.moor_unter_folge_val = unter_folge_tmp
        st.session_state.moor_ballen_winter_val = ballen_winter_tmp
        st.session_state.moor_tier_art_val = tier_art_tmp
        st.session_state.moor_tier_vermarktung_art_val = tier_vermarktung_art_tmp
        st.session_state.moor_tier_haltung_val = tier_haltung_tmp
        st.session_state.moor_tier_produktionsziel_val = tier_produktionsziel_tmp
        st.session_state.moor_erntetechnik_val = erntetechnik_tmp
        st.session_state.moor_transport_geplant_val = transport_geplant_tmp
        st.session_state.moor_transport_bekannt_val = transport_bekannt_tmp
        st.session_state.moor_transport_km_val = transport_km_tmp
        st.session_state.moor_lagerung_geplant_val = lagerung_geplant_tmp
        st.session_state.moor_lagerung_art_val = lagerung_art_tmp

        mahd_zeitpunkt = mahd_tmp
        ernteform_biomasse = ernteform_tmp
        schwarzerle_umtrieb = umtrieb_tmp
        verwertung = verwertung_tmp
        folge_auswahl = folge_tmp
        unter_folge_auswahl = unter_folge_tmp
        ballen_winter_option = ballen_winter_tmp
        tier_art = tier_art_tmp
        tier_vermarktung_art = tier_vermarktung_art_tmp
        tier_haltungssystem = tier_haltung_tmp
        tier_produktionsziel = tier_produktionsziel_tmp
        erntetechnik = erntetechnik_tmp
        transport_geplant = transport_geplant_tmp
        transport_bekannt = transport_bekannt_tmp
        transport_km = transport_km_tmp
        lagerung_geplant = lagerung_geplant_tmp
        lagerung_art = lagerung_art_tmp

    # ==========================================
    # BERECHNUNGSLOGIK MOOR (IMMER AKTUELL)
    # ==========================================
    moor_basis_co2 = {
        "Hochmoor": 28.0,
        "Niedermoor": 24.0,
        "Weiß ich nicht": 22.0
    }[moor_typ]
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
            kaufkosten_gesamt=kaufkosten_gesamt
        )
        kosten_bauer_jahr = (
            flaechen_groesse * (tier_daten["bereitstellung"] + tier_daten["tier_kosten"])
            + kauf_annuitaet_jahr
        )
        kosten_volk_jahr = (
            flaechen_groesse * (850.0 + tier_daten["bereitstellung"] + tier_daten["tier_kosten"])
            + kauf_annuitaet_jahr
        )
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + tier_daten["erloes_ha"])
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr

    elif bewirtschaftung == "Schwarzerle":
        if schwarzerle_umtrieb == "Langumtrieb":
            erle_kosten_ha = 380.0
            erle_erloes_ha = 650.0 if verwertung == "Mit Stammholz" else 420.0
        else:
            erle_kosten_ha = 310.0
            erle_erloes_ha = 390.0
        kosten_bauer_jahr = flaechen_groesse * erle_kosten_ha + kauf_annuitaet_jahr
        kosten_volk_jahr = flaechen_groesse * (850.0 + erle_kosten_ha) + kauf_annuitaet_jahr
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + erle_erloes_ha)
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr

    else:
        if bewirtschaftung == "Schilf" and ernteform_biomasse == "Loses Langgut":
            if etablierungs_art == "Erstetablierung":
                etablierung_kosten_pro_ha_jahr = (
                    680.00 if etablierungs_detail == "Anpflanzung mit Jungpflanzen" else 410.00
                )
            else:
                etablierung_kosten_pro_ha_jahr = 380.00
            laufende_kosten_pro_ha_jahr = 0.0
        elif bewirtschaftung == "Schilf":
            if etablierungs_art == "Erstetablierung":
                etablierung_kosten_pro_ha_jahr = (
                    378.50 if etablierungs_detail == "Anpflanzung mit Jungpflanzen" else 247.22
                )
            else:
                etablierung_kosten_pro_ha_jahr = 224.00
            laufende_kosten_pro_ha_jahr = 693.75
        else:
            if etablierungs_art == "Erstetablierung":
                etablierung_kosten_pro_ha_jahr = (
                    450.0 if etablierungs_detail == "Anpflanzung mit Jungpflanzen" else 250.0
                )
            elif etablierungs_art == "Natürliche Sukzession":
                etablierung_kosten_pro_ha_jahr = 80.0
            else:
                etablierung_kosten_pro_ha_jahr = 0.0
            laufende_kosten_pro_ha_jahr = 0.0

        sonderkosten_schilf_pro_ha_jahr = 0.0
        entfaellt_ernte_und_transport = False
        if bewirtschaftung == "Schilf" and verwertung == "Thermische Verwertung" and folge_auswahl == "Ethanol":
            sonderkosten_schilf_pro_ha_jahr = 2387.00
            entfaellt_ernte_und_transport = True
        elif bewirtschaftung == "Schilf" and verwertung == "Energetische Verwertung" and folge_auswahl == "Biogasanlage":
            sonderkosten_schilf_pro_ha_jahr = 1900.00
            entfaellt_ernte_und_transport = True

        if entfaellt_ernte_und_transport or (bewirtschaftung == "Schilf" and ernteform_biomasse == "Loses Langgut"):
            erntekosten_pro_ha_jahr = 0.0
        elif bewirtschaftung == "Schilf":
            if ernteform_biomasse in ["Rundballen", "Quaderballen", "Häckselgut"]:
                erntekosten_pro_ha_jahr = 410.00
            elif ernteform_biomasse == "Bunde":
                erntekosten_pro_ha_jahr = 640.00
            elif ernteform_biomasse == "Pelletierte Form (mobile Pelletierungsmaschine)":
                erntekosten_pro_ha_jahr = 2719.43 if mahd_zeitpunkt == "Sommermahd" else 1759.10
            else:
                erntekosten_pro_ha_jahr = 350.00
        else:
            if ernteform_biomasse == "Pelletierte Form (mobile Pelletierungsmaschine)":
                erntekosten_pro_ha_jahr = 2719.43 if mahd_zeitpunkt == "Sommermahd" else 1759.10
            else:
                erntekosten_pro_ha_jahr = {
                    None: 120.0,
                    "Eigene Maschinen vorhanden, die auf der Fläche fahren können": 150.0,
                    "Zugang zu einem Maschinenring": 220.0,
                    "Vorhandene Maschinen können angepasst werden": 260.0,
                    "Spezialtechnik kaufen": 420.0,
                    "Spezialfirmen beauftragen": 480.0
                }.get(erntetechnik, 120.0)

        if ernteform_biomasse in ["Rundballen", "Quaderballen"] and mahd_zeitpunkt == "Wintermahd":
            erntekosten_pro_ha_jahr += {
                "Pellets": 569.97,
                "Briketts": 588.00,
                "Pressen": 392.00
            }.get(ballen_winter_option, 0.0)

        ist_mobile_pellet_oder_brikett = ernteform_biomasse in [
            "Pelletierte Form (mobile Pelletierungsmaschine)",
            "Brikettierte Form (mobile Brikettierungsmaschine)"
        ]
        endprodukt_kosten_pro_ha_jahr = 0.0
        if not ist_mobile_pellet_oder_brikett:
            if (
                folge_auswahl in ["Pellets", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]
                or ballen_winter_option == "Pellets"
            ):
                endprodukt_kosten_pro_ha_jahr = 1000.00
            elif folge_auswahl in ["Briketts"] or ballen_winter_option == "Briketts":
                endprodukt_kosten_pro_ha_jahr = 800.00
            elif (
                folge_auswahl in ["Formteile", "Plattenwerkstoffe", "Faserplatten und Biokunststoffe"]
                or verwertung in ["Werkstoffe", "Faserplatten & Dämmstoffe"]
            ):
                endprodukt_kosten_pro_ha_jahr = 920.00
            elif folge_auswahl == "Biokunststoffe" or verwertung == "Biokunststoffe":
                endprodukt_kosten_pro_ha_jahr = 1280.00
            elif (
                folge_auswahl in ["Einblasdämmung", "Dämmmatten", "Dämmstoffe (Einblasdämmung / Dämmmatten)"]
                or verwertung == "Dämm- und Baustoffe"
            ):
                endprodukt_kosten_pro_ha_jahr = 11200.00

        transport_kosten_pro_ha_jahr = 0.0
        if not entfaellt_ernte_und_transport and transport_geplant == "Ja":
            ist_pellet_brikett_produkt = (
                ist_mobile_pellet_oder_brikett
                or folge_auswahl in [
                    "Pellets",
                    "Briketts",
                    "Pellets und Briketts",
                    "Stationäre Pelletieranlage",
                    "Brennstoff-Pellets / Briketts"
                ]
                or ballen_winter_option in ["Pellets", "Briketts"]
            )
            ist_dachschilf_bunde_langgut = (
                verwertung == "Dachreed"
                or folge_auswahl == "Sortierung zu Dachreetbunden"
                or ernteform_biomasse in ["Bunde", "Loses Langgut"]
            )

            if ernteform_biomasse == "Häckselgut":
                if mahd_zeitpunkt == "Sommermahd":
                    transport_kosten_pro_ha_jahr = {
                        2.5: 137.87, 5.0: 165.14, 10.0: 221.19, 20.0: 331.79, 30.0: 443.90, 50.0: 666.60
                    }.get(transport_km, 387.85) if transport_bekannt == "Ja" else 387.85
                else:
                    transport_kosten_pro_ha_jahr = {
                        2.5: 89.18, 5.0: 106.82, 10.0: 143.08, 20.0: 214.62, 30.0: 287.14, 50.0: 431.20
                    }.get(transport_km, 250.88) if transport_bekannt == "Ja" else 250.88
            elif ist_dachschilf_bunde_langgut:
                if mahd_zeitpunkt == "Sommermahd":
                    if flaechen_groesse >= 2.5:
                        transport_kosten_pro_ha_jahr = {
                            2.5: 89.39, 5.0: 99.99, 10.0: 122.72, 20.0: 166.65, 30.0: 212.10, 50.0: 299.997
                        }.get(transport_km, 189.76) if transport_bekannt == "Ja" else 189.76
                    else:
                        transport_kosten_pro_ha_jahr = {
                            2.5: 212.10, 5.0: 236.34, 10.0: 284.82, 20.0: 383.30, 30.0: 480.26, 50.0: 677.21
                        }.get(transport_km, 431.78) if transport_bekannt == "Ja" else 431.78
                else:
                    if flaechen_groesse >= 2.5:
                        transport_kosten_pro_ha_jahr = {
                            2.5: 57.82, 5.0: 64.68, 10.0: 79.38, 20.0: 107.80, 30.0: 137.20, 50.0: 194.04
                        }.get(transport_km, 122.50) if transport_bekannt == "Ja" else 122.50
                    else:
                        transport_kosten_pro_ha_jahr = {
                            2.5: 137.20, 5.0: 152.88, 10.0: 184.24, 20.0: 247.94, 30.0: 310.66, 50.0: 438.06
                        }.get(transport_km, 279.30) if transport_bekannt == "Ja" else 279.30
            elif ist_pellet_brikett_produkt and mahd_zeitpunkt == "Wintermahd":
                transport_kosten_pro_ha_jahr = {
                    2.5: 22.54, 5.0: 26.46, 10.0: 33.32, 20.0: 47.04, 30.0: 59.78, 50.0: 87.22
                }.get(transport_km, 53.41) if transport_bekannt == "Ja" else 53.41
            elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
                if mahd_zeitpunkt == "Sommermahd":
                    transport_kosten_pro_ha_jahr = {
                        2.5: 86.36, 5.0: 98.48, 10.0: 119.69, 20.0: 163.62, 30.0: 207.56, 50.0: 296.94
                    }.get(transport_km, 185.59) if transport_bekannt == "Ja" else 185.59
                else:
                    transport_kosten_pro_ha_jahr = {
                        2.5: 55.86, 5.0: 63.70, 10.0: 77.42, 20.0: 105.84, 30.0: 134.26, 50.0: 192.08
                    }.get(transport_km, 120.05) if transport_bekannt == "Ja" else 120.05
            elif transport_bekannt == "Ja" and isinstance(transport_km, (int, float)):
                transport_kosten_pro_ha_jahr = transport_km * 3.5
            else:
                transport_kosten_pro_ha_jahr = 70.0

        lager_kosten_pro_ha_jahr = 0.0
        if lagerung_geplant == "Ja" and ernteform_biomasse not in ["Bunde", "Loses Langgut"]:
            ist_pellet_brikett_lager = (
                ist_mobile_pellet_oder_brikett
                or folge_auswahl in [
                    "Pellets",
                    "Briketts",
                    "Pellets und Briketts",
                    "Stationäre Pelletieranlage",
                    "Brennstoff-Pellets / Briketts"
                ]
                or ballen_winter_option in ["Pellets", "Briketts"]
            )
            if ist_pellet_brikett_lager:
                if lagerung_art == "In einer Halle":
                    lager_kosten_pro_ha_jahr = 178.01 if mahd_zeitpunkt == "Sommermahd" else 115.15
            elif ernteform_biomasse == "Häckselgut":
                if mahd_zeitpunkt == "Sommermahd":
                    lager_kosten_pro_ha_jahr = {"In einer Halle": 227.25, "Auf einer freien Fläche mit Abdeckung": 86.36}.get(lagerung_art, 0.0)
                else:
                    lager_kosten_pro_ha_jahr = {"In einer Halle": 147.00, "Auf einer freien Fläche mit Abdeckung": 55.86}.get(lagerung_art, 0.0)
            elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
                if mahd_zeitpunkt == "Sommermahd":
                    lager_kosten_pro_ha_jahr = {"In einer Halle": 386.33, "In einem Altgebäude": 166.65, "Auf einer freien Fläche mit Abdeckung": 80.30}.get(lagerung_art, 0.0)
                else:
                    lager_kosten_pro_ha_jahr = {"In einer Halle": 249.90, "In einem Altgebäude": 107.80, "Auf einer freien Fläche mit Abdeckung": 51.94}.get(lagerung_art, 0.0)
            else:
                lager_kosten_pro_ha_jahr = {"In einer Halle": 120.0, "In einem Altgebäude": 65.0, "Auf einer freien Fläche mit Abdeckung": 35.0}.get(lagerung_art, 0.0)

        kosten_bauer_jahr = (
            flaechen_groesse * (
                etablierung_kosten_pro_ha_jahr
                + laufende_kosten_pro_ha_jahr
                + sonderkosten_schilf_pro_ha_jahr
                + erntekosten_pro_ha_jahr
                + endprodukt_kosten_pro_ha_jahr
                + transport_kosten_pro_ha_jahr
                + lager_kosten_pro_ha_jahr
            )
            + kauf_annuitaet_jahr
        )

        kosten_volk_jahr = (
            flaechen_groesse * 850.0
            + flaechen_groesse * (
                etablierung_kosten_pro_ha_jahr
                + laufende_kosten_pro_ha_jahr
                + sonderkosten_schilf_pro_ha_jahr
                + endprodukt_kosten_pro_ha_jahr
            )
            + kauf_annuitaet_jahr
        )

        nutzung_erloes_pro_ha_jahr = {
            "Rohrglanzgras": 950.0,
            "Schwarzerle": 232.0,
            "Nasswiese": 750.0,
            "Schilf": 1050.0,
            "Rohrkolben": 1150.0,
            "Torfmoos": 1400.0,
            "Tierhaltung": 900.0,
            "Photo-Voltaik": 2200.0,
            "Seggen": 700.0
        }.get(bewirtschaftung, 850.0)

        if bewirtschaftung == "Schilf":
            ist_sommer = (mahd_zeitpunkt == "Sommermahd")
            if verwertung == "Dachreed" or folge_auswahl == "Sortierung zu Dachreetbunden":
                nutzung_erloes_pro_ha_jahr = 4704.00
            elif verwertung == "Dämmplatten" or folge_auswahl in ["Dämmplatten", "Dämmplatten & Leichtbaumatten"]:
                nutzung_erloes_pro_ha_jahr = 4410.00
            elif folge_auswahl in ["Einblasdämmung", "Dämmmatten"]:
                nutzung_erloes_pro_ha_jahr = 13600.00
            elif folge_auswahl == "Putzträger":
                nutzung_erloes_pro_ha_jahr = 1750.00
            elif folge_auswahl == "Zuschlagstoff für Lehm- und Kalkputze":
                nutzung_erloes_pro_ha_jahr = 1400.00
            elif folge_auswahl == "Papier- und Kartonherstellung" or verwertung == "Papier herstellen":
                nutzung_erloes_pro_ha_jahr = 1127.00
            elif folge_auswahl in ["Plattenwerkstoffe", "Faserplatten und Biokunststoffe"] or verwertung == "Faserplatten & Dämmstoffe":
                nutzung_erloes_pro_ha_jahr = 632.50 if ist_sommer else 2400.00
            elif folge_auswahl == "Formteile":
                nutzung_erloes_pro_ha_jahr = 715.00 if ist_sommer else 1440.00
            elif (
                ist_mobile_pellet_oder_brikett
                or folge_auswahl in [
                    "Pellets",
                    "Briketts",
                    "Pellets und Briketts",
                    "Stationäre Pelletieranlage",
                    "Brennstoff-Pellets / Briketts"
                ]
                or ballen_winter_option in ["Pellets", "Briketts"]
            ):
                nutzung_erloes_pro_ha_jahr = 2100.00
            elif verwertung == "Thermische Verwertung" and folge_auswahl == "Verbrennung":
                if ernteform_biomasse == "Häckselgut":
                    nutzung_erloes_pro_ha_jahr = 1430.80
                elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
                    nutzung_erloes_pro_ha_jahr = 950.60 if etablierungs_art == "Erstetablierung" else 676.20
            elif folge_auswahl == "Heu":
                nutzung_erloes_pro_ha_jahr = 211.50 if ist_sommer else 395.25
            elif folge_auswahl in ["Biogasproduktion", "Biogassubstrat", "Biogasanlage", "Biogas"]:
                nutzung_erloes_pro_ha_jahr = 100.00
            elif verwertung in ["Kultursubstrate", "Torfersatz in Kultursubstraten"]:
                nutzung_erloes_pro_ha_jahr = 375.00 if ist_sommer else 1200.00
            elif folge_auswahl == "Torf- und Kompostersatz":
                nutzung_erloes_pro_ha_jahr = 275.00 if ist_sommer else 480.00
            elif folge_auswahl == "Mulchmaterial" or verwertung == "Mulch-Pellets":
                nutzung_erloes_pro_ha_jahr = 225.00 if ist_sommer else 720.00
            elif verwertung in ["Einstreu", "Tiereinstreu"] or folge_auswahl in ["Einstreu", "Tiereinstreu"]:
                nutzung_erloes_pro_ha_jahr = 720.00
            elif folge_auswahl in ["Raufutter", "Silage"] or verwertung == "Raufutterersatz":
                nutzung_erloes_pro_ha_jahr = 500.00
            elif folge_auswahl == "Dünger" or verwertung == "Organischer Dünger":
                nutzung_erloes_pro_ha_jahr = 300.00 if ist_sommer else 160.00

        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + nutzung_erloes_pro_ha_jahr)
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

    beccs_technologie = st.selectbox(
        "Technologie zur CO₂-Abscheidung:",
        ["Aminwäsche (Post-Combustion)", "Oxyfuel-Verfahren", "Druckwechseladsorption (PSA)"],
        key="beccs_tech"
    )
    bauflaeche = st.number_input(
        "Baufläche der BECCS-Anlage (m²):",
        min_value=0.0,
        value=2500.0,
        step=100.0,
        key="beccs_flaeche"
    )
    biomasse_herkunft = st.selectbox(
        "Herkunft der Biomasse:",
        ["Regional (< 50 km)", "National (50 - 200 km)", "International (> 200 km)"],
        key="beccs_herkunft"
    )
    biomasse_art = st.selectbox(
        "Woraus besteht die Biomasse (Zusammensetzung):",
        ["Forstrestholz / Altholz", "Landwirtschaftliche Reststoffe (Stroh)", "Spezielle Energiepflanzen (Miscanthus)"],
        key="beccs_art"
    )
    biomasse_menge = st.number_input(
        "Biomasse-Einsatz (t/Jahr):",
        min_value=0.0,
        value=5000.0,
        step=100.0,
        key="beccs_biomasse"
    )
    abscheide_grad = st.slider(
        "CO₂-Abscheidegrad (%):",
        min_value=50,
        max_value=100,
        value=90,
        key="beccs_grad"
    )
    co2_preis = st.number_input(
        "Aktueller CO₂-Zertifikatspreis (€/t CO₂):",
        min_value=0.0,
        value=120.0,
        step=5.0,
        key="beccs_preis"
    )

    tech_kosten_faktor = {
        "Aminwäsche (Post-Combustion)": 90.0,
        "Oxyfuel-Verfahren": 110.0,
        "Druckwechseladsorption (PSA)": 80.0
    }[beccs_technologie]

    herkunft_faktor = {
        "Regional (< 50 km)": 10.0,
        "National (50 - 200 km)": 25.0,
        "International (> 200 km)": 50.0
    }[biomasse_herkunft]

    biomasse_faktor = {
        "Forstrestholz / Altholz": 15.0,
        "Landwirtschaftliche Reststoffe (Stroh)": 20.0,
        "Spezielle Energiepflanzen (Miscanthus)": 40.0
    }[biomasse_art]

    flaechen_kosten_jahr = bauflaeche * 15.0
    co2_abgeschieden = biomasse_menge * 1.2 * (abscheide_grad / 100)

    if co2_abgeschieden > 0:
        gesamtkosten_jahr_beccs = (tech_kosten_faktor + herkunft_faktor + biomasse_faktor) * co2_abgeschieden + flaechen_kosten_jahr
        kosten_pro_tonne_beccs = gesamtkosten_jahr_beccs / co2_abgeschieden
    else:
        gesamtkosten_jahr_beccs = 0.0
        kosten_pro_tonne_beccs = 0.0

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

    moor_bauer_ertraege_10j = [netto_ertrag_moor * j for j in jahre]
    moor_volk_kosten_10j = [kosten_volk_jahr * j for j in jahre]
    beccs_firma_kosten_10j = [gesamtkosten_jahr_beccs * j for j in jahre]
    beccs_volk_kosten_10j = [beccs_volk_kosten_jahr * j for j in jahre]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=jahre,
        y=moor_bauer_ertraege_10j,
        mode="lines",
        name="Moor: Erträge Bauern",
        line=dict(color="green", dash="dash")
    ))

    fig.add_trace(go.Scatter(
        x=jahre,
        y=moor_volk_kosten_10j,
        mode="lines",
        name="Moor: Kosten Volkswirtschaft",
        line=dict(color="green", dash="solid")
    ))

    fig.add_trace(go.Scatter(
        x=jahre,
        y=beccs_firma_kosten_10j,
        mode="lines",
        name="BECCS: Kosten Firma",
        line=dict(color="blue", dash="dash")
    ))

    fig.add_trace(go.Scatter(
        x=jahre,
        y=beccs_volk_kosten_10j,
        mode="lines",
        name="BECCS: Kosten Volkswirtschaft",
        line=dict(color="blue", dash="solid")
    ))

    fig.update_layout(
        title="Entwicklung über 10 Jahre (€)",
        xaxis_title="Jahre",
        yaxis_title="Euro (€)",
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)
