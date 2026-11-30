import json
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
            unsafe_allow_html=True,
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


TIERHALTUNG_EINSTIEG_OPTIONEN = ["Wasserbüffel", "Robustrinder", "Wildgatter"]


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
    mit_vertragsnaturschutz=True,
):
    ta = tier_art or "Wasserbüffel"
    va = vermarktung_art or ta
    hs = haltung_system or "Teilweidesystem"
    pz = produktionsziel or "Fleisch"
    bereitstellung_ha = 547.50
    if va == "Wildgatter" or ta == "Wildgatter":
        hs = "Vollweidesystem"
        tier_kosten_ha = 787.00 if pz == "Zucht" else 997.00
        markterloes_ha = 620.00 if pz == "Zucht" else 950.00
        vns_erloes_ha = 450.00 if mit_vertragsnaturschutz else 0.0
    else:
        vns_erloes_ha = (600.00 if hs == "Teilweidesystem" else 450.00) if mit_vertragsnaturschutz else 0.0
        if hs == "Teilweidesystem":
            if ta == "Wasserbüffel":
                tier_kosten_ha = 1211.00 if pz == "Zucht" else 1536.00
                markterloes_ha = 920.00 if pz == "Zucht" else 1450.00
            else:
                tier_kosten_ha = 831.00 if pz == "Zucht" else 1126.00
                markterloes_ha = 820.00 if pz == "Zucht" else 1320.00
        else:
            if ta == "Wasserbüffel":
                tier_kosten_ha = 921.00 if pz == "Zucht" else 1201.00
                markterloes_ha = 790.00 if pz == "Zucht" else 1250.00
            else:
                tier_kosten_ha = 596.00 if pz == "Zucht" else 856.00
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
        "netto_gesamt": netto_gesamt,
    }


def max_netto_fuer_tierhaltung_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    einstieg_art=None,
    tier_art=None,
    haltung_system=None,
    produktionsziel=None,
    mit_vertragsnaturschutz=None,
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
                            flaechen_groesse,
                            bisherige_ertraege_pro_ha,
                            ta,
                            ea,
                            hs,
                            pz,
                            kaufkosten_gesamt,
                            vns,
                        )["netto_gesamt"]
                        if bester_netto is None or netto > bester_netto:
                            bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


def render_tierhaltung_auswahl(prefix, flaeche, ertrag, kaufkosten, aktiv=True):
    beste_einstieg, _ = beste_option_ermitteln(
        TIERHALTUNG_EINSTIEG_OPTIONEN,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(flaeche, ertrag, kaufkosten, einstieg_art=opt),
    )
    einstieg_val = opt_selectbox(
        "Tierart bzw. Nutzungsform wählen:",
        TIERHALTUNG_EINSTIEG_OPTIONEN,
        key=f"{prefix}_einstieg_art",
        aktiv=aktiv,
        beste_opt=beste_einstieg,
    )
    tier_val = einstieg_val
    beste_vns_wahl, _ = beste_option_ermitteln(
        ["Ja", "Nein"],
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten, einstieg_art=einstieg_val, tier_art=tier_val, mit_vertragsnaturschutz=(opt == "Ja")
        ),
    )
    vns_wahl_str = st.radio(
        "Vertragsnaturschutz mit einbeziehen?",
        ["Ja", "Nein"],
        format_func=lambda opt: format_radio_option(opt, beste_vns_wahl, aktiv),
        key=f"{prefix}_mit_vns",
    )
    mit_vns_val = vns_wahl_str == "Ja"
    hs_opts = tierhaltung_haltungssysteme_fuer(einstieg_val)
    beste_hs, _ = beste_option_ermitteln(
        hs_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche,
            ertrag,
            kaufkosten,
            einstieg_art=einstieg_val,
            tier_art=tier_val,
            haltung_system=opt,
            mit_vertragsnaturschutz=mit_vns_val,
        ),
    )
    hs_val = opt_selectbox(
        "Welches Weide- bzw. Haltungssystem soll eingesetzt werden?",
        hs_opts,
        key=f"{prefix}_haltung_{einstieg_val}",
        aktiv=aktiv,
        beste_opt=beste_hs,
    )
    pz_opts = ["Fleisch", "Zucht"]
    beste_pz, _ = beste_option_ermitteln(
        pz_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche,
            ertrag,
            kaufkosten,
            einstieg_art=einstieg_val,
            tier_art=tier_val,
            haltung_system=hs_val,
            produktionsziel=opt,
            mit_vertragsnaturschutz=mit_vns_val,
        ),
    )
    pz_val = st.radio(
        "Welches Produktionsziel verfolgen Sie?",
        pz_opts,
        format_func=lambda opt: format_radio_option(opt, beste_pz, aktiv),
        key=f"{prefix}_produktionsziel",
    )
    vns_label = " + Vertragsnaturschutz" if mit_vns_val else ""
    folge_label = f"{tier_val}{vns_label} – {hs_val} – {pz_val}"
    return {
        "einstieg_art": einstieg_val,
        "tier_art": tier_val,
        "mit_vertragsnaturschutz": mit_vns_val,
        "haltung_system": hs_val,
        "produktionsziel": pz_val,
        "folge": folge_label,
    }


SEGGEN_ETAB_KOSTEN = {"Natürliche Sukzession": 85.0, "Saat": 165.0, "Anpflanzung": 365.0}
SEGGEN_ETAB_FAKTOR = {"Anpflanzung": 1.0, "Saat": 0.92, "Natürliche Sukzession": 0.78}
SEGGEN_VERWERTUNG_BASIS = {
    "Gepresste Ballen (Feldrand -> Verbrennung / Industrie)": (691.00, 650.25, "ballen"),
    "Stroh-Ersatz / Einstreu (gehächselt / Ballen)": (729.25, 688.50, "ballen"),
    "Heu / Extensiv-Raufutter (nur Frühschnitt-Ballen)": (706.00, 650.25, "ballen"),
    "Silage / Biogas-Substrat (Frischmahd & Silieren)": (539.75, 321.30, "haeck_gross"),
    "Direkte Verbrennung (Ballen / Häcksel im Halmgut-Heizwerk)": (691.00, 612.00, "ballen"),
    "Stationäre Pellets (Brennstoff / Einstreu)": (829.92, 1109.25, "pellets"),
    "Mobile Pellets (Pelletierung am Feldrand)": (1758.17, 1109.25, "pellets"),
    "Briketts (Heizbriketts)": (844.00, 994.50, "pellets"),
    "Einblasdämmung / Dämmplatten (Faseraufschluss)": (1226.50, 1683.00, "ballen"),
    "Lehmbau-Zuschlagstoff (kurz gehäckselt / getrocknet)": (805.75, 918.00, "haeck_gross"),
    "Papier & Kartonage (aufbereiteter Zellstoff)": (1341.25, 1759.50, "ballen"),
    "Einweggeschirr / Formfaser (inkl. Presswerk)": (3139.00, 4743.00, "ballen"),
    "Bio- / Aktivkohle (Pyrolyse, ~2,07 t Kohle/ha)": (1609.00, 1836.00, "kohle"),
    "Gartenbau-Substrat / Torfersatz (Kompost / Extrusion)": (998.75, 1185.75, "haeck_gross"),
    "Bioraffinerie / Plattformchemikalien (Biokunststoffe)": (2108.00, 2142.00, "pellets"),
}
SEGGEN_TRANSPORT_MATRIZEN = {
    "haeck_gross": {5.0: 83.39, 10.0: 111.69, 20.0: 167.53, 30.0: 224.15, 50.0: 336.60},
    "haeck_klein": {5.0: 188.96, 10.0: 250.16, 20.0: 374.08, 30.0: 498.01, 50.0: 745.11},
    "ballen": {5.0: 49.73, 10.0: 60.44, 20.0: 82.62, 30.0: 104.80, 50.0: 118.73},
    "pellets": {5.0: 20.66, 10.0: 26.01, 20.0: 36.72, 30.0: 46.66, 50.0: 68.09},
    "kohle": {5.0: 7.88, 10.0: 9.95, 20.0: 13.85, 30.0: 17.59, 50.0: 25.86},
}


def seggen_lager_optionen_fuer_gruppe(gruppe):
    if gruppe == "ballen":
        return ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
    if gruppe in ["pellets", "kohle"]:
        return ["In einer Halle"]
    return ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]


def seggen_lager_kosten_basis(gruppe, lager_art):
    if not lager_art:
        return 0.0
    if gruppe == "ballen":
        return {"In einer Halle": 195.08, "In einem Altgebäude": 84.15, "Auf einer freien Fläche mit Abdeckung": 40.55}.get(lager_art, 0.0)
    if gruppe == "pellets":
        return {"In einer Halle": 89.89}.get(lager_art, 0.0)
    if gruppe == "kohle":
        return {"In einer Halle": 28.92}.get(lager_art, 0.0)
    return {"In einer Halle": 114.75, "Auf einer freien Fläche mit Abdeckung": 43.61}.get(lager_art, 0.0)


def berechne_seggen_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etab_art,
    folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    ea = etab_art if etab_art in SEGGEN_ETAB_KOSTEN else "Natürliche Sukzession"
    faktor = SEGGEN_ETAB_FAKTOR[ea]
    etab_kost = SEGGEN_ETAB_KOSTEN[ea]
    k_prod, e_basis, grp = SEGGEN_VERWERTUNG_BASIS.get(folge, (710.00, 552.50, "ballen"))
    t_basis = 0.0
    if transport_gewuenscht == "Ja":
        t_map = SEGGEN_TRANSPORT_MATRIZEN.get(grp, SEGGEN_TRANSPORT_MATRIZEN["ballen"])
        t_basis = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
    l_basis = seggen_lager_kosten_basis(grp, lager_art) if lagerung_geplant == "Ja" else 0.0
    t_kost = t_basis * faktor
    l_kost = l_basis * faktor
    erloes_ha = e_basis * faktor
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = etab_kost + k_prod + t_kost + l_kost + kauf_ann_ha
    kosten_volk_ha = 850.0 + etab_kost + k_prod + l_kost + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
        "gruppe": grp,
    }


TORFMOOS_STANDORTE = {
    "Abgetrocknetes Moor": {
        "etab_ha": 9000.0,
        "weisstorf_erloes": 925.00,
        "orchidee_erloes": 4125.00,
        "saatgut_erloes": 30000.0,
        "verband_kosten_20j": 3482.75,
        "verband_kosten_dir": 12032.75,
        "verband_erloes": 9000.00,
        "absorp_kosten_20j": 2282.75,
        "absorp_kosten_dir": 10832.75,
        "absorp_erloes": 4500.00,
        "substrat_kosten_20j": 1702.00,
        "substrat_kosten_dir": 10252.00,
        "substrat_erloes": 4050.00,
    },
    "Ehemaliges Moorgrasland": {
        "etab_ha": 5000.0,
        "weisstorf_erloes": 809.38,
        "orchidee_erloes": 3300.00,
        "saatgut_erloes": 26250.00,
        "verband_kosten_20j": 3282.75,
        "verband_kosten_dir": 8032.75,
        "verband_erloes": 9500.00,
        "absorp_kosten_20j": 2082.75,
        "absorp_kosten_dir": 6832.75,
        "absorp_erloes": 4750.00,
        "substrat_kosten_20j": 1502.00,
        "substrat_kosten_dir": 6252.00,
        "substrat_erloes": 4275.00,
    },
    "Schwimmende Matten ohne Vorbehandlung": {
        "etab_ha": 12000.0,
        "weisstorf_erloes": 1156.25,
        "orchidee_erloes": 5775.00,
        "saatgut_erloes": 37500.00,
        "verband_kosten_20j": 3632.75,
        "verband_kosten_dir": 15032.75,
        "verband_erloes": 10000.00,
        "absorp_kosten_20j": 2432.75,
        "absorp_kosten_dir": 13832.75,
        "absorp_erloes": 5000.00,
        "substrat_kosten_20j": 1852.00,
        "substrat_kosten_dir": 13252.00,
        "substrat_erloes": 4500.00,
    },
    "Vorbehandelte Sphagnum-Matten": {
        "etab_ha": 15000.0,
        "weisstorf_erloes": 925.00,
        "orchidee_erloes": 4455.00,
        "saatgut_erloes": 30000.00,
        "verband_kosten_20j": 3782.75,
        "verband_kosten_dir": 18032.75,
        "verband_erloes": 10800.00,
        "absorp_kosten_20j": 2582.75,
        "absorp_kosten_dir": 16832.75,
        "absorp_erloes": 5400.00,
        "substrat_kosten_20j": 2002.00,
        "substrat_kosten_dir": 16252.00,
        "substrat_erloes": 4860.00,
    },
}
TORFMOOS_TRANSPORT_MATRIZEN = {
    "gross": {5.0: 54.50, 10.0: 73.00, 20.0: 109.50, 30.0: 146.50, 50.0: 220.00},
    "klein": {5.0: 123.50, 10.0: 163.50, 20.0: 244.50, 30.0: 325.50, 50.0: 487.00},
}


def berechne_torfmoos_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    standort,
    verwertung,
    mit_sonnentau,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    st_info = TORFMOOS_STANDORTE.get(standort, TORFMOOS_STANDORTE["Abgetrocknetes Moor"])
    ernte_transport_basis = 2775.0
    if verwertung == "Kultursubstrate herstellen (Weißtorf)":
        erloes_basis = st_info["weisstorf_erloes"]
        kosten_basis = st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Kultursubstrate herstellen (Orchideenzucht)":
        erloes_basis = st_info["orchidee_erloes"]
        kosten_basis = st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Saatgut ernten":
        erloes_basis = st_info["saatgut_erloes"]
        kosten_basis = st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Verbands- & Hygieneartikel":
        erloes_basis = st_info["verband_erloes"]
        kosten_basis = st_info["verband_kosten_20j"]
    elif verwertung == "Absorptionsmittel & Wasserfilter":
        erloes_basis = st_info["absorp_erloes"]
        kosten_basis = st_info["absorp_kosten_20j"]
    else:
        erloes_basis = st_info["substrat_erloes"]
        kosten_basis = st_info["substrat_kosten_20j"]
    if mit_sonnentau == "Ja":
        kosten_basis += 650.0 + 650.0 + 3675.0
        erloes_basis += 15750.0
    t_zusatz = 0.0
    if transport_gewuenscht == "Ja":
        t_map = TORFMOOS_TRANSPORT_MATRIZEN["gross"] if flaechen_groesse >= 5.0 else TORFMOOS_TRANSPORT_MATRIZEN["klein"]
        t_zusatz = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
        if mit_sonnentau == "Ja":
            t_zusatz += 175.0
    l_zusatz = 0.0
    if lagerung_geplant == "Ja":
        l_zusatz += 42.50 if lager_art == "Miete / BigBag auf befestigtem Platz (8,50 €/t TM)" else 0.0
        if mit_sonnentau == "Ja":
            l_zusatz += 175.0
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = kosten_basis + t_zusatz + l_zusatz + kauf_ann_ha
    kosten_volk_ha = 850.0 + kosten_basis + l_zusatz + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_basis) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": erloes_basis,
        "netto_gesamt": netto_gesamt,
    }


PV_STROM_MWH_HA = {
    "Bayern": 504.0,
    "Mecklenburg-Vorpommern": 450.0,
    "Niedersachsen": 436.5,
    "Schleswig-Holstein": 432.0,
}
NASSWIESE_PFADE = {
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
    "haeck_gross": {5.0: 54.50, 10.0: 73.00, 20.0: 109.50, 30.0: 146.50, 50.0: 220.00},
    "haeck_klein": {5.0: 123.50, 10.0: 163.50, 20.0: 244.50, 30.0: 325.50, 50.0: 487.00},
    "ballen_heu": {5.0: 32.50, 10.0: 39.50, 20.0: 54.00, 30.0: 68.50, 50.0: 77.60},
    "pellets_briketts": {5.0: 13.50, 10.0: 17.00, 20.0: 24.00, 30.0: 30.50, 50.0: 44.50},
    "kohle": {5.0: 5.13, 10.0: 6.48, 20.0: 9.05, 30.0: 11.48, 50.0: 16.88},
}


def nasswiese_transport_gruppe(verwertung, folge, unter_folge):
    for v_key, eintraege in NASSWIESE_PFADE.items():
        if v_key == verwertung:
            for e in eintraege:
                if len(e) == 5 and e[0] == folge and e[1] == unter_folge:
                    return e[4]
                if len(e) == 5 and e[0] == folge and e[1] is None:
                    return e[4]
    return "haeck_gross"


def nasswiese_transport_kosten_ha(verwertung, folge, unter_folge, transport_gewuenscht, transport_bekannt, transport_km):
    if transport_gewuenscht != "Ja":
        return 0.0
    gruppe = nasswiese_transport_gruppe(verwertung, folge, unter_folge)
    t_map = NASSWIESE_TRANSPORT_MATRIZEN.get(gruppe, NASSWIESE_TRANSPORT_MATRIZEN["haeck_gross"])
    if transport_bekannt == "Ja":
        return t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
    return (t_map[20.0] + t_map[30.0]) / 2.0


def nasswiese_lager_optionen(verwertung, folge, unter_folge):
    gruppe = nasswiese_transport_gruppe(verwertung, folge, unter_folge)
    if gruppe in ["kohle", "pellets_briketts"]:
        return ["In einer Halle"]
    if gruppe == "ballen_heu":
        return ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
    return ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]


def nasswiese_lager_kosten_ha(verwertung, folge, unter_folge, lagerung_geplant, lagerung_art):
    if lagerung_geplant != "Ja" or not lagerung_art:
        return 0.0
    gruppe = nasswiese_transport_gruppe(verwertung, folge, unter_folge)
    if gruppe == "kohle":
        return {"In einer Halle": 18.90}.get(lagerung_art, 0.0)
    if gruppe == "pellets_briketts":
        return {"In einer Halle": 58.75}.get(lagerung_art, 0.0)
    if gruppe == "ballen_heu":
        return {"In einer Halle": 127.50, "In einem Altgebäude": 55.00, "Auf einer freien Fläche mit Abdeckung": 26.50}.get(lagerung_art, 0.0)
    return {"In einer Halle": 75.00, "Auf einer freien Fläche mit Abdeckung": 28.50}.get(lagerung_art, 0.0)


def berechne_nasswiese_biomasse_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    verwertung,
    folge,
    unter_folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt,
):
    k_basis, e_basis = 550.0, 750.0
    for e in NASSWIESE_PFADE.get(verwertung, []):
        if len(e) == 5 and e[0] == folge and e[1] == unter_folge:
            k_basis, e_basis = e[2], e[3]
            break
        if len(e) == 5 and e[0] == folge and e[1] is None:
            k_basis, e_basis = e[2], e[3]
            break
    t_kost = nasswiese_transport_kosten_ha(verwertung, folge, unter_folge, transport_gewuenscht, transport_bekannt, transport_km)
    l_kost = nasswiese_lager_kosten_ha(verwertung, folge, unter_folge, lagerung_geplant, lagerung_art)
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = k_basis + t_kost + l_kost + kauf_ann_ha
    kosten_volk_ha = 850.0 + k_basis + l_kost + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + e_basis) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": e_basis,
        "netto_gesamt": netto_gesamt,
    }


tab1, tab2, tab3 = st.tabs(["🌱 Moor-Berechnung", "⚡ BECCS-Berechnung", "📊 Vergleich & Volkswirtschaft"])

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
    torfmoos_standort = st.session_state.get("moor_torfmoos_standort_val", "Abgetrocknetes Moor")
    torfmoos_sonnentau = st.session_state.get("moor_torfmoos_sonnentau_val", "Nein")
    verwertung = st.session_state.get("moor_verwertung_val", None)
    folge_auswahl = st.session_state.get("moor_folge_val", None)
    unter_folge_auswahl = st.session_state.get("moor_unter_folge_val", None)
    tier_art = st.session_state.get("moor_tier_art_val", "Wasserbüffel")
    tier_vermarktung_art = st.session_state.get("moor_tier_vermarktung_art_val", "Wasserbüffel")
    tier_haltungssystem = st.session_state.get("moor_tier_haltung_val", "Teilweidesystem")
    tier_produktionsziel = st.session_state.get("moor_tier_produktionsziel_val", "Fleisch")
    tier_mit_vns = st.session_state.get("moor_tier_mit_vns_val", True)
    transport_gewuenscht = st.session_state.get("moor_transport_gewuenscht_val", "Nein")
    transport_bekannt = st.session_state.get("moor_transport_bekannt_val", "Nein")
    transport_km = st.session_state.get("moor_transport_km_val", 20.0)
    lagerung_geplant = st.session_state.get("moor_lagerung_geplant_val", "Nein")
    lagerung_art = st.session_state.get("moor_lagerung_art_val", None)

    if st.session_state.moor_step >= 1:
        st.info(
            "📌 **Aktuelle Auswahl:** "
            + "  |  ".join(
                [
                    f"**Bundesland:** {bundesland}",
                    f"**Fläche:** {flaechen_groesse:.1f} ha",
                    f"**Moortyp:** {moor_typ}",
                    f"**Status:** {besitz_status}",
                    f"**Vorher:** {vorher_nutzung}",
                ]
                + ([f"**Bewirtschaftung:** {bewirtschaftung}"] if st.session_state.moor_step == 2 else [])
            )
        )

    if st.session_state.moor_step == 0:
        st.success("💡 **Hinweis:** Optionen in :green[**grüner Schrift**] kennzeichnen jeweils die Option mit dem höchsten wirtschaftlichen Erlös.")
        st.subheader("Schritt 1 von 3: Startmaske – Fläche & Ausgangslage")
        bundesland_optionen = ["Schleswig-Holstein", "Bayern", "Niedersachsen", "Mecklenburg-Vorpommern"]
        bundesland_input = st.selectbox(
            "In welchem Bundesland liegt das Moor?",
            bundesland_optionen,
            index=bundesland_optionen.index(bundesland) if bundesland in bundesland_optionen else 0,
            key="input_bundesland",
        )
        flaeche_input = st.number_input(
            "Wie viel Hektar (ha) möchten Sie wiedervernässen?",
            min_value=0.1,
            value=float(flaechen_groesse),
            step=0.1,
            key="input_flaeche",
        )
        moor_typ_input = st.selectbox(
            "Um welchen Moortyp handelt es sich?",
            ["Hochmoor", "Niedermoor", "Weiß ich nicht"],
            index=["Hochmoor", "Niedermoor", "Weiß ich nicht"].index(moor_typ),
            key="input_moortyp",
        )
        besitz_input = st.radio(
            "Besitzen Sie die Fläche bereits oder müssen Sie sie kaufen?",
            ["Bereits im Besitz", "Muss gekauft werden"],
            index=["Bereits im Besitz", "Muss gekauft werden"].index(besitz_status),
            key="input_besitz",
        )
        kaufkosten_tmp = 0.0
        vorbesitzer_ertrag_bekannt = False
        ertrag_step1_tmp = float(bisherige_ertraege_pro_ha)
        kaufpreis_bundesland_map = {
            "Schleswig-Holstein": 26875.0,
            "Bayern": 60864.0,
            "Niedersachsen": 33497.0,
            "Mecklenburg-Vorpommern": 21822.0,
        }
        if besitz_input == "Muss gekauft werden":
            preis_bekannt = st.radio("Kennen Sie den Kaufpreis für das Grundstück?", ["Ja", "Nein"], key="input_preis_bekannt")
            if preis_bekannt == "Ja":
                kaufpreis_pro_ha = st.number_input(
                    "Kaufpreis (€/ha):",
                    min_value=0.0,
                    value=float(kaufpreis_bundesland_map[bundesland_input]),
                    step=500.0,
                    key="input_kaufpreis_ha",
                )
                kaufkosten_tmp = kaufpreis_pro_ha * flaeche_input
            else:
                richtwert_ha = kaufpreis_bundesland_map[bundesland_input]
                kaufkosten_tmp = richtwert_ha * flaeche_input
                st.info(f"Kein Kaufpreis bekannt – für **{bundesland_input}** wird mit **{richtwert_ha:,.0f} €/ha** gerechnet.")
            vorbesitzer_ertrag_bekannt = st.checkbox(
                "Kennen Sie die bisherigen Erträge pro ha und Jahr vom Vorbesitzer?",
                value=st.session_state.get("moor_vorbesitzer_bekannt_val", False),
                key="input_vorbesitzer_bekannt",
            )
            if vorbesitzer_ertrag_bekannt:
                ertrag_step1_tmp = st.number_input(
                    "Bisherige Erträge vom Vorbesitzer (€/ha):",
                    min_value=0.0,
                    value=float(bisherige_ertraege_pro_ha),
                    step=50.0,
                    key="input_vorbesitzer_ertrag_ha",
                )
        vorher_input = st.selectbox(
            "Was war die Fläche vorher?",
            ["Ackerland", "Grünland"],
            index=["Ackerland", "Grünland"].index(vorher_nutzung),
            key="input_vorher",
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
                key="input_bisher_ertrag",
            )
        bew_optionen = ["Nasswiese", "Tierhaltung", "Seggen", "Torfmoos", "Paludi-PV", "Rohrglanzgras", "Schwarzerle", "Schilf", "Rohrkolben"]
        aktuelle_bew = bewirtschaftung if bewirtschaftung in bew_optionen else "Nasswiese"
        bew_tmp = st.selectbox("Wie möchten Sie wirtschaften?", bew_optionen, index=bew_optionen.index(aktuelle_bew), key="input_bewirtschaftung")
        etab_tmp = None
        etab_detail_tmp = None
        torfmoos_standort_tmp = torfmoos_standort
        torfmoos_sonnentau_tmp = torfmoos_sonnentau
        if bew_tmp == "Seggen":
            seggen_etab_opts = ["Natürliche Sukzession", "Saat", "Anpflanzung"]
            etab_tmp = st.radio(
                "Wie entsteht / erfolgt die Etablierung der Seggen?",
                seggen_etab_opts,
                index=seggen_etab_opts.index(etablierungs_art) if etablierungs_art in seggen_etab_opts else 0,
                key="input_seggen_etab",
            )
        elif bew_tmp == "Torfmoos":
            torfmoos_etab_opts = ["Ansaat", "Anpflanzung"]
            etab_tmp = st.radio(
                "Wie erfolgt die Etablierung bei Torfmoos? (Spontane Sukzession entfällt)",
                torfmoos_etab_opts,
                index=torfmoos_etab_opts.index(etablierungs_art) if etablierungs_art in torfmoos_etab_opts else 0,
                key="input_torfmoos_etab",
            )
        st.markdown("---")
        if st.button("Weiter →", type="primary", key="btn_weiter_1"):
            st.session_state.moor_ertrag_val = ertrag_tmp
            st.session_state.moor_bewirtschaftung_val = bew_tmp
            st.session_state.moor_etablierung_val = etab_tmp
            st.session_state.moor_etablierung_detail_val = etab_detail_tmp
            st.session_state.moor_torfmoos_standort_val = torfmoos_standort_tmp
            st.session_state.moor_torfmoos_sonnentau_val = torfmoos_sonnentau_tmp
            go_next()
            st.rerun()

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
            th_res = render_tierhaltung_auswahl("direkt_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, aktiv=True)
            tier_vermarktung_art_tmp = th_res["einstieg_art"]
            tier_art_tmp = th_res["tier_art"]
            tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
            tier_haltung_tmp = th_res["haltung_system"]
            tier_produktionsziel_tmp = th_res["produktionsziel"]
            folge_tmp = th_res["folge"]
        elif bewirtschaftung == "Seggen":
            verwertung_tmp = "Seggen-Verwertung"
            folge_tmp = st.selectbox("Welche Verwertung / Aufbereitung für Seggen soll erfolgen?", list(SEGGEN_VERWERTUNG_BASIS.keys()), key="sel_folge_seggen")
            grp_s = SEGGEN_VERWERTUNG_BASIS[folge_tmp][2]
            st.markdown("---")
            st.subheader("Transport & Lagerung (Seggen)")
            transport_gewuenscht_tmp = st.radio("Möchten Sie die Seggen-Biomasse transportieren?", ["Nein", "Ja"], key="seggen_transport_gewuenscht")
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = st.radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key="seggen_transport_bekannt")
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox(
                        "Transportentfernung (km):",
                        [5.0, 10.0, 20.0, 30.0, 50.0],
                        index=2,
                        format_func=lambda x: f"{x:g} km",
                        key="seggen_transport_km",
                    )
                else:
                    st.info("Entfernung unbekannt – es wird mit dem Mittelwert aus **20 km** und **30 km** gerechnet.")
            lagerung_geplant_tmp = st.radio("Möchten Sie lagern?", ["Nein", "Ja"], key="seggen_lagerung_geplant")
            if lagerung_geplant_tmp == "Ja":
                lagerung_art_tmp = st.selectbox("Wo möchten Sie lagern?", seggen_lager_optionen_fuer_gruppe(grp_s), key="seggen_lagerung_art")
        elif bewirtschaftung == "Torfmoos":
            torf_opts = [
                "Kultursubstrate herstellen (Weißtorf)",
                "Kultursubstrate herstellen (Orchideenzucht)",
                "Saatgut ernten",
                "Verbands- & Hygieneartikel",
                "Absorptionsmittel & Wasserfilter",
                "Gartenbau-Substrat",
            ]
            verwertung_tmp = st.selectbox("Was möchten Sie mit Torfmoos tun?", torf_opts, key="sel_verwertung_torfmoos")
            folge_tmp = verwertung_tmp
            st.markdown("---")
            st.subheader("Lieferung / Transport & Lagerung (Torfmoos)")
            transport_gewuenscht_tmp = st.radio("Möchten Sie die Ware liefern / transportieren?", ["Nein", "Ja"], key="torf_transport_gewuenscht")
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = st.radio("Wissen Sie, wie weit geliefert / transportiert werden soll?", ["Ja", "Nein"], key="torf_transport_bekannt")
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox(
                        "Liefer- / Transportentfernung (km):",
                        [5.0, 10.0, 20.0, 30.0, 50.0],
                        index=2,
                        format_func=lambda x: f"{x:g} km",
                        key="torf_transport_km",
                    )
                else:
                    st.info("Entfernung unbekannt – es wird mit dem Mittelwert aus **20 km** und **30 km** gerechnet.")
            lagerung_geplant_tmp = st.radio("Möchten Sie lagern?", ["Nein", "Ja"], key="torf_lagerung_geplant")
            if lagerung_geplant_tmp == "Ja":
                torf_lager_opts = ["Miete / BigBag auf befestigtem Platz (8,50 €/t TM)", "Keine zusätzliche Flächenlagerung"]
                lagerung_art_tmp = st.selectbox("Welche Lagerungsart möchten Sie wählen?", torf_lager_opts, key="torf_lagerung_art")
        elif bewirtschaftung == "Paludi-PV":
            verwertung_tmp = st.selectbox(
                "Welche landwirtschaftliche Nutzung unter den PV-Anlagen soll erfolgen?",
                ["Torfmoos", "Nasswiese", "Tierhaltung", "Ohne Zusatzkultur"],
                key="sel_pv_unternutzung",
            )
            folge_tmp = verwertung_tmp
            if verwertung_tmp == "Torfmoos":
                st.markdown("---")
                st.subheader("Transport / Lieferung & Lagerung (Paludi-PV mit Torfmoos)")
                transport_gewuenscht_tmp = st.radio("Möchten Sie die Ware liefern / transportieren?", ["Nein", "Ja"], key="pv_torf_transport_gewuenscht")
                if transport_gewuenscht_tmp == "Ja":
                    transport_bekannt_tmp = st.radio("Wissen Sie, wie weit geliefert / transportiert werden soll?", ["Ja", "Nein"], key="pv_torf_transport_bekannt")
                    if transport_bekannt_tmp == "Ja":
                        transport_km_tmp = st.selectbox(
                            "Liefer- / Transportentfernung (km):",
                            [5.0, 10.0, 20.0, 30.0, 50.0],
                            index=2,
                            format_func=lambda x: f"{x:g} km",
                            key="pv_torf_transport_km",
                        )
                    else:
                        st.info("Entfernung unbekannt – es wird mit dem Mittelwert aus **20 km** und **30 km** gerechnet.")
                lagerung_geplant_tmp = st.radio("Möchten Sie lagern?", ["Nein", "Ja"], key="pv_torf_lagerung_geplant")
                if lagerung_geplant_tmp == "Ja":
                    lagerung_art_tmp = st.selectbox(
                        "Welche Lagerungsart möchten Sie wählen?",
                        ["Miete / BigBag auf befestigtem Platz (8,50 €/t TM)", "Keine zusätzliche Flächenlagerung"],
                        key="pv_torf_lagerung_art",
                    )
            elif verwertung_tmp == "Tierhaltung":
                th_res = render_tierhaltung_auswahl("pv_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, aktiv=True)
                tier_vermarktung_art_tmp = th_res["einstieg_art"]
                tier_art_tmp = th_res["tier_art"]
                tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
                tier_haltung_tmp = th_res["haltung_system"]
                tier_produktionsziel_tmp = th_res["produktionsziel"]
            elif verwertung_tmp == "Nasswiese":
                folge_tmp = st.selectbox(
                    "Welche Nasswiesen-Nutzung unter PV soll erfolgen?",
                    [e[0] for e in NASSWIESE_PFADE["Landwirtschaftliche Nutzung"]],
                    key="pv_nw_folge",
                )
        elif bewirtschaftung == "Nasswiese":
            verwertung_tmp = st.selectbox(
                "Welche Nutzung auf der Nasswiese streben Sie an?",
                ["Tierhaltung", "Landwirtschaftliche Nutzung", "Stoffliche und industrielle Verwertung", "Energetische Verwertung"],
                key="sel_verwertung_nasswiese",
            )
            if verwertung_tmp == "Tierhaltung":
                th_res = render_tierhaltung_auswahl("nasswiese_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, aktiv=True)
                tier_vermarktung_art_tmp = th_res["einstieg_art"]
                tier_art_tmp = th_res["tier_art"]
                tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
                tier_haltung_tmp = th_res["haltung_system"]
                tier_produktionsziel_tmp = th_res["produktionsziel"]
                folge_tmp = th_res["folge"]
            elif verwertung_tmp == "Landwirtschaftliche Nutzung":
                folge_tmp = st.selectbox(
                    "Welche landwirtschaftliche Nutzung soll erfolgen?",
                    [e[0] for e in NASSWIESE_PFADE["Landwirtschaftliche Nutzung"]],
                    key="nasswiese_landwirtschaft",
                )
            elif verwertung_tmp == "Stoffliche und industrielle Verwertung":
                folge_tmp = st.selectbox(
                    "Welche stoffliche und industrielle Verwertung soll erfolgen?",
                    [e[0] for e in NASSWIESE_PFADE["Stoffliche und industrielle Verwertung"]],
                    key="nasswiese_stofflich",
                )
            elif verwertung_tmp == "Energetische Verwertung":
                folge_tmp = st.selectbox(
                    "Welche energetische Verwertung soll erfolgen?",
                    ["Biogasproduktion", "Brennstoff-Pellets / Briketts", "Direkte Verbrennung", "Pflanzenkohle"],
                    key="nasswiese_energetisch",
                )
                if folge_tmp == "Direkte Verbrennung":
                    unter_folge_tmp = st.radio(
                        "In welcher Form erfolgt die direkte Verbrennung?",
                        ["Häckselgut", "Ballen"],
                        key="nasswiese_direkt_verbrennung_form",
                    )
            if verwertung_tmp != "Tierhaltung":
                st.markdown("---")
                st.subheader("Transport & Lagerung (Nasswiese)")
                transport_gewuenscht_tmp = st.radio("Möchten Sie die Biomasse / das Produkt transportieren?", ["Nein", "Ja"], key="nasswiese_transport_gewuenscht")
                if transport_gewuenscht_tmp == "Ja":
                    transport_bekannt_tmp = st.radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key="nasswiese_transport_bekannt")
                    if transport_bekannt_tmp == "Ja":
                        transport_km_tmp = st.selectbox(
                            "Transportentfernung (km):",
                            [5.0, 10.0, 20.0, 30.0, 50.0],
                            index=2,
                            format_func=lambda x: f"{x:g} km",
                            key="nasswiese_transport_km",
                        )
                    else:
                        st.info("Entfernung unbekannt – es wird mit dem Mittelwert aus **20 km** und **30 km** gerechnet.")
                lagerung_geplant_tmp = st.radio("Möchten Sie lagern?", ["Nein", "Ja"], key="nasswiese_lagerung_geplant")
                if lagerung_geplant_tmp == "Ja":
                    lagerung_art_tmp = st.selectbox(
                        "Wo möchten Sie lagern?",
                        nasswiese_lager_optionen(verwertung_tmp, folge_tmp, unter_folge_tmp),
                        key="nasswiese_lagerung_art",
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

        verwertung, folge_auswahl, unter_folge_auswahl = verwertung_tmp, folge_tmp, unter_folge_tmp
        tier_art, tier_vermarktung_art, tier_haltungssystem = tier_art_tmp, tier_vermarktung_art_tmp, tier_haltung_tmp
        tier_produktionsziel, tier_mit_vns = tier_produktionsziel_tmp, tier_mit_vns_tmp
        transport_gewuenscht, transport_bekannt, transport_km = transport_gewuenscht_tmp, transport_bekannt_tmp, transport_km_tmp
        lagerung_geplant, lagerung_art = lagerung_geplant_tmp, lagerung_art_tmp

    moor_basis_co2 = {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}[moor_typ]
    vorher_aufschlag = 1.15 if vorher_nutzung == "Ackerland" else 1.0
    co2_minderung_moor = flaechen_groesse * moor_basis_co2 * vorher_aufschlag
    kauf_annuitaet_jahr = kaufkosten_gesamt / 10.0

    if (
        bewirtschaftung == "Tierhaltung"
        or (bewirtschaftung == "Nasswiese" and verwertung == "Tierhaltung")
        or (bewirtschaftung == "Paludi-PV" and verwertung == "Tierhaltung")
    ):
        tier_daten = berechne_tierhaltung_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            tier_art,
            tier_vermarktung_art,
            tier_haltungssystem,
            tier_produktionsziel,
            kaufkosten_gesamt,
            tier_mit_vns,
        )
        pv_zusatz_kosten = flaechen_groesse * 33000.0 if bewirtschaftung == "Paludi-PV" else 0.0
        pv_zusatz_erloes = flaechen_groesse * 2.50 if bewirtschaftung == "Paludi-PV" else 0.0
        kosten_bauer_jahr = flaechen_groesse * (tier_daten["bereitstellung"] + tier_daten["tier_kosten"]) + kauf_annuitaet_jahr + pv_zusatz_kosten
        kosten_volk_jahr = flaechen_groesse * (850.0 + tier_daten["bereitstellung"] + tier_daten["tier_kosten"]) + kauf_annuitaet_jahr + pv_zusatz_kosten
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + tier_daten["erloes_ha"]) + pv_zusatz_erloes
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr
    elif bewirtschaftung == "Seggen":
        s_daten = berechne_seggen_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            etablierungs_art,
            folge_auswahl,
            transport_gewuenscht,
            transport_bekannt,
            transport_km,
            lagerung_geplant,
            lagerung_art,
            kaufkosten_gesamt,
        )
        kosten_bauer_jahr = flaechen_groesse * s_daten["kosten_bauer_ha"]
        kosten_volk_jahr = flaechen_groesse * s_daten["kosten_volk_ha"]
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + s_daten["erloes_ha"])
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr
    elif bewirtschaftung == "Torfmoos" or (bewirtschaftung == "Paludi-PV" and verwertung == "Torfmoos"):
        t_daten = berechne_torfmoos_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            torfmoos_standort,
            verwertung or "Kultursubstrate herstellen (Weißtorf)",
            torfmoos_sonnentau,
            transport_gewuenscht,
            transport_bekannt,
            transport_km,
            lagerung_geplant,
            lagerung_art,
            kaufkosten_gesamt,
        )
        pv_zusatz_kosten = flaechen_groesse * 33000.0 if bewirtschaftung == "Paludi-PV" else 0.0
        pv_zusatz_erloes = flaechen_groesse * 2.50 if bewirtschaftung == "Paludi-PV" else 0.0
        kosten_bauer_jahr = flaechen_groesse * t_daten["kosten_bauer_ha"] + pv_zusatz_kosten
        kosten_volk_jahr = flaechen_groesse * t_daten["kosten_volk_ha"] + pv_zusatz_kosten
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + t_daten["erloes_ha"]) + pv_zusatz_erloes
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr
    elif bewirtschaftung == "Paludi-PV":
        nw_zuschlag_erloes = 0.0
        nw_zuschlag_kosten = 0.0
        if verwertung == "Nasswiese":
            nw_pv = berechne_nasswiese_biomasse_kosten_und_erloes(
                flaechen_groesse, 0.0, "Landwirtschaftliche Nutzung", folge_auswahl or "Heu", None, "Nein", "Nein", 20.0, "Nein", None, 0.0
            )
            nw_zuschlag_erloes = flaechen_groesse * nw_pv["erloes_ha"]
            nw_zuschlag_kosten = flaechen_groesse * nw_pv["kosten_bauer_ha"]
        kosten_bauer_jahr = flaechen_groesse * 33000.0 + nw_zuschlag_kosten + kauf_annuitaet_jahr
        kosten_volk_jahr = flaechen_groesse * (33000.0 + 850.0) + nw_zuschlag_kosten + kauf_annuitaet_jahr
        erloes_moor = flaechen_groesse * (bisherige_ertraege_pro_ha + 2.50) + nw_zuschlag_erloes
        netto_ertrag_moor = erloes_moor - kosten_bauer_jahr
    elif bewirtschaftung == "Nasswiese":
        nw_daten = berechne_nasswiese_biomasse_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            verwertung,
            folge_auswahl,
            unter_folge_auswahl,
            transport_gewuenscht,
            transport_bekannt,
            transport_km,
            lagerung_geplant,
            lagerung_art,
            kaufkosten_gesamt,
        )
        kosten_bauer_jahr = flaechen_groesse * nw_daten["kosten_bauer_ha"]
        kosten_volk_jahr = flaechen_groesse * nw_daten["kosten_volk_ha"]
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
        if bewirtschaftung == "Paludi-PV":
            strom_erzeugung_mwh = flaechen_groesse * PV_STROM_MWH_HA.get(bundesland, 450.0)
            st.info(
                f"⚡ **Durchschnittliche PV-Stromerzeugung ({bundesland}):** {strom_erzeugung_mwh:,.1f} MWh/Jahr ({PV_STROM_MWH_HA.get(bundesland, 450.0):,.1f} MWh/ha/a)"
            )

with tab2:
    st.header("BECCS-Berechnung (Carbon Capture & Storage)")
    beccs_technologie = st.selectbox(
        "Technologie zur CO₂-Abscheidung:",
        ["Aminwäsche (Post-Combustion)", "Oxyfuel-Verfahren", "Druckwechseladsorption (PSA)"],
        key="beccs_tech",
    )
    bauflaeche = st.number_input("Baufläche der BECCS-Anlage (m²):", min_value=0.0, value=2500.0, step=100.0, key="beccs_flaeche")
    biomasse_herkunft = st.selectbox(
        "Herkunft der Biomasse:",
        ["Regional (< 50 km)", "National (50 - 200 km)", "International (> 200 km)"],
        key="beccs_herkunft",
    )
    biomasse_art = st.selectbox(
        "Woraus besteht die Biomasse (Zusammensetzung):",
        ["Forstrestholz / Altholz", "Landwirtschaftliche Reststoffe (Stroh)", "Spezielle Energiepflanzen (Miscanthus)"],
        key="beccs_art",
    )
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

SCHILF_VERWERTUNG_BASIS = {
    "Dachreet / Baustoff": (980.00, 1500.00, "dachschilf"),
    "Gepresste Ballen (40 €/t)": (1400.00, 1275.00, "ballen"),
    "Stationäre Pellets (58,16 €/t)": (1672.40, 2175.00, "pellets"),
    "Mobile Pellets (179,50 €/t)": (3492.50, 2175.00, "pellets"),
    "Briketts (60,00 €/t)": (1700.00, 1950.00, "pellets"),
}
SCHILF_TRANSPORT_MATRIZEN = {
    "haeck_gross": {5.0: 163.50, 10.0: 219.00, 20.0: 328.50, 30.0: 439.50, 50.0: 660.00},
    "haeck_klein": {5.0: 370.50, 10.0: 490.50, 20.0: 733.50, 30.0: 976.50, 50.0: 1461.00},
    "dachschilf_gross": {5.0: 99.00, 10.0: 121.50, 20.0: 165.00, 30.0: 210.00, 50.0: 297.00},
    "dachschilf_klein": {5.0: 234.00, 10.0: 282.00, 20.0: 379.50, 30.0: 475.50, 50.0: 670.50},
    "ballen": {5.0: 97.50, 10.0: 118.50, 20.0: 162.00, 30.0: 205.50, 50.0: 232.80},
    "pellets": {5.0: 40.50, 10.0: 51.00, 20.0: 72.00, 30.0: 91.50, 50.0: 133.50},
    "kohle": {5.0: 15.45, 10.0: 19.50, 20.0: 27.15, 30.0: 34.50, 50.0: 50.70},
}
ROHRGLANZGRAS_VERWERTUNG_BASIS = {
    "Nasswiesenheu / Raufutter": (605.00, 620.50, "ballen"),
    "Gepresste Ballen (40 €/t)": (862.00, 620.50, "ballen"),
    "Stationäre Pellets (58,16 €/t)": (994.57, 1058.50, "pellets"),
    "Mobile Pellets (179,50 €/t)": (1880.35, 1058.50, "pellets"),
    "Briketts (60,00 €/t)": (1008.00, 949.00, "pellets"),
    "Bio- / Aktivkohle (Pyrolyse)": (1738.00, 1752.00, "kohle"),
}


def berechne_schilf_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    k_basis, e_basis, grp = SCHILF_VERWERTUNG_BASIS.get(folge, (980.00, 1500.00, "dachschilf"))
    t_key = "dachschilf_gross" if (grp == "dachschilf" and flaechen_groesse >= 5.0) else ("dachschilf_klein" if grp == "dachschilf" else grp)
    t_kost = 0.0
    if transport_gewuenscht == "Ja":
        t_map = SCHILF_TRANSPORT_MATRIZEN.get(t_key, SCHILF_TRANSPORT_MATRIZEN["ballen"])
        t_kost = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
    l_kost = 0.0
    if lagerung_geplant == "Ja" and lager_art:
        if grp == "ballen":
            l_kost = {"In einer Halle": 382.50, "In einem Altgebäude": 165.00, "Auf einer freien Fläche mit Abdeckung": 79.50}.get(lager_art, 0.0)
        elif grp == "pellets":
            l_kost = {"In einer Halle": 176.25}.get(lager_art, 0.0)
        elif grp == "kohle":
            l_kost = {"In einer Halle": 56.70}.get(lager_art, 0.0)
        else:
            l_kost = {"In einer Halle": 225.00, "Auf einer freien Fläche mit Abdeckung": 85.50}.get(lager_art, 0.0)
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = k_basis + t_kost + l_kost + kauf_ann_ha
    kosten_volk_ha = 850.0 + k_basis + l_kost + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + e_basis) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": e_basis,
        "netto_gesamt": netto_gesamt,
    }


def berechne_rohrglanzgras_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    k_basis, e_basis, grp = ROHRGLANZGRAS_VERWERTUNG_BASIS.get(folge, (605.00, 620.50, "ballen"))
    t_kost = 0.0
    if transport_gewuenscht == "Ja":
        t_map = SEGGEN_TRANSPORT_MATRIZEN.get(grp, SEGGEN_TRANSPORT_MATRIZEN["ballen"])
        t_kost = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
    l_kost = seggen_lager_kosten_basis(grp, lager_art) if lagerung_geplant == "Ja" else 0.0
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = k_basis + t_kost + l_kost + kauf_ann_ha
    kosten_volk_ha = 850.0 + k_basis + l_kost + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + e_basis) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": e_basis,
        "netto_gesamt": netto_gesamt,
    }


WEITERE_KULTUR_FALLBACK = {
    "Schwarzerle": {"kosten_bauer_ha": 780.0, "kosten_volk_ha": 1630.0, "erloes_ha": 1150.0},
    "Rohrkolben": {"kosten_bauer_ha": 890.0, "kosten_volk_ha": 1740.0, "erloes_ha": 1320.0},
}


def berechne_weitere_kultur_fallback(kultur_name, flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt):
    basis = WEITERE_KULTUR_FALLBACK.get(kultur_name, {"kosten_bauer_ha": 650.0, "kosten_volk_ha": 1500.0, "erloes_ha": 850.0})
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = basis["kosten_bauer_ha"] + kauf_ann_ha
    kosten_volk_ha = basis["kosten_volk_ha"] + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + basis["erloes_ha"]) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": basis["erloes_ha"],
        "netto_gesamt": netto_gesamt,
    }


if bewirtschaftung in ["Schilf", "Rohrglanzgras", "Schwarzerle", "Rohrkolben"]:
    st.markdown("---")
    st.subheader(f"Ergänzende Optionen & Auswertung ({bewirtschaftung})")
    if bewirtschaftung == "Schilf":
        schilf_folge = st.selectbox("Verwertungsweg für Schilf:", list(SCHILF_VERWERTUNG_BASIS.keys()), key="b9_schilf_folge")
        schilf_grp = SCHILF_VERWERTUNG_BASIS[schilf_folge][2]
        schilf_t_gew = st.radio("Transport für Schilf einplanen?", ["Nein", "Ja"], key="b9_schilf_t_gew")
        schilf_t_bek = st.radio("Transportentfernung bekannt?", ["Ja", "Nein"], key="b9_schilf_t_bek") if schilf_t_gew == "Ja" else "Nein"
        schilf_t_km = (
            st.selectbox(
                "Entfernung (km):",
                [5.0, 10.0, 20.0, 30.0, 50.0],
                index=2,
                format_func=lambda x: f"{x:g} km",
                key="b9_schilf_t_km",
            )
            if (schilf_t_gew == "Ja" and schilf_t_bek == "Ja")
            else 20.0
        )
        schilf_l_gew = st.radio("Lagerung für Schilf einplanen?", ["Nein", "Ja"], key="b9_schilf_l_gew")
        schilf_lager_opts = (
            ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
            if schilf_grp == "ballen"
            else (["In einer Halle"] if schilf_grp in ["pellets", "kohle"] else ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"])
        )
        schilf_l_art = st.selectbox("Lagerart (Schilf):", schilf_lager_opts, key="b9_schilf_l_art") if schilf_l_gew == "Ja" else None
        schilf_res = berechne_schilf_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, schilf_folge, schilf_t_gew, schilf_t_bek, schilf_t_km, schilf_l_gew, schilf_l_art, kaufkosten_gesamt
        )
        schilf_kb = flaechen_groesse * schilf_res["kosten_bauer_ha"]
        schilf_kv = flaechen_groesse * schilf_res["kosten_volk_ha"]
        schilf_netto = schilf_res["netto_gesamt"]
        st.metric("Kosten / Jahr (Bauer – Schilf)", f"{schilf_kb:,.2f} €")
        st.metric("Kosten / Jahr (Volkswirtschaft – Schilf)", f"{schilf_kv:,.2f} €")
        st.metric("Netto-Ertrag / Jahr (Schilf)", f"{schilf_netto:,.2f} €")
    elif bewirtschaftung == "Rohrglanzgras":
        rg_folge = st.selectbox("Verwertungsweg für Rohrglanzgras:", list(ROHRGLANZGRAS_VERWERTUNG_BASIS.keys()), key="b9_rg_folge")
        rg_grp = ROHRGLANZGRAS_VERWERTUNG_BASIS[rg_folge][2]
        rg_t_gew = st.radio("Transport für Rohrglanzgras einplanen?", ["Nein", "Ja"], key="b9_rg_t_gew")
        rg_t_bek = st.radio("Transportentfernung bekannt?", ["Ja", "Nein"], key="b9_rg_t_bek") if rg_t_gew == "Ja" else "Nein"
        rg_t_km = (
            st.selectbox(
                "Entfernung (km):",
                [5.0, 10.0, 20.0, 30.0, 50.0],
                index=2,
                format_func=lambda x: f"{x:g} km",
                key="b9_rg_t_km",
            )
            if (rg_t_gew == "Ja" and rg_t_bek == "Ja")
            else 20.0
        )
        rg_l_gew = st.radio("Lagerung für Rohrglanzgras einplanen?", ["Nein", "Ja"], key="b9_rg_l_gew")
        rg_l_art = st.selectbox("Lagerart (Rohrglanzgras):", seggen_lager_optionen_fuer_gruppe(rg_grp), key="b9_rg_l_art") if rg_l_gew == "Ja" else None
        rg_res = berechne_rohrglanzgras_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, rg_folge, rg_t_gew, rg_t_bek, rg_t_km, rg_l_gew, rg_l_art, kaufkosten_gesamt
        )
        rg_kb = flaechen_groesse * rg_res["kosten_bauer_ha"]
        rg_kv = flaechen_groesse * rg_res["kosten_volk_ha"]
        rg_netto = rg_res["netto_gesamt"]
        st.metric("Kosten / Jahr (Bauer – Rohrglanzgras)", f"{rg_kb:,.2f} €")
        st.metric("Kosten / Jahr (Volkswirtschaft – Rohrglanzgras)", f"{rg_kv:,.2f} €")
        st.metric("Netto-Ertrag / Jahr (Rohrglanzgras)", f"{rg_netto:,.2f} €")
    else:
        fb_res = berechne_weitere_kultur_fallback(bewirtschaftung, flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt)
        fb_kb = flaechen_groesse * fb_res["kosten_bauer_ha"]
        fb_kv = flaechen_groesse * fb_res["kosten_volk_ha"]
        fb_netto = fb_res["netto_gesamt"]
        st.metric(f"Kosten / Jahr (Bauer – {bewirtschaftung})", f"{fb_kb:,.2f} €")
        st.metric(f"Kosten / Jahr (Volkswirtschaft – {bewirtschaftung})", f"{fb_kv:,.2f} €")
        st.metric(f"Netto-Ertrag / Jahr ({bewirtschaftung})", f"{fb_netto:,.2f} €")


def beste_seggen_folge_ermitteln(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etab_art,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    opt, _ = beste_option_ermitteln(
        list(SEGGEN_VERWERTUNG_BASIS.keys()),
        lambda f: berechne_seggen_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, etab_art, f, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lager_art, kaufkosten_gesamt
        )["netto_gesamt"],
    )
    return opt


def beste_torfmoos_verwertung_ermitteln(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    standort,
    mit_sonnentau,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    opts = [
        "Kultursubstrate herstellen (Weißtorf)",
        "Kultursubstrate herstellen (Orchideenzucht)",
        "Saatgut ernten",
        "Verbands- & Hygieneartikel",
        "Absorptionsmittel & Wasserfilter",
        "Gartenbau-Substrat",
    ]
    opt, _ = beste_option_ermitteln(
        opts,
        lambda v: berechne_torfmoos_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, standort, v, mit_sonnentau, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lager_art, kaufkosten_gesamt
        )["netto_gesamt"],
    )
    return opt


def beste_schilf_folge_ermitteln(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    opt, _ = beste_option_ermitteln(
        list(SCHILF_VERWERTUNG_BASIS.keys()),
        lambda f: berechne_schilf_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, f, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lager_art, kaufkosten_gesamt
        )["netto_gesamt"],
    )
    return opt


def beste_rohrglanzgras_folge_ermitteln(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    opt, _ = beste_option_ermitteln(
        list(ROHRGLANZGRAS_VERWERTUNG_BASIS.keys()),
        lambda f: berechne_rohrglanzgras_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, f, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lager_art, kaufkosten_gesamt
        )["netto_gesamt"],
    )
    return opt


if "b11_zusammenfassung" not in st.session_state:
    st.session_state.b11_zusammenfassung = True

with st.expander("📋 Modell-Zusammenfassung & Offene Punkte", expanded=False):
    st.markdown(
        """
- **Seggen**: Etablierungskosten und Erlös-/Transport-/Lagerfaktoren für *Natürliche Sukzession* (0,78), *Saat* (0,92) und *Anpflanzung* (1,0) sind hinterlegt.
- **Torfmoos**: Abfrage für *Ansaat* / *Anpflanzung* (ohne spontane Sukzession), Untergrund/System, *Sonnentau*-Zuschläge, Lieferung und Lagerung ist aktiv.
- **Paludi-PV**: 33.000 €/ha/a PV-Kosten, 2,50 €/ha/a Vergütung, bundeslandspezifische Stromerzeugung (MWh/ha/a) sowie kombinierte Unternutzungen sind integriert.
- **Schilf & Rohrglanzgras**: Verwertungs-, Transport- und Lagerlogik sind ergänzt; *Schwarzerle* und *Rohrkolben* laufen aktuell über Basis-Kennzahlen.
        """
    )


def render_bestwert_empfehlung_box(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland, moor_typ, vorher_nutzung):
    kandidaten = {}
    for nw_f in [e[0] for e in NASSWIESE_PFADE["Landwirtschaftliche Nutzung"]]:
        d = berechne_nasswiese_biomasse_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, "Landwirtschaftliche Nutzung", nw_f, None, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        kandidaten[f"Nasswiese – {nw_f}"] = d["netto_gesamt"]
    for sg_f in SEGGEN_VERWERTUNG_BASIS.keys():
        d = berechne_seggen_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, "Anpflanzung", sg_f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        kandidaten[f"Seggen (Anpflanzung) – {sg_f}"] = d["netto_gesamt"]
    for tm_s in TORFMOOS_STANDORTE.keys():
        d = berechne_torfmoos_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, tm_s, "Saatgut ernten", "Ja", "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        kandidaten[f"Torfmoos + Sonnentau ({tm_s}) – Saatgut ernten"] = d["netto_gesamt"]
    for sc_f in SCHILF_VERWERTUNG_BASIS.keys():
        d = berechne_schilf_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, sc_f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        kandidaten[f"Schilf – {sc_f}"] = d["netto_gesamt"]
    for rg_f in ROHRGLANZGRAS_VERWERTUNG_BASIS.keys():
        d = berechne_rohrglanzgras_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, rg_f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        kandidaten[f"Rohrglanzgras – {rg_f}"] = d["netto_gesamt"]
    if kandidaten:
        best_name = max(kandidaten, key=kandidaten.get)
        best_netto = kandidaten[best_name]
        st.success(f"🏆 **Höchster Netto-Erlös im Vergleich (ohne Transport/Lager):** :green[**{best_name}**] mit **{best_netto:,.2f} €/Jahr**")


if "b13_export_ready" not in st.session_state:
    st.session_state.b13_export_ready = True

with st.expander("📥 Parameter- & Ergebnis-Schnellübersicht", expanded=False):
    st.write(
        {
            "Bundesland": st.session_state.get("moor_bundesland_val", "Schleswig-Holstein"),
            "Flaeche_ha": st.session_state.get("moor_flaeche_val", 10.0),
            "Moortyp": st.session_state.get("moor_typ_val", "Hochmoor"),
            "Bewirtschaftung": st.session_state.get("moor_bewirtschaftung_val", "Nasswiese"),
            "Etablierung": st.session_state.get("moor_etablierung_val", None),
            "Verwertung": st.session_state.get("moor_verwertung_val", None),
            "Folge": st.session_state.get("moor_folge_val", None),
        }
    )
    if st.session_state.get("moor_step", 0) == 2:
        render_bestwert_empfehlung_box(
            st.session_state.get("moor_flaeche_val", 10.0),
            st.session_state.get("moor_ertrag_val", 800.0),
            st.session_state.get("moor_kaufkosten_val", 0.0),
            st.session_state.get("moor_bundesland_val", "Schleswig-Holstein"),
            st.session_state.get("moor_typ_val", "Hochmoor"),
            st.session_state.get("moor_vorher_val", "Grünland"),
        )
    export_df = pd.DataFrame(
        [
            {
                "Bundesland": st.session_state.get("moor_bundesland_val", "Schleswig-Holstein"),
                "Flaeche_ha": st.session_state.get("moor_flaeche_val", 10.0),
                "Moortyp": st.session_state.get("moor_typ_val", "Hochmoor"),
                "Bewirtschaftung": st.session_state.get("moor_bewirtschaftung_val", "Nasswiese"),
                "Verwertung": st.session_state.get("moor_verwertung_val", None),
                "Folge": st.session_state.get("moor_folge_val", None),
                "Transport_gewuenscht": st.session_state.get("moor_transport_gewuenscht_val", "Nein"),
                "Transport_km": st.session_state.get("moor_transport_km_val", 20.0),
                "Lagerung_geplant": st.session_state.get("moor_lagerung_geplant_val", "Nein"),
                "Lagerung_art": st.session_state.get("moor_lagerung_art_val", None),
            }
        ]
    )
    st.download_button(
        label="⬇️ Auswahl & Parameter als CSV herunterladen",
        data=export_df.to_csv(index=False).encode("utf-8"),
        file_name="moor_bewertung_parameter.csv",
        mime="text/csv",
        key="b14_csv_download",
    )


def erstelle_vergleichstabelle_kulturen(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt):
    zeilen = []
    for nw_f in [e[0] for e in NASSWIESE_PFADE["Landwirtschaftliche Nutzung"]]:
        d = berechne_nasswiese_biomasse_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, "Landwirtschaftliche Nutzung", nw_f, None, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        zeilen.append(
            {
                "Kultur": "Nasswiese",
                "Option": nw_f,
                "Kosten_Bauer_EUR_a": round(flaechen_groesse * d["kosten_bauer_ha"], 2),
                "Erloes_EUR_a": round(flaechen_groesse * (bisherige_ertraege_pro_ha + d["erloes_ha"]), 2),
                "Netto_EUR_a": round(d["netto_gesamt"], 2),
            }
        )
    for sg_f in SEGGEN_VERWERTUNG_BASIS.keys():
        d = berechne_seggen_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, "Anpflanzung", sg_f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        zeilen.append(
            {
                "Kultur": "Seggen (Anpflanzung)",
                "Option": sg_f,
                "Kosten_Bauer_EUR_a": round(flaechen_groesse * d["kosten_bauer_ha"], 2),
                "Erloes_EUR_a": round(flaechen_groesse * (bisherige_ertraege_pro_ha + d["erloes_ha"]), 2),
                "Netto_EUR_a": round(d["netto_gesamt"], 2),
            }
        )
    for sc_f in SCHILF_VERWERTUNG_BASIS.keys():
        d = berechne_schilf_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, sc_f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        zeilen.append(
            {
                "Kultur": "Schilf",
                "Option": sc_f,
                "Kosten_Bauer_EUR_a": round(flaechen_groesse * d["kosten_bauer_ha"], 2),
                "Erloes_EUR_a": round(flaechen_groesse * (bisherige_ertraege_pro_ha + d["erloes_ha"]), 2),
                "Netto_EUR_a": round(d["netto_gesamt"], 2),
            }
        )
    for rg_f in ROHRGLANZGRAS_VERWERTUNG_BASIS.keys():
        d = berechne_rohrglanzgras_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, rg_f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
        )
        zeilen.append(
            {
                "Kultur": "Rohrglanzgras",
                "Option": rg_f,
                "Kosten_Bauer_EUR_a": round(flaechen_groesse * d["kosten_bauer_ha"], 2),
                "Erloes_EUR_a": round(flaechen_groesse * (bisherige_ertraege_pro_ha + d["erloes_ha"]), 2),
                "Netto_EUR_a": round(d["netto_gesamt"], 2),
            }
        )
    return pd.DataFrame(zeilen)


with st.expander("📊 Vergleichstabelle aller hinterlegten Kulturen & Verwertungen", expanded=False):
    df_vergleich = erstelle_vergleichstabelle_kulturen(
        st.session_state.get("moor_flaeche_val", 10.0),
        st.session_state.get("moor_ertrag_val", 800.0),
        st.session_state.get("moor_kaufkosten_val", 0.0),
    )
    st.dataframe(df_vergleich, use_container_width=True)

SCHWARZERLE_NUTZUNG_BASIS = {
    "Kurzumtrieb (Wertholz / Energieholz)": (820.00, 1450.00, "haeck_gross"),
    "Langumtrieb (Sägeholz / Möbelholz)": (690.00, 1890.00, "ballen"),
    "Hackschnitzel / Thermische Verwertung": (760.00, 1120.00, "haeck_gross"),
    "Bio- / Aktivkohle (Pyrolyse)": (1420.00, 1780.00, "kohle"),
}
ROHRKOLBEN_NUTZUNG_BASIS = {
    "Dämm- & Baustoffe (Faser / Platten)": (1150.00, 1640.00, "ballen"),
    "Einstreu / Tierwohl": (740.00, 680.00, "ballen"),
    "Biogas-Substrat / Thermisch": (680.00, 540.00, "haeck_gross"),
    "Pellets / Briketts": (960.00, 1190.00, "pellets"),
}


def berechne_schwarzerle_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etab_art,
    folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    faktor = SEGGEN_ETAB_FAKTOR.get(etab_art, 0.92) if etab_art in SEGGEN_ETAB_FAKTOR else 1.0
    etab_kost = SEGGEN_ETAB_KOSTEN.get(etab_art, 250.0) if etab_art in SEGGEN_ETAB_KOSTEN else 250.0
    k_prod, e_basis, grp = SCHWARZERLE_NUTZUNG_BASIS.get(folge, (780.00, 1150.00, "haeck_gross"))
    t_basis = 0.0
    if transport_gewuenscht == "Ja":
        t_map = SCHILF_TRANSPORT_MATRIZEN.get(grp, SCHILF_TRANSPORT_MATRIZEN["haeck_gross"])
        t_basis = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
    l_basis = seggen_lager_kosten_basis(grp, lager_art) if lagerung_geplant == "Ja" else 0.0
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = etab_kost + k_prod + (t_basis * faktor) + (l_basis * faktor) + kauf_ann_ha
    kosten_volk_ha = 850.0 + etab_kost + k_prod + (l_basis * faktor) + kauf_ann_ha
    erloes_ha = e_basis * faktor
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
    }


def berechne_rohrkolben_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etab_art,
    folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    faktor = SEGGEN_ETAB_FAKTOR.get(etab_art, 0.92) if etab_art in SEGGEN_ETAB_FAKTOR else 1.0
    etab_kost = SEGGEN_ETAB_KOSTEN.get(etab_art, 320.0) if etab_art in SEGGEN_ETAB_KOSTEN else 320.0
    k_prod, e_basis, grp = ROHRKOLBEN_NUTZUNG_BASIS.get(folge, (890.00, 1320.00, "ballen"))
    t_basis = 0.0
    if transport_gewuenscht == "Ja":
        t_map = SEGGEN_TRANSPORT_MATRIZEN.get(grp, SEGGEN_TRANSPORT_MATRIZEN["ballen"])
        t_basis = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
    l_basis = seggen_lager_kosten_basis(grp, lager_art) if lagerung_geplant == "Ja" else 0.0
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = etab_kost + k_prod + (t_basis * faktor) + (l_basis * faktor) + kauf_ann_ha
    kosten_volk_ha = 850.0 + etab_kost + k_prod + (l_basis * faktor) + kauf_ann_ha
    erloes_ha = e_basis * faktor
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
    }


with st.expander("🌲 Detail-Kalkulation Schwarzerle & Rohrkolben", expanded=False):
    b18_kultur = st.selectbox("Kultur auswählen:", ["Schwarzerle", "Rohrkolben"], key="b18_kultur")
    b18_etab = st.radio("Etablierungsart:", ["Anpflanzung", "Saat", "Natürliche Sukzession"], horizontal=True, key="b18_etab")
    b18_folgen_opts = list(SCHWARZERLE_NUTZUNG_BASIS.keys()) if b18_kultur == "Schwarzerle" else list(ROHRKOLBEN_NUTZUNG_BASIS.keys())
    b18_folge = st.selectbox("Nutzungspfad:", b18_folgen_opts, key="b18_folge")
    b18_t_gew = st.radio("Transport einplanen?", ["Nein", "Ja"], horizontal=True, key="b18_t_gew")
    b18_t_bek = st.radio("Entfernung bekannt?", ["Ja", "Nein"], horizontal=True, key="b18_t_bek") if b18_t_gew == "Ja" else "Nein"
    b18_t_km = (
        st.selectbox(
            "Entfernung (km):",
            [5.0, 10.0, 20.0, 30.0, 50.0],
            index=2,
            format_func=lambda x: f"{x:g} km",
            key="b18_t_km",
        )
        if (b18_t_gew == "Ja" and b18_t_bek == "Ja")
        else 20.0
    )
    b18_l_gew = st.radio("Lagerung einplanen?", ["Nein", "Ja"], horizontal=True, key="b18_l_gew")
    b18_grp = SCHWARZERLE_NUTZUNG_BASIS[b18_folge][2] if b18_kultur == "Schwarzerle" else ROHRKOLBEN_NUTZUNG_BASIS[b18_folge][2]
    b18_l_art = st.selectbox("Lagerart:", seggen_lager_optionen_fuer_gruppe(b18_grp), key="b18_l_art") if b18_l_gew == "Ja" else None
    b18_flaeche = st.session_state.get("moor_flaeche_val", 10.0)
    b18_ertrag = st.session_state.get("moor_ertrag_val", 800.0)
    b18_kauf = st.session_state.get("moor_kaufkosten_val", 0.0)
    b18_res = (
        berechne_schwarzerle_kosten_und_erloes(b18_flaeche, b18_ertrag, b18_etab, b18_folge, b18_t_gew, b18_t_bek, b18_t_km, b18_l_gew, b18_l_art, b18_kauf)
        if b18_kultur == "Schwarzerle"
        else berechne_rohrkolben_kosten_und_erloes(b18_flaeche, b18_ertrag, b18_etab, b18_folge, b18_t_gew, b18_t_bek, b18_t_km, b18_l_gew, b18_l_art, b18_kauf)
    )
    c18_1, c18_2, c18_3 = st.columns(3)
    c18_1.metric("Kosten Bauer / Jahr", f"{b18_flaeche * b18_res['kosten_bauer_ha']:,.2f} €")
    c18_2.metric("Kosten Volkswirtschaft / Jahr", f"{b18_flaeche * b18_res['kosten_volk_ha']:,.2f} €")
    c18_3.metric("Netto-Ertrag / Jahr", f"{b18_res['netto_gesamt']:,.2f} €")

with st.expander("🔍 Filter & Sortierung für Kultur-Vergleichstabelle", expanded=False):
    b19_flaeche = st.session_state.get("moor_flaeche_val", 10.0)
    b19_ertrag = st.session_state.get("moor_ertrag_val", 800.0)
    b19_kauf = st.session_state.get("moor_kaufkosten_val", 0.0)
    b19_df = erstelle_vergleichstabelle_kulturen(b19_flaeche, b19_ertrag, b19_kauf)
    for k_name, f_obj in [("Schwarzerle", berechne_schwarzerle_kosten_und_erloes), ("Rohrkolben", berechne_rohrkolben_kosten_und_erloes)]:
        n_map = SCHWARZERLE_NUTZUNG_BASIS if k_name == "Schwarzerle" else ROHRKOLBEN_NUTZUNG_BASIS
        for n_key in n_map.keys():
            d_tmp = f_obj(b19_flaeche, b19_ertrag, "Anpflanzung", n_key, "Nein", "Nein", 20.0, "Nein", None, b19_kauf)
            b19_df = pd.concat(
                [
                    b19_df,
                    pd.DataFrame(
                        [
                            {
                                "Kultur": f"{k_name} (Anpflanzung)",
                                "Option": n_key,
                                "Kosten_Bauer_EUR_a": round(b19_flaeche * d_tmp["kosten_bauer_ha"], 2),
                                "Erloes_EUR_a": round(b19_flaeche * (b19_ertrag + d_tmp["erloes_ha"]), 2),
                                "Netto_EUR_a": round(d_tmp["netto_gesamt"], 2),
                            }
                        ]
                    ),
                ],
                ignore_index=True,
            )
    b19_kulturen = ["Alle"] + sorted(b19_df["Kultur"].unique().tolist())
    b19_wahl_kultur = st.selectbox("Kultur filtern:", b19_kulturen, key="b19_filter_kultur")
    b19_sort_spalte = st.selectbox("Sortieren nach:", ["Netto_EUR_a", "Erloes_EUR_a", "Kosten_Bauer_EUR_a"], key="b19_sort_spalte")
    b19_aufsteigend = st.checkbox("Aufsteigend sortieren", value=False, key="b19_sort_asc")
    b19_gefiltert = b19_df if b19_wahl_kultur == "Alle" else b19_df[b19_df["Kultur"] == b19_wahl_kultur]
    b19_gefiltert = b19_gefiltert.sort_values(by=b19_sort_spalte, ascending=b19_aufsteigend).reset_index(drop=True)
    st.dataframe(b19_gefiltert, use_container_width=True)

with st.expander("📈 Sensitivitäts- & Flächen-Check (1 bis 50 ha)", expanded=False):
    b20_kultur = st.selectbox(
        "Kultur für Flächenkurve:",
        ["Nasswiese (Heu)", "Seggen (Anpflanzung – Gepresste Ballen)", "Schilf (Dachreet / Baustoff)", "Rohrglanzgras (Bio- / Aktivkohle (Pyrolyse))"],
        key="b20_kultur",
    )
    b20_ertrag = st.session_state.get("moor_ertrag_val", 800.0)
    b20_kauf = st.session_state.get("moor_kaufkosten_val", 0.0)
    b20_ha_werte = [1, 5, 10, 20, 30, 50]
    b20_netto_kurve = []
    for h_val in b20_ha_werte:
        if b20_kultur == "Nasswiese (Heu)":
            val_n = berechne_nasswiese_biomasse_kosten_und_erloes(float(h_val), b20_ertrag, "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, b20_kauf)["netto_gesamt"]
        elif b20_kultur == "Seggen (Anpflanzung – Gepresste Ballen)":
            val_n = berechne_seggen_kosten_und_erloes(float(h_val), b20_ertrag, "Anpflanzung", "Gepresste Ballen (Feldrand -> Verbrennung / Industrie)", "Nein", "Nein", 20.0, "Nein", None, b20_kauf)["netto_gesamt"]
        elif b20_kultur == "Schilf (Dachreet / Baustoff)":
            val_n = berechne_schilf_kosten_und_erloes(float(h_val), b20_ertrag, "Dachreet / Baustoff", "Nein", "Nein", 20.0, "Nein", None, b20_kauf)["netto_gesamt"]
        else:
            val_n = berechne_rohrglanzgras_kosten_und_erloes(float(h_val), b20_ertrag, "Bio- / Aktivkohle (Pyrolyse)", "Nein", "Nein", 20.0, "Nein", None, b20_kauf)["netto_gesamt"]
        b20_netto_kurve.append(round(val_n, 2))
    fig_b20 = go.Figure()
    fig_b20.add_trace(go.Scatter(x=b20_ha_werte, y=b20_netto_kurve, mode="lines+markers", name="Netto-Ertrag (€/Jahr)"))
    fig_b20.update_layout(title=f"Netto-Ertrag nach Fläche: {b20_kultur}", xaxis_title="Fläche (ha)", yaxis_title="Netto-Ertrag (€/Jahr)", template="plotly_white")
    st.plotly_chart(fig_b20, use_container_width=True)

TORFMOOS_20J_VS_DIREKT = {
    "Verbands- & Hygieneartikel": {
        "Abgetrocknetes Moor": {"20j": (3482.75, 9000.00), "direkt": (12032.75, 9000.00)},
        "Ehemaliges Moorgrasland": {"20j": (3282.75, 9500.00), "direkt": (8032.75, 9500.00)},
        "Schwimmende Matten ohne Vorbehandlung": {"20j": (3632.75, 10000.00), "direkt": (15032.75, 10000.00)},
        "Vorbehandelte Sphagnum-Matten": {"20j": (3782.75, 10800.00), "direkt": (18032.75, 10800.00)},
    },
    "Absorptionsmittel & Wasserfilter": {
        "Abgetrocknetes Moor": {"20j": (2282.75, 4500.00), "direkt": (10832.75, 4500.00)},
        "Ehemaliges Moorgrasland": {"20j": (2082.75, 4750.00), "direkt": (6832.75, 4750.00)},
        "Schwimmende Matten ohne Vorbehandlung": {"20j": (2432.75, 5000.00), "direkt": (13832.75, 5000.00)},
        "Vorbehandelte Sphagnum-Matten": {"20j": (2582.75, 5400.00), "direkt": (16832.75, 5400.00)},
    },
    "Gartenbau-Substrat": {
        "Abgetrocknetes Moor": {"20j": (1702.00, 4050.00), "direkt": (10252.00, 4050.00)},
        "Ehemaliges Moorgrasland": {"20j": (1502.00, 4275.00), "direkt": (6252.00, 4275.00)},
        "Schwimmende Matten ohne Vorbehandlung": {"20j": (1852.00, 4500.00), "direkt": (13252.00, 4500.00)},
        "Vorbehandelte Sphagnum-Matten": {"20j": (2002.00, 4860.00), "direkt": (16252.00, 4860.00)},
    },
}


def berechne_torfmoos_modus(flaechen_groesse, bisherige_ertraege_pro_ha, standort, verwertung, modus, mit_sonnentau, kaufkosten_gesamt):
    st_info = TORFMOOS_STANDORTE.get(standort, TORFMOOS_STANDORTE["Abgetrocknetes Moor"])
    if verwertung in TORFMOOS_20J_VS_DIREKT:
        m_key = "direkt" if modus == "Direkt (ohne 20-Jahres-Verteilung)" else "20j"
        kosten_basis, erloes_basis = TORFMOOS_20J_VS_DIREKT[verwertung].get(standort, TORFMOOS_20J_VS_DIREKT[verwertung]["Abgetrocknetes Moor"])[m_key]
    elif verwertung == "Kultursubstrate herstellen (Weißtorf)":
        erloes_basis = st_info["weisstorf_erloes"]
        kosten_basis = (st_info["etab_ha"] if modus == "Direkt (ohne 20-Jahres-Verteilung)" else st_info["etab_ha"] / 20.0) + 2775.0
    elif verwertung == "Kultursubstrate herstellen (Orchideenzucht)":
        erloes_basis = st_info["orchidee_erloes"]
        kosten_basis = (st_info["etab_ha"] if modus == "Direkt (ohne 20-Jahres-Verteilung)" else st_info["etab_ha"] / 20.0) + 2775.0
    else:
        erloes_basis = st_info["saatgut_erloes"]
        kosten_basis = (st_info["etab_ha"] if modus == "Direkt (ohne 20-Jahres-Verteilung)" else st_info["etab_ha"] / 20.0) + 2775.0
    if mit_sonnentau == "Ja":
        kosten_basis += 650.0 + 650.0 + 3675.0
        erloes_basis += 15750.0
    kauf_ann_ha = (kaufkosten_gesamt / 10.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = kosten_basis + kauf_ann_ha
    kosten_volk_ha = 850.0 + kosten_basis + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_basis) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "kosten_volk_ha": kosten_volk_ha,
        "erloes_ha": erloes_basis,
        "netto_gesamt": netto_gesamt,
    }


with st.expander("🌿 Torfmoos-Kalkulation (20-Jahres-Verteilung vs. Direkt)", expanded=False):
    b22_standort = st.selectbox("Untergrund / System (Torfmoos):", list(TORFMOOS_STANDORTE.keys()), key="b22_standort")
    b22_verwertung = st.selectbox(
        "Verwertung (Torfmoos):",
        ["Kultursubstrate herstellen (Weißtorf)", "Kultursubstrate herstellen (Orchideenzucht)", "Saatgut ernten", "Verbands- & Hygieneartikel", "Absorptionsmittel & Wasserfilter", "Gartenbau-Substrat"],
        key="b22_verwertung",
    )
    b22_modus = st.radio("Kostenansatz:", ["20-Jahres-Verteilung", "Direkt (ohne 20-Jahres-Verteilung)"], horizontal=True, key="b22_modus")
    b22_sonnentau = st.radio("Sonnentau (Co-Kultur) einbeziehen?", ["Nein", "Ja"], horizontal=True, key="b22_sonnentau")
    b22_flaeche = st.session_state.get("moor_flaeche_val", 10.0)
    b22_ertrag = st.session_state.get("moor_ertrag_val", 800.0)
    b22_kauf = st.session_state.get("moor_kaufkosten_val", 0.0)
    b22_res = berechne_torfmoos_modus(b22_flaeche, b22_ertrag, b22_standort, b22_verwertung, b22_modus, b22_sonnentau, b22_kauf)
    c22_1, c22_2, c22_3 = st.columns(3)
    c22_1.metric("Kosten Bauer / Jahr", f"{b22_flaeche * b22_res['kosten_bauer_ha']:,.2f} €")
    c22_2.metric("Kosten Volkswirtschaft / Jahr", f"{b22_flaeche * b22_res['kosten_volk_ha']:,.2f} €")
    c22_3.metric("Netto-Ertrag / Jahr", f"{b22_res['netto_gesamt']:,.2f} €")


def erstelle_gesamt_szenario_df(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland):
    zeilen = []
    for pv_sub in ["Ohne Zusatzkultur", "Nasswiese", "Torfmoos", "Tierhaltung"]:
        if pv_sub == "Torfmoos":
            d_t = berechne_torfmoos_modus(flaechen_groesse, bisherige_ertraege_pro_ha, "Abgetrocknetes Moor", "Saatgut ernten", "20-Jahres-Verteilung", "Nein", kaufkosten_gesamt)
            kb = flaechen_groesse * (33000.0 + d_t["kosten_bauer_ha"])
            kv = flaechen_groesse * (33850.0 + d_t["kosten_bauer_ha"])
            erl = flaechen_groesse * (bisherige_ertraege_pro_ha + 2.50 + d_t["erloes_ha"])
        elif pv_sub == "Tierhaltung":
            d_th = berechne_tierhaltung_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, "Wasserbüffel", "Wasserbüffel", "Teilweidesystem", "Fleisch", kaufkosten_gesamt, True)
            kb = flaechen_groesse * (33000.0 + d_th["bereitstellung"] + d_th["tier_kosten"]) + (kaufkosten_gesamt / 10.0)
            kv = flaechen_groesse * (33850.0 + d_th["bereitstellung"] + d_th["tier_kosten"]) + (kaufkosten_gesamt / 10.0)
            erl = flaechen_groesse * (bisherige_ertraege_pro_ha + 2.50 + d_th["erloes_ha"])
        elif pv_sub == "Nasswiese":
            d_nw = berechne_nasswiese_biomasse_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt)
            kb = flaechen_groesse * (33000.0 + d_nw["kosten_bauer_ha"])
            kv = flaechen_groesse * (33850.0 + d_nw["kosten_bauer_ha"])
            erl = flaechen_groesse * (bisherige_ertraege_pro_ha + 2.50 + d_nw["erloes_ha"])
        else:
            kb = flaechen_groesse * 33000.0 + (kaufkosten_gesamt / 10.0)
            kv = flaechen_groesse * 33850.0 + (kaufkosten_gesamt / 10.0)
            erl = flaechen_groesse * (bisherige_ertraege_pro_ha + 2.50)
        zeilen.append(
            {
                "Szenario": f"Paludi-PV ({pv_sub})",
                "Strom_MWh_a": round(flaechen_groesse * PV_STROM_MWH_HA.get(bundesland, 450.0), 1),
                "Kosten_Bauer_EUR_a": round(kb, 2),
                "Kosten_Volk_EUR_a": round(kv, 2),
                "Erloes_EUR_a": round(erl, 2),
                "Netto_EUR_a": round(erl - kb, 2),
            }
        )
    return pd.DataFrame(zeilen)


with st.expander("☀️ Paludi-PV Szenario-Matrix (inkl. Stromerzeugung nach Bundesland)", expanded=False):
    b24_df = erstelle_gesamt_szenario_df(
        st.session_state.get("moor_flaeche_val", 10.0),
        st.session_state.get("moor_ertrag_val", 800.0),
        st.session_state.get("moor_kaufkosten_val", 0.0),
        st.session_state.get("moor_bundesland_val", "Schleswig-Holstein"),
    )
    st.dataframe(b24_df, use_container_width=True)


def erstelle_gesamtexport_df(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland):
    df_k = erstelle_vergleichstabelle_kulturen(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt).copy()
    df_k.insert(0, "Bereich", "Paludikultur")
    df_pv = erstelle_gesamt_szenario_df(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland).copy()
    df_pv_norm = pd.DataFrame(
        {
            "Bereich": "Paludi-PV",
            "Kultur": df_pv["Szenario"],
            "Option": df_pv["Strom_MWh_a"].astype(str) + " MWh/a",
            "Kosten_Bauer_EUR_a": df_pv["Kosten_Bauer_EUR_a"],
            "Erloes_EUR_a": df_pv["Erloes_EUR_a"],
            "Netto_EUR_a": df_pv["Netto_EUR_a"],
        }
    )
    return pd.concat([df_k, df_pv_norm], ignore_index=True)


with st.expander("💾 Gesamtexport aller Szenarien & Kulturen (CSV)", expanded=False):
    b26_flaeche = st.session_state.get("moor_flaeche_val", 10.0)
    b26_ertrag = st.session_state.get("moor_ertrag_val", 800.0)
    b26_kauf = st.session_state.get("moor_kaufkosten_val", 0.0)
    b26_land = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    b26_df = erstelle_gesamtexport_df(b26_flaeche, b26_ertrag, b26_kauf, b26_land)
    st.dataframe(b26_df, use_container_width=True)
    st.download_button(
        label="⬇️ Gesamttabelle als CSV herunterladen",
        data=b26_df.to_csv(index=False).encode("utf-8"),
        file_name="klima_berechnung_gesamtexport.csv",
        mime="text/csv",
        key="b26_gesamt_csv_download",
    )


def berechne_co2_kosten_kennzahlen(kosten_bauer_jahr, kosten_volk_jahr, co2_minderung_moor):
    k_t_bauer = (kosten_bauer_jahr / co2_minderung_moor) if co2_minderung_moor > 0 else 0.0
    k_t_volk = (kosten_volk_jahr / co2_minderung_moor) if co2_minderung_moor > 0 else 0.0
    return {"kosten_pro_t_bauer": round(k_t_bauer, 2), "kosten_pro_t_volk": round(k_t_volk, 2)}


with st.expander("🧮 CO₂-Abscheidungskosten pro Tonne (Schnellrechner)", expanded=False):
    b28_flaeche = st.session_state.get("moor_flaeche_val", 10.0)
    b28_moortyp = st.session_state.get("moor_typ_val", "Hochmoor")
    b28_vorher = st.session_state.get("moor_vorher_val", "Grünland")
    b28_basis_co2 = {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(b28_moortyp, 24.0)
    b28_co2_t = b28_flaeche * b28_basis_co2 * (1.15 if b28_vorher == "Ackerland" else 1.0)
    b28_k_bauer = st.number_input("Jahreskosten Bauer (€):", min_value=0.0, value=float(b28_flaeche * 1200.0), step=100.0, key="b28_kb")
    b28_k_volk = st.number_input("Jahreskosten Volkswirtschaft (€):", min_value=0.0, value=float(b28_flaeche * 2050.0), step=100.0, key="b28_kv")
    b28_kz = berechne_co2_kosten_kennzahlen(b28_k_bauer, b28_k_volk, b28_co2_t)
    c28_1, c28_2, c28_3 = st.columns(3)
    c28_1.metric("CO₂-Minderung / Jahr", f"{b28_co2_t:,.1f} t CO₂")
    c28_2.metric("Kosten / t CO₂ (Bauer)", f"{b28_kz['kosten_pro_t_bauer']:,.2f} € / t")
    c28_3.metric("Kosten / t CO₂ (Volkswirtschaft)", f"{b28_kz['kosten_pro_t_volk']:,.2f} € / t")

if "b29_kb_active" not in st.session_state:
    st.session_state.b29_kb_active = None
if "b29_kv_active" not in st.session_state:
    st.session_state.b29_kv_active = None
if "b29_netto_active" not in st.session_state:
    st.session_state.b29_netto_active = None


def b29_werte_uebernehmen(kb_val, kv_val, netto_val, quelle_label):
    st.session_state.b29_kb_active = float(kb_val)
    st.session_state.b29_kv_active = float(kv_val)
    st.session_state.b29_netto_active = float(netto_val)
    st.session_state["b29_quelle"] = quelle_label


with st.expander("🔗 Aktive Detailwerte in den Session-State übernehmen", expanded=False):
    b29_flaeche = st.session_state.get("moor_flaeche_val", 10.0)
    b29_ertrag = st.session_state.get("moor_ertrag_val", 800.0)
    b29_kauf = st.session_state.get("moor_kaufkosten_val", 0.0)
    b29_bew = st.session_state.get("moor_bewirtschaftung_val", "Nasswiese")
    if st.button("Aktuelle Auswahl aus Schritt 3 als aktive Werte sichern", key="b29_btn_sync"):
        if b29_bew == "Seggen":
            d29 = berechne_seggen_kosten_und_erloes(
                b29_flaeche,
                b29_ertrag,
                st.session_state.get("moor_etablierung_val", "Natürliche Sukzession"),
                st.session_state.get("moor_folge_val") or "Gepresste Ballen (Feldrand -> Verbrennung / Industrie)",
                st.session_state.get("moor_transport_gewuenscht_val", "Nein"),
                st.session_state.get("moor_transport_bekannt_val", "Nein"),
                st.session_state.get("moor_transport_km_val", 20.0),
                st.session_state.get("moor_lagerung_geplant_val", "Nein"),
                st.session_state.get("moor_lagerung_art_val"),
                b29_kauf,
            )
            b29_werte_uebernehmen(b29_flaeche * d29["kosten_bauer_ha"], b29_flaeche * d29["kosten_volk_ha"], d29["netto_gesamt"], "Seggen")
        elif b29_bew == "Torfmoos":
            d29 = berechne_torfmoos_kosten_und_erloes(
                b29_flaeche,
                b29_ertrag,
                st.session_state.get("moor_torfmoos_standort_val", "Abgetrocknetes Moor"),
                st.session_state.get("moor_verwertung_val") or "Kultursubstrate herstellen (Weißtorf)",
                st.session_state.get("moor_torfmoos_sonnentau_val", "Nein"),
                st.session_state.get("moor_transport_gewuenscht_val", "Nein"),
                st.session_state.get("moor_transport_bekannt_val", "Nein"),
                st.session_state.get("moor_transport_km_val", 20.0),
                st.session_state.get("moor_lagerung_geplant_val", "Nein"),
                st.session_state.get("moor_lagerung_art_val"),
                b29_kauf,
            )
            b29_werte_uebernehmen(b29_flaeche * d29["kosten_bauer_ha"], b29_flaeche * d29["kosten_volk_ha"], d29["netto_gesamt"], "Torfmoos")
        else:
            d29 = berechne_nasswiese_biomasse_kosten_und_erloes(
                b29_flaeche,
                b29_ertrag,
                st.session_state.get("moor_verwertung_val") or "Landwirtschaftliche Nutzung",
                st.session_state.get("moor_folge_val") or "Heu",
                st.session_state.get("moor_unter_folge_val"),
                st.session_state.get("moor_transport_gewuenscht_val", "Nein"),
                st.session_state.get("moor_transport_bekannt_val", "Nein"),
                st.session_state.get("moor_transport_km_val", 20.0),
                st.session_state.get("moor_lagerung_geplant_val", "Nein"),
                st.session_state.get("moor_lagerung_art_val"),
                b29_kauf,
            )
            b29_werte_uebernehmen(b29_flaeche * d29["kosten_bauer_ha"], b29_flaeche * d29["kosten_volk_ha"], d29["netto_gesamt"], "Nasswiese")
    if st.session_state.b29_netto_active is not None:
        st.info(
            f"Gesichert ({st.session_state.get('b29_quelle', '')}): Bauer {st.session_state.b29_kb_active:,.2f} € | Volk {st.session_state.b29_kv_active:,.2f} € | Netto {st.session_state.b29_netto_active:,.2f} €"
        )

with st.expander("📌 Gesicherte Detailwerte & Vergleich mit BECCS", expanded=False):
    b30_kb = st.session_state.get("b29_kb_active")
    b30_kv = st.session_state.get("b29_kv_active")
    b30_netto = st.session_state.get("b29_netto_active")
    if b30_netto is not None:
        c30_1, c30_2, c30_3 = st.columns(3)
        c30_1.metric("Gesicherte Kosten Bauer / a", f"{b30_kb:,.2f} €")
        c30_2.metric("Gesicherte Kosten Volk / a", f"{b30_kv:,.2f} €")
        c30_3.metric("Gesicherter Netto-Ertrag / a", f"{b30_netto:,.2f} €")
        b30_jahre = list(range(1, 11))
        fig30 = go.Figure()
        fig30.add_trace(go.Scatter(x=b30_jahre, y=[b30_netto * j for j in b30_jahre], mode="lines+markers", name="Gesicherter Moor-Nettoertrag (€)"))
        fig30.add_trace(go.Scatter(x=b30_jahre, y=[b30_kv * j for j in b30_jahre], mode="lines", name="Gesicherte Moor-Kosten Volkswirtschaft (€)"))
        fig30.update_layout(title="10-Jahres-Verlauf der gesicherten Moor-Detailwerte", xaxis_title="Jahre", yaxis_title="Euro (€)", template="plotly_white")
        st.plotly_chart(fig30, use_container_width=True)
    else:
        st.caption("Noch keine Detailwerte über Block 29 gesichert.")


def berechne_amortisation_jahre(investition_gesamt, jaehrlicher_netto_ertrag):
    if jaehrlicher_netto_ertrag is None or jaehrlicher_netto_ertrag <= 0:
        return None
    if investition_gesamt is None or investition_gesamt <= 0:
        return 0.0
    return round(investition_gesamt / jaehrlicher_netto_ertrag, 2)


with st.expander("⏳ Grobe Amortisations- & Break-even-Abschätzung", expanded=False):
    b32_inv = st.number_input("Angesetzte Anfangs- / Kaufkosten (€):", min_value=0.0, value=float(st.session_state.get("moor_kaufkosten_val", 0.0)), step=1000.0, key="b32_inv")
    b32_netto_default = float(st.session_state.get("b29_netto_active") or 0.0)
    b32_netto = st.number_input("Jährlicher Netto-Ertrag (€/Jahr):", value=b32_netto_default, step=250.0, key="b32_netto")
    b32_jahre = berechne_amortisation_jahre(b32_inv, b32_netto)
    if b32_jahre is None:
        st.warning("Bei negativem oder null liegendem jährlichem Netto-Ertrag ergibt sich keine positive Amortisationsdauer.")
    else:
        st.success(f"Rechnerische Amortisationsdauer: **{b32_jahre:,.2f} Jahre**")

if st.session_state.get("b29_netto_active") is not None and st.session_state.get("moor_step", 0) == 2:
    st.markdown("---")
    st.subheader("🔄 Live-Übernahme der gesicherten Detailwerte")
    b33_kb = float(st.session_state.get("b29_kb_active", 0.0))
    b33_kv = float(st.session_state.get("b29_kv_active", 0.0))
    b33_netto = float(st.session_state.get("b29_netto_active", 0.0))
    b33_quelle = st.session_state.get("b29_quelle", "Detailauswahl")
    b33_flaeche = float(st.session_state.get("moor_flaeche_val", 10.0))
    b33_moortyp = st.session_state.get("moor_typ_val", "Hochmoor")
    b33_vorher = st.session_state.get("moor_vorher_val", "Grünland")
    b33_co2_t = b33_flaeche * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(b33_moortyp, 24.0) * (1.15 if b33_vorher == "Ackerland" else 1.0)
    b33_kt_bauer = (b33_kb / b33_co2_t) if b33_co2_t > 0 else 0.0
    b33_kt_volk = (b33_kv / b33_co2_t) if b33_co2_t > 0 else 0.0
    c33_1, c33_2 = st.columns(2)
    with c33_1:
        st.metric(label=f"Kosten / Jahr Bauer ({b33_quelle})", value=f"{b33_kb:,.2f} €")
        st.metric(label=f"Kosten / Jahr Volkswirtschaft ({b33_quelle})", value=f"{b33_kv:,.2f} €")
        st.metric(label="Kosten / t CO₂ (Bauer – aktiv)", value=f"{b33_kt_bauer:,.2f} € / t CO₂")
    with c33_2:
        st.metric(label=f"Netto-Ertrag / Jahr ({b33_quelle})", value=f"{b33_netto:,.2f} €")
        st.metric(label="Kosten / t CO₂ (Volkswirtschaft – aktiv)", value=f"{b33_kt_volk:,.2f} € / t CO₂")
        st.metric(label="10-Jahres-Nettoertrag (aktiv)", value=f"{b33_netto * 10.0:,.2f} €")


def erstelle_vergleichstabelle_mit_beccs(
    flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland, beccs_kosten_firma_a, beccs_kosten_volk_a, beccs_netto_a
):
    df_basis = erstelle_gesamtexport_df(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland).copy()
    zeile_beccs = pd.DataFrame(
        [
            {
                "Bereich": "BECCS",
                "Kultur": "BECCS-Anlage",
                "Option": "Aktuelle Tab-2-Parameter",
                "Kosten_Bauer_EUR_a": round(float(beccs_kosten_firma_a), 2),
                "Erloes_EUR_a": round(float(beccs_kosten_firma_a + beccs_netto_a), 2),
                "Netto_EUR_a": round(float(beccs_netto_a), 2),
            }
        ]
    )
    df_komplett = pd.concat([df_basis, zeile_beccs], ignore_index=True)
    df_komplett["Kosten_Volk_EUR_a"] = df_komplett.apply(
        lambda r: round(float(beccs_kosten_volk_a), 2) if r["Bereich"] == "BECCS" else round(float(r["Kosten_Bauer_EUR_a"]) + float(flaechen_groesse) * 850.0, 2),
        axis=1,
    )
    return df_komplett


with st.expander("⚖️ Gesamtvergleich: Moor-Optionen vs. BECCS (inkl. Volkswirtschaft)", expanded=False):
    b35_flaeche = float(st.session_state.get("moor_flaeche_val", 10.0))
    b35_ertrag = float(st.session_state.get("moor_ertrag_val", 800.0))
    b35_kauf = float(st.session_state.get("moor_kaufkosten_val", 0.0))
    b35_land = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    b35_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(
        st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0
    )
    b35_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(
        st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0
    )
    b35_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(
        st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0
    )
    b35_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b35_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b35_grad = float(st.session_state.get("beccs_grad", 90))
    b35_preis = float(st.session_state.get("beccs_preis", 120.0))
    b35_co2 = b35_menge * 1.2 * (b35_grad / 100.0)
    b35_k_firma = ((b35_tech_f + b35_herk_f + b35_bio_f) * b35_co2 + b35_bau * 15.0) if b35_co2 > 0 else 0.0
    b35_k_volk = b35_k_firma * 0.4
    b35_netto = (b35_co2 * b35_preis) - b35_k_firma
    b35_df = erstelle_vergleichstabelle_mit_beccs(b35_flaeche, b35_ertrag, b35_kauf, b35_land, b35_k_firma, b35_k_volk, b35_netto)
    b35_bereich = st.selectbox("Bereich filtern:", ["Alle", "Paludikultur", "Paludi-PV", "BECCS"], key="b35_bereich_filter")
    b35_view = b35_df if b35_bereich == "Alle" else b35_df[b35_df["Bereich"] == b35_bereich]
    st.dataframe(b35_view.sort_values(by="Netto_EUR_a", ascending=False).reset_index(drop=True), use_container_width=True)
    st.download_button(
        label="⬇️ Gesamtvergleich (Moor + Paludi-PV + BECCS) als CSV laden",
        data=b35_view.to_csv(index=False).encode("utf-8"),
        file_name="gesamtvergleich_moor_paludipv_beccs.csv",
        mime="text/csv",
        key="b35_csv_download",
    )

with st.expander("🧭 Checkliste & Abschluss-Hinweise für das Bewertungsmodell", expanded=False):
    st.markdown(
        """
- **Vollständigkeit der Kulturen:** Nasswiese, Tierhaltung (inkl. Wildgatter), Seggen, Torfmoos (inkl. Sonnentau und 20-Jahres-/Direkt-Ansatz), Paludi-PV, Schilf, Rohrglanzgras, Schwarzerle und Rohrkolben sind in eigenen Rechenmodellen bzw. Expandern abgebildet.
- **Logistik-Regeln:** Unbekannte Transportentfernungen nutzen den Mittelwert aus 20 km und 30 km; nicht witterungsbeständige Lageroptionen werden ausgeblendet.
- **Transparenz:** Alle Tabellen- und Zusatzrechnungen können über CSV-Exporte für die weitere Auswertung in Excel oder die wissenschaftliche Dokumentation gesichert werden.
        """
    )


def berechne_10_jahres_reihen(netto_moor_a, kosten_volk_moor_a, kosten_firma_beccs_a, kosten_volk_beccs_a, jahre_anzahl=10):
    jahre = list(range(1, jahre_anzahl + 1))
    return {
        "jahre": jahre,
        "moor_netto_kum": [round(float(netto_moor_a) * j, 2) for j in jahre],
        "moor_volk_kum": [round(float(kosten_volk_moor_a) * j, 2) for j in jahre],
        "beccs_firma_kum": [round(float(kosten_firma_beccs_a) * j, 2) for j in jahre],
        "beccs_volk_kum": [round(float(kosten_volk_beccs_a) * j, 2) for j in jahre],
    }


with st.expander("📈 Erweiterter 10-Jahres-Vergleich (inkl. gesicherter Detailwerte)", expanded=False):
    b38_flaeche = float(st.session_state.get("moor_flaeche_val", 10.0))
    b38_ertrag = float(st.session_state.get("moor_ertrag_val", 800.0))
    b38_kauf = float(st.session_state.get("moor_kaufkosten_val", 0.0))
    b38_use_active = st.session_state.get("b29_netto_active") is not None
    if b38_use_active:
        b38_moor_netto = float(st.session_state.get("b29_netto_active", 0.0))
        b38_moor_volk = float(st.session_state.get("b29_kv_active", 0.0))
        b38_quelle_txt = f"Gesichert ({st.session_state.get('b29_quelle', 'Detail')})"
    else:
        b38_nw = berechne_nasswiese_biomasse_kosten_und_erloes(b38_flaeche, b38_ertrag, "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, b38_kauf)
        b38_moor_netto = float(b38_nw["netto_gesamt"])
        b38_moor_volk = float(b38_flaeche * b38_nw["kosten_volk_ha"])
        b38_quelle_txt = "Standard (Nasswiese – Heu)"
    b38_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(
        st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0
    )
    b38_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(
        st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0
    )
    b38_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(
        st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0
    )
    b38_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b38_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b38_grad = float(st.session_state.get("beccs_grad", 90))
    b38_co2 = b38_menge * 1.2 * (b38_grad / 100.0)
    b38_beccs_firma = ((b38_tech_f + b38_herk_f + b38_bio_f) * b38_co2 + b38_bau * 15.0) if b38_co2 > 0 else 0.0
    b38_beccs_volk = b38_beccs_firma * 0.4
    b38_reihen = berechne_10_jahres_reihen(b38_moor_netto, b38_moor_volk, b38_beccs_firma, b38_beccs_volk)
    fig38 = go.Figure()
    fig38.add_trace(go.Scatter(x=b38_reihen["jahre"], y=b38_reihen["moor_netto_kum"], mode="lines+markers", name=f"Moor Netto kum. [{b38_quelle_txt}]", line=dict(color="green", dash="dash")))
    fig38.add_trace(go.Scatter(x=b38_reihen["jahre"], y=b38_reihen["moor_volk_kum"], mode="lines", name="Moor Kosten Volkswirtschaft kum.", line=dict(color="green", dash="solid")))
    fig38.add_trace(go.Scatter(x=b38_reihen["jahre"], y=b38_reihen["beccs_firma_kum"], mode="lines", name="BECCS Kosten Firma kum.", line=dict(color="blue", dash="dash")))
    fig38.add_trace(go.Scatter(x=b38_reihen["jahre"], y=b38_reihen["beccs_volk_kum"], mode="lines", name="BECCS Kosten Volkswirtschaft kum.", line=dict(color="blue", dash="solid")))
    fig38.update_layout(title="Kumulierter 10-Jahres-Vergleich (Moor vs. BECCS)", xaxis_title="Jahre", yaxis_title="Euro (€)", template="plotly_white")
    st.plotly_chart(fig38, use_container_width=True)
    st.dataframe(
        pd.DataFrame(
            {
                "Jahr": b38_reihen["jahre"],
                "Moor_Netto_kum_EUR": b38_reihen["moor_netto_kum"],
                "Moor_Volk_Kosten_kum_EUR": b38_reihen["moor_volk_kum"],
                "BECCS_Firma_Kosten_kum_EUR": b38_reihen["beccs_firma_kum"],
                "BECCS_Volk_Kosten_kum_EUR": b38_reihen["beccs_volk_kum"],
            }
        ),
        use_container_width=True,
    )


def erstelle_top_optionen_ranking(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland, top_n=5):
    df_all = erstelle_gesamtexport_df(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland).copy()
    return df_all.sort_values(by="Netto_EUR_a", ascending=False).head(top_n).reset_index(drop=True)


with st.expander("🏅 Top-5 Optionen nach jährlichem Netto-Ertrag", expanded=False):
    b40_df = erstelle_top_optionen_ranking(
        float(st.session_state.get("moor_flaeche_val", 10.0)),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
        st.session_state.get("moor_bundesland_val", "Schleswig-Holstein"),
        top_n=5,
    )
    st.dataframe(b40_df, use_container_width=True)

KULTUR_CO2_FAKTOREN_T_HA = {
    "Nasswiese": 24.0,
    "Tierhaltung": 22.0,
    "Seggen": 25.0,
    "Torfmoos": 28.0,
    "Paludi-PV": 26.0,
    "Schilf": 27.0,
    "Rohrglanzgras": 24.5,
    "Schwarzerle": 26.5,
    "Rohrkolben": 27.5,
}
def berechne_kultur_co2_und_vermeidungskosten(
    kultur_name,
    flaechen_groesse,
    moor_typ,
    vorher_nutzung,
    kosten_bauer_a,
    kosten_volk_a,
):
    fallback_moor = {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}
    basis_roh = KULTUR_CO2_FAKTOREN_T_HA.get(kultur_name, fallback_moor)

    if isinstance(basis_roh, dict):
        basis_co2 = float(basis_roh.get(moor_typ, fallback_moor.get(moor_typ, 24.0)))
    else:
        basis_co2 = float(basis_roh)

    vorher_mult = 1.15 if vorher_nutzung == "Ackerland" else 1.0
    co2_gesamt_t = max(0.0, float(flaechen_groesse) * basis_co2 * float(vorher_mult))
    vk_bauer_t = (float(kosten_bauer_a) / co2_gesamt_t) if co2_gesamt_t > 0 else 0.0
    vk_volk_t = (float(kosten_volk_a) / co2_gesamt_t) if co2_gesamt_t > 0 else 0.0

    return {
        "co2_t_a": round(co2_gesamt_t, 2),
        "vermeidung_bauer_eur_t": round(vk_bauer_t, 2),
        "vermeidung_volk_eur_t": round(vk_volk_t, 2),}
    with st.expander("🌍 CO₂-Minderung & Vermeidungskosten pro Kultur (Detail-Matrix)", expanded=False):
        b42_flaeche = float(st.session_state.get("moor_flaeche_val", 10.0))
        b42_ertrag = float(st.session_state.get("moor_ertrag_val", 800.0))
        b42_kauf = float(st.session_state.get("moor_kaufkosten_val", 0.0))
        b42_land = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
        b42_mtyp = st.session_state.get("moor_typ_val", "Hochmoor")
        b42_vor = st.session_state.get("moor_vorher_val", "Grünland")
        b42_df_basis = erstelle_gesamtexport_df(b42_flaeche, b42_ertrag, b42_kauf, b42_land).copy()
        b42_zeilen = []
    for _, r42 in b42_df_basis.iterrows():
        k_raw = str(r42["Kultur"]).split(" ")[0].replace("Paludi-PV", "Paludi-PV")
        if str(r42["Bereich"]) == "Paludi-PV":
            k_key = "Paludi-PV"
        elif k_raw in KULTUR_CO2_FAKTOREN_T_HA:
            k_key = k_raw
        else:
            k_key = "Nasswiese"
        kb_val = float(r42["Kosten_Bauer_EUR_a"])
        kv_val = kb_val + b42_flaeche * 850.0
        c_info = berechne_kultur_co2_und_vermeidungskosten(k_key, b42_flaeche, b42_mtyp, b42_vor, kb_val, kv_val)
        b42_zeilen.append({
            "Bereich": r42["Bereich"],
            "Kultur": r42["Kultur"],
            "Option": r42["Option"],
            "CO2_t_a": c_info["co2_t_a"],
            "Kosten_Bauer_EUR_a": kb_val,
            "Kosten_Volk_EUR_a": round(kv_val, 2),
            "Netto_EUR_a": float(r42["Netto_EUR_a"]),
            "EUR_pro_t_CO2_Bauer": c_info["vermeidung_bauer_eur_t"],
            "EUR_pro_t_CO2_Volk": c_info["vermeidung_volk_eur_t"],
        })
    b42_out_df = pd.DataFrame(b42_zeilen)
    st.dataframe(b42_out_df, use_container_width=True)
    st.download_button(
        label="⬇️ CO₂- & Vermeidungskosten-Matrix als CSV laden",
        data=b42_out_df.to_csv(index=False).encode("utf-8"),
        file_name="co2_vermeidungskosten_matrix.csv",
        mime="text/csv",
        key="b42_co2_csv_download",
    )


def berechne_sensitivitaet_co2_preis(beccs_biomasse_t, beccs_abscheide_grad_pct, beccs_kosten_firma_a, preise_liste=(50.0, 80.0, 120.0, 160.0, 200.0)):
    co2_t = float(beccs_biomasse_t) * 1.2 * (float(beccs_abscheide_grad_pct) / 100.0)
    ergebnisse = []
    for p in preise_liste:
        erloes = co2_t * float(p)
        netto = erloes - float(beccs_kosten_firma_a)
        ergebnisse.append({
            "CO2_Preis_EUR_t": float(p),
            "CO2_abgeschieden_t_a": round(co2_t, 2),
            "BECCS_Erloes_EUR_a": round(erloes, 2),
            "BECCS_Kosten_Firma_EUR_a": round(float(beccs_kosten_firma_a), 2),
            "BECCS_Netto_EUR_a": round(netto, 2),
        })
    return pd.DataFrame(ergebnisse)


with st.expander("💶 BECCS-Sensitivität nach CO₂-Zertifikatspreis (50 – 200 €/t)", expanded=False):
    b44_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b44_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b44_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b44_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b44_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b44_grad = float(st.session_state.get("beccs_grad", 90))
    b44_co2 = b44_menge * 1.2 * (b44_grad / 100.0)
    b44_k_firma = ((b44_tech_f + b44_herk_f + b44_bio_f) * b44_co2 + b44_bau * 15.0) if b44_co2 > 0 else 0.0
    b44_df = berechne_sensitivitaet_co2_preis(b44_menge, b44_grad, b44_k_firma)
    st.dataframe(b44_df, use_container_width=True)
    fig44 = go.Figure()
    fig44.add_trace(go.Bar(x=b44_df["CO2_Preis_EUR_t"].astype(str) + " €/t", y=b44_df["BECCS_Netto_EUR_a"], name="BECCS Netto-Ertrag (€/a)"))
    fig44.update_layout(title="BECCS Netto-Ertrag bei verschiedenen CO₂-Preisen", xaxis_title="CO₂-Zertifikatspreis", yaxis_title="Netto-Ertrag (€/Jahr)", template="plotly_white")
    st.plotly_chart(fig44, use_container_width=True)


def erstelle_kriterien_bewertung_df(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland, gewichtung_netto=0.5, gewichtung_co2=0.3, gewichtung_skalierbarkeit=0.2):
    df_c = erstelle_gesamtexport_df(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland).copy()
    if df_c.empty:
        return df_c
    max_netto = max(abs(df_c["Netto_EUR_a"].max()), abs(df_c["Netto_EUR_a"].min()), 1.0)
    skal_map = {"Paludi-PV": 0.85, "Nasswiese": 0.90, "Seggen": 0.80, "Torfmoos": 0.65, "Schilf": 0.78, "Rohrglanzgras": 0.82, "Schwarzerle": 0.75, "Rohrkolben": 0.72, "BECCS": 0.70}
    co2_map = {"Torfmoos": 0.95, "Schilf": 0.90, "Rohrkolben": 0.92, "Seggen": 0.85, "Paludi-PV": 0.88, "Schwarzerle": 0.86, "Rohrglanzgras": 0.82, "Nasswiese": 0.80, "BECCS": 0.90}
    norm_sum = max(float(gewichtung_netto) + float(gewichtung_co2) + float(gewichtung_skalierbarkeit), 0.001)
    w_n = float(gewichtung_netto) / norm_sum
    w_c = float(gewichtung_co2) / norm_sum
    w_s = float(gewichtung_skalierbarkeit) / norm_sum
    scores = []
    for _, row in df_c.iterrows():
        ber = str(row["Bereich"])
        kul_first = str(row["Kultur"]).split(" ")[0]
        key_lookup = ber if ber in ["Paludi-PV", "BECCS"] else kul_first
        s_netto = max(0.0, min(1.0, (float(row["Netto_EUR_a"]) / max_netto + 1.0) / 2.0))
        s_co2 = co2_map.get(key_lookup, 0.80)
        s_skal = skal_map.get(key_lookup, 0.75)
        total_score = round((w_n * s_netto + w_c * s_co2 + w_s * s_skal) * 100.0, 2)
        scores.append(total_score)
    df_c["Score_0_bis_100"] = scores
    return df_c.sort_values(by="Score_0_bis_100", ascending=False).reset_index(drop=True)


with st.expander("🎯 Gewichtete Multikriterien-Bewertung (Netto, CO₂ & Skalierbarkeit)", expanded=False):
    c46_1, c46_2, c46_3 = st.columns(3)
    w46_netto = c46_1.slider("Gewicht Netto-Ertrag", min_value=0.0, max_value=1.0, value=0.5, step=0.05, key="b46_w_netto")
    w46_co2 = c46_2.slider("Gewicht Klimawirkung / CO₂", min_value=0.0, max_value=1.0, value=0.3, step=0.05, key="b46_w_co2")
    w46_skal = c46_3.slider("Gewicht Skalierbarkeit", min_value=0.0, max_value=1.0, value=0.2, step=0.05, key="b46_w_skal")
    b46_df = erstelle_kriterien_bewertung_df(
        float(st.session_state.get("moor_flaeche_val", 10.0)),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
        st.session_state.get("moor_bundesland_val", "Schleswig-Holstein"),
        w46_netto,
        w46_co2,
        w46_skal,
    )
    st.dataframe(b46_df, use_container_width=True)


def erstelle_top_kriterien_vergleich(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland, gewichtung_netto=0.5, gewichtung_co2=0.3, gewichtung_skalierbarkeit=0.2, top_n=10):
    df_full = erstelle_kriterien_bewertung_df(
        flaechen_groesse=flaechen_groesse,
        bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
        kaufkosten_gesamt=kaufkosten_gesamt,
        bundesland=bundesland,
        gewichtung_netto=gewichtung_netto,
        gewichtung_co2=gewichtung_co2,
        gewichtung_skalierbarkeit=gewichtung_skalierbarkeit,
    )
    if df_full.empty:
        return df_full
    return df_full.head(int(top_n)).reset_index(drop=True)


def berechne_foerder_und_zertifikate_szenario(co2_minderung_t_a, flaechen_groesse, zertifikats_preis_eur_t=120.0, foerder_satz_eur_ha_a=500.0):
    co2_erloes_a = max(0.0, float(co2_minderung_t_a)) * float(zertifikats_preis_eur_t)
    foerder_erloes_a = max(0.0, float(flaechen_groesse)) * float(foerder_satz_eur_ha_a)
    gesamt_zusatz_erloes_a = co2_erloes_a + foerder_erloes_a
    return {
        "co2_erloes_eur_a": round(co2_erloes_a, 2),
        "foerder_erloes_eur_a": round(foerder_erloes_a, 2),
        "gesamt_zusatz_erloes_eur_a": round(gesamt_zusatz_erloes_a, 2),
    }


with st.expander("🏆 Top-10 Multikriterien-Ranking & Förder-/CO₂-Zertifikats-Simulation", expanded=False):
    b48_flaeche = float(st.session_state.get("moor_flaeche_val", 10.0))
    b48_ertrag = float(st.session_state.get("moor_ertrag_val", 800.0))
    b48_kauf = float(st.session_state.get("moor_kaufkosten_val", 0.0))
    b48_land = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    b48_mtyp = st.session_state.get("moor_typ_val", "Hochmoor")
    b48_vor = st.session_state.get("moor_vorher_val", "Grünland")
    b48_wn = float(st.session_state.get("b46_w_netto", 0.5))
    b48_wc = float(st.session_state.get("b46_w_co2", 0.3))
    b48_ws = float(st.session_state.get("b46_w_skal", 0.2))
    b48_df_top = erstelle_top_kriterien_vergleich(b48_flaeche, b48_ertrag, b48_kauf, b48_land, b48_wn, b48_wc, b48_ws, top_n=10)
    st.dataframe(b48_df_top, use_container_width=True)
    st.download_button(
        label="⬇️ Top-10 Multikriterien-Ranking als CSV laden",
        data=b48_df_top.to_csv(index=False).encode("utf-8"),
        file_name="top10_multikriterien_ranking.csv",
        mime="text/csv",
        key="b48_top10_csv_download",
    )
    st.markdown("---")
    c48_a, c48_b = st.columns(2)
    b48_z_preis = c48_a.number_input("Angenommener CO₂-Zertifikatspreis (€/t CO₂):", min_value=0.0, value=float(st.session_state.get("beccs_preis", 120.0)), step=10.0, key="b48_z_preis")
    b48_foerder = c48_b.number_input("Flächenförderung / Moorprämie (€/ha/a):", min_value=0.0, value=500.0, step=50.0, key="b48_foerder")
    b48_co2_t = b48_flaeche * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(b48_mtyp, 24.0) * (1.15 if b48_vor == "Ackerland" else 1.0)
    b48_sim = berechne_foerder_und_zertifikate_szenario(b48_co2_t, b48_flaeche, b48_z_preis, b48_foerder)
    m48_1, m48_2, m48_3 = st.columns(3)
    m48_1.metric("CO₂-Zertifikats-Erlös / Jahr", f"{b48_sim['co2_erloes_eur_a']:,.2f} €")
    m48_2.metric("Flächenförderung / Jahr", f"{b48_sim['foerder_erloes_eur_a']:,.2f} €")
    m48_3.metric("Zusätzliche Erlöse gesamt / Jahr", f"{b48_sim['gesamt_zusatz_erloes_eur_a']:,.2f} €")


def erstelle_bericht_text(flaechen_groesse, bundesland, moor_typ, vorher_nutzung, bewirtschaftung, verwertung, folge, kb_a, kv_a, netto_a, co2_t_a):
    kt_bauer = (float(kb_a) / float(co2_t_a)) if float(co2_t_a) > 0 else 0.0
    kt_volk = (float(kv_a) / float(co2_t_a)) if float(co2_t_a) > 0 else 0.0
    zeilen = [
        "AUSWERTUNGSBERICHT – MOOR-WIEDERVERNÄSSUNG & PALUDIKULTUR",
        f"Bundesland: {bundesland} | Fläche: {float(flaechen_groesse):.2f} ha | Moortyp: {moor_typ} | Vornutzung: {vorher_nutzung}",
        f"Bewirtschaftung: {bewirtschaftung or '-'} | Verwertung: {verwertung or '-'} | Nutzungspfad: {folge or '-'}",
        f"CO2-Minderung / Jahr: {float(co2_t_a):,.2f} t CO2/a",
        f"Kosten Bauer / Jahr: {float(kb_a):,.2f} EUR/a ({kt_bauer:,.2f} EUR/t CO2)",
        f"Kosten Volkswirtschaft / Jahr: {float(kv_a):,.2f} EUR/a ({kt_volk:,.2f} EUR/t CO2)",
        f"Netto-Ertrag / Jahr: {float(netto_a):,.2f} EUR/a",
    ]
    return "\n".join(zeilen)


with st.expander("📄 Kompakten Textbericht erzeugen & herunterladen", expanded=False):
    b50_flaeche = float(st.session_state.get("moor_flaeche_val", 10.0))
    b50_land = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    b50_mtyp = st.session_state.get("moor_typ_val", "Hochmoor")
    b50_vor = st.session_state.get("moor_vorher_val", "Grünland")
    b50_bew = st.session_state.get("moor_bewirtschaftung_val", "Nasswiese")
    b50_verw = st.session_state.get("moor_verwertung_val")
    b50_fol = st.session_state.get("moor_folge_val")
    b50_co2 = b50_flaeche * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(b50_mtyp, 24.0) * (1.15 if b50_vor == "Ackerland" else 1.0)
    if st.session_state.get("b29_netto_active") is not None:
        b50_kb = float(st.session_state.get("b29_kb_active", 0.0))
        b50_kv = float(st.session_state.get("b29_kv_active", 0.0))
        b50_netto = float(st.session_state.get("b29_netto_active", 0.0))
    else:
        b50_d = berechne_nasswiese_biomasse_kosten_und_erloes(b50_flaeche, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b50_kb = b50_flaeche * b50_d["kosten_bauer_ha"]
        b50_kv = b50_flaeche * b50_d["kosten_volk_ha"]
        b50_netto = b50_d["netto_gesamt"]
    b50_bericht = erstelle_bericht_text(b50_flaeche, b50_land, b50_mtyp, b50_vor, b50_bew, b50_verw, b50_fol, b50_kb, b50_kv, b50_netto, b50_co2)
    st.code(b50_bericht, language="text")
    st.download_button(
        label="⬇️ Bericht als TXT-Datei herunterladen",
        data=b50_bericht.encode("utf-8"),
        file_name="moor_auswertungsbericht.txt",
        mime="text/plain",
        key="b50_txt_download",
    )


def berechne_szenario_matrix_flaeche_foerderung(basis_flaeche, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland, flaechen_faktoren=(0.5, 1.0, 2.0), foerder_saetze=(0.0, 500.0, 1000.0)):
    df_ref = erstelle_top_optionen_ranking(basis_flaeche, bisherige_ertraege_pro_ha, kaufkosten_gesamt, bundesland, top_n=1)
    basis_netto_ha = (float(df_ref["Netto_EUR_a"].iloc[0]) / float(basis_flaeche)) if (not df_ref.empty and float(basis_flaeche) > 0) else 0.0
    top_label = f"{df_ref['Kultur'].iloc[0]} – {df_ref['Option'].iloc[0]}" if not df_ref.empty else "Standard"
    zeilen = []
    for f_mult in flaechen_faktoren:
        h_szen = round(float(basis_flaeche) * float(f_mult), 2)
        for f_satz in foerder_saetze:
            netto_ohne_foerd = basis_netto_ha * h_szen
            foerd_summe = float(f_satz) * h_szen
            netto_mit_foerd = netto_ohne_foerd + foerd_summe
            zeilen.append({
                "Referenz_Option": top_label,
                "Flaeche_ha": h_szen,
                "Foerderung_EUR_ha_a": float(f_satz),
                "Netto_ohne_Foerderung_EUR_a": round(netto_ohne_foerd, 2),
                "Foerderung_EUR_a": round(foerd_summe, 2),
                "Netto_gesamt_EUR_a": round(netto_mit_foerd, 2),
            })
    return pd.DataFrame(zeilen)


with st.expander("🧪 Szenario-Matrix: Flächenskalierung & Förderhöhen", expanded=False):
    b52_flaeche = float(st.session_state.get("moor_flaeche_val", 10.0))
    b52_ertrag = float(st.session_state.get("moor_ertrag_val", 800.0))
    b52_kauf = float(st.session_state.get("moor_kaufkosten_val", 0.0))
    b52_land = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    b52_df = berechne_szenario_matrix_flaeche_foerderung(b52_flaeche, b52_ertrag, b52_kauf, b52_land)
    st.dataframe(b52_df, use_container_width=True)
    st.download_button(
        label="⬇️ Szenario-Matrix als CSV herunterladen",
        data=b52_df.to_csv(index=False).encode("utf-8"),
        file_name="szenario_matrix_flaeche_foerderung.csv",
        mime="text/csv",
        key="b52_szenario_csv_download",
    )


def berechne_beccs_sensitivitaet_biomasse_und_grad(biomasse_basis_t, grad_basis_pct, kosten_faktor_gesamt_eur_t, flaechen_kosten_a, co2_preis_eur_t, mengen_faktoren=(0.75, 1.0, 1.25), grade_liste=(80.0, 90.0, 95.0)):
    zeilen = []
    for m_f in mengen_faktoren:
        m_t = round(float(biomasse_basis_t) * float(m_f), 2)
        for g_pct in grade_liste:
            co2_t = m_t * 1.2 * (float(g_pct) / 100.0)
            k_firma = ((float(kosten_faktor_gesamt_eur_t) * co2_t) + float(flaechen_kosten_a)) if co2_t > 0 else 0.0
            erloes = co2_t * float(co2_preis_eur_t)
            netto = erloes - k_firma
            k_pro_t = (k_firma / co2_t) if co2_t > 0 else 0.0
            zeilen.append({
                "Biomasse_t_a": m_t,
                "Abscheidegrad_pct": float(g_pct),
                "CO2_abgeschieden_t_a": round(co2_t, 2),
                "Kosten_Firma_EUR_a": round(k_firma, 2),
                "Kosten_pro_t_CO2": round(k_pro_t, 2),
                "Netto_EUR_a": round(netto, 2),
            })
    return pd.DataFrame(zeilen)


with st.expander("⚙️ BECCS-Matrix: Biomassemenge & Abscheidegrad", expanded=False):
    b54_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b54_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b54_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b54_kf_ges = b54_tech_f + b54_herk_f + b54_bio_f
    b54_fl_kost = float(st.session_state.get("beccs_flaeche", 2500.0)) * 15.0
    b54_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b54_grad = float(st.session_state.get("beccs_grad", 90))
    b54_preis = float(st.session_state.get("beccs_preis", 120.0))
    b54_df = berechne_beccs_sensitivitaet_biomasse_und_grad(b54_menge, b54_grad, b54_kf_ges, b54_fl_kost, b54_preis)
    st.dataframe(b54_df, use_container_width=True)
    st.download_button(
        label="⬇️ BECCS-Sensitivitätsmatrix als CSV laden",
        data=b54_df.to_csv(index=False).encode("utf-8"),
        file_name="beccs_sensitivitaet_biomasse_grad.csv",
        mime="text/csv",
        key="b54_beccs_csv_download",
    )


def erstelle_klima_bilanz_uebersicht(flaechen_groesse, moor_typ, vorher_nutzung, beccs_biomasse_t, beccs_abscheide_grad_pct):
    moor_co2 = float(flaechen_groesse) * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(moor_typ, 24.0) * (1.15 if vorher_nutzung == "Ackerland" else 1.0)
    beccs_co2 = float(beccs_biomasse_t) * 1.2 * (float(beccs_abscheide_grad_pct) / 100.0)
    gesamt_co2 = moor_co2 + beccs_co2
    return pd.DataFrame([
        {"Pfad": "Moor-Wiedervernässung / Paludikultur", "CO2_Minderung_bzw_Abscheidung_t_a": round(moor_co2, 2), "Anteil_pct": round((moor_co2 / gesamt_co2 * 100.0) if gesamt_co2 > 0 else 0.0, 1)},
        {"Pfad": "BECCS-Anlage", "CO2_Minderung_bzw_Abscheidung_t_a": round(beccs_co2, 2), "Anteil_pct": round((beccs_co2 / gesamt_co2 * 100.0) if gesamt_co2 > 0 else 0.0, 1)},
        {"Pfad": "Summe kombiniert", "CO2_Minderung_bzw_Abscheidung_t_a": round(gesamt_co2, 2), "Anteil_pct": 100.0 if gesamt_co2 > 0 else 0.0},
    ])


with st.expander("🌐 Kombinierte CO₂-Bilanz: Moor & BECCS im Überblick", expanded=False):
    b56_df = erstelle_klima_bilanz_uebersicht(
        float(st.session_state.get("moor_flaeche_val", 10.0)),
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("beccs_biomasse", 5000.0)),
        float(st.session_state.get("beccs_grad", 90)),
    )
    st.dataframe(b56_df, use_container_width=True)
    fig56 = go.Figure()
    b56_einzel = b56_df[b56_df["Pfad"] != "Summe kombiniert"]
    fig56.add_trace(go.Bar(x=b56_einzel["Pfad"], y=b56_einzel["CO2_Minderung_bzw_Abscheidung_t_a"], name="CO₂ (t/Jahr)"))
    fig56.update_layout(title="Jährliche CO₂-Wirkung nach Pfad (t/Jahr)", xaxis_title="Pfad", yaxis_title="Tonnen CO₂ / Jahr", template="plotly_white")
    st.plotly_chart(fig56, use_container_width=True)


def pruefe_modell_parameter(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, beccs_biomasse_t, beccs_abscheide_grad_pct, co2_preis_eur_t):
    hinweise = []
    if float(flaechen_groesse) < 5.0:
        hinweise.append("Kleine Teilfläche (< 5 ha): Bei einigen Transport- und Logistikpfaden fallen höhere Kleinflächen- bzw. Kleinstmengensätze an.")
    if float(flaechen_groesse) > 100.0:
        hinweise.append("Große Projektfläche (> 100 ha): Regionale Verfügbarkeit von Biomasse, Lagerflächen und Abnehmern prüfen.")
    if float(kaufkosten_gesamt) > 0.0 and float(bisherige_ertraege_pro_ha) == 0.0:
        hinweise.append("Flächenkauf aktiv, aber bisherige Erträge mit 0 €/ha/a angesetzt: Opportunitätserlöse ggf. separat abgleichen.")
    if float(beccs_abscheide_grad_pct) < 75.0:
        hinweise.append("Niedriger Abscheidegrad (< 75 %): Spezifische Abscheidekosten pro Tonne CO₂ steigen tendenziell an.")
    if float(co2_preis_eur_t) <= 0.0:
        hinweise.append("CO₂-Zertifikatspreis bei 0 €/t: BECCS erzielt im aktuellen Ansatz keine CO₂-Zertifikatserlöse.")
    if not hinweise:
        hinweise.append("Alle Kernparameter liegen im plausiblen Standardbereich.")
    return hinweise


with st.expander("🩺 Plausibilitäts- & Parameter-Check", expanded=False):
    b58_meldungen = pruefe_modell_parameter(
        float(st.session_state.get("moor_flaeche_val", 10.0)),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
        float(st.session_state.get("beccs_biomasse", 5000.0)),
        float(st.session_state.get("beccs_grad", 90)),
        float(st.session_state.get("beccs_preis", 120.0)),
    )
    for m58 in b58_meldungen:
        st.info(m58)


def berechne_kosten_aufgliederung_ha(kosten_bauer_a, kosten_volk_a, flaechen_groesse):
    fl = max(float(flaechen_groesse), 0.1)
    kb_ha = float(kosten_bauer_a) / fl
    kv_ha = float(kosten_volk_a) / fl
    diff_ha = kv_ha - kb_ha
    return pd.DataFrame([
        {"Position": "Kosten Bauer / ha / a", "EUR_pro_ha_a": round(kb_ha, 2), "EUR_gesamt_a": round(float(kosten_bauer_a), 2)},
        {"Position": "Volkswirtschaftliche Differenz / ha / a", "EUR_pro_ha_a": round(diff_ha, 2), "EUR_gesamt_a": round(diff_ha * fl, 2)},
        {"Position": "Kosten Volkswirtschaft / ha / a", "EUR_pro_ha_a": round(kv_ha, 2), "EUR_gesamt_a": round(float(kosten_volk_a), 2)},
    ])


with st.expander("🧾 Hektar- & Gesamtkostenstruktur (Bauer vs. Volkswirtschaft)", expanded=False):
    b60_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    if st.session_state.get("b29_netto_active") is not None:
        b60_kb = float(st.session_state.get("b29_kb_active", 0.0))
        b60_kv = float(st.session_state.get("b29_kv_active", 0.0))
    else:
        b60_d = berechne_nasswiese_biomasse_kosten_und_erloes(b60_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b60_kb = b60_fl * b60_d["kosten_bauer_ha"]
        b60_kv = b60_fl * b60_d["kosten_volk_ha"]
    b60_df = berechne_kosten_aufgliederung_ha(b60_kb, b60_kv, b60_fl)
    st.dataframe(b60_df, use_container_width=True)
    fig60 = go.Figure()
    fig60.add_trace(go.Bar(x=b60_df["Position"], y=b60_df["EUR_pro_ha_a"], name="€/ha/a"))
    fig60.update_layout(title="Kostenstruktur je Hektar und Jahr (€/ha/a)", xaxis_title="Kostenposition", yaxis_title="Euro / ha / Jahr", template="plotly_white")
    st.plotly_chart(fig60, use_container_width=True)


def setze_gesicherte_werte_zurueck():
    for k in ["b29_kb_active", "b29_kv_active", "b29_netto_active", "b29_quelle"]:
        if k in st.session_state:
            st.session_state[k] = None


with st.expander("🧹 Session-State & Gesicherte Werte verwalten", expanded=False):
    st.caption("Setzt nur die über Block 29 gesicherten Detailwerte zurück; reguläre Eingaben in Schritt 1–3 bleiben erhalten.")
    if st.button("Gesicherte Detailwerte zurücksetzen", key="b62_btn_reset"):
        setze_gesicherte_werte_zurueck()
        st.rerun()


def berechne_foerder_sensitivitaet_uebersicht(flaechen_groesse, basis_netto_a, foerder_liste=(0.0, 250.0, 500.0, 750.0, 1000.0, 1500.0)):
    fl = float(flaechen_groesse)
    bn = float(basis_netto_a)
    zeilen = []
    for f_satz in foerder_liste:
        zusatz = fl * float(f_satz)
        gesamt_netto = bn + zusatz
        zeilen.append({
            "Foerderung_EUR_ha_a": float(f_satz),
            "Zusatz_EUR_a": round(zusatz, 2),
            "Netto_mit_Foerderung_EUR_a": round(gesamt_netto, 2),
            "Netto_10_Jahre_EUR": round(gesamt_netto * 10.0, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("💶 Förder-Sensitivität (0 – 1.500 €/ha/a auf Basis-Nettoertrag)", expanded=False):
    b64_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    if st.session_state.get("b29_netto_active") is not None:
        b64_netto = float(st.session_state.get("b29_netto_active", 0.0))
    else:
        b64_d = berechne_nasswiese_biomasse_kosten_und_erloes(b64_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b64_netto = float(b64_d["netto_gesamt"])
    b64_df = berechne_foerder_sensitivitaet_uebersicht(b64_fl, b64_netto)
    st.dataframe(b64_df, use_container_width=True)
    fig64 = go.Figure()
    fig64.add_trace(go.Bar(x=b64_df["Foerderung_EUR_ha_a"].astype(str) + " €/ha/a", y=b64_df["Netto_mit_Foerderung_EUR_a"], name="Netto mit Förderung (€/a)"))
    fig64.update_layout(title="Netto-Ertrag nach Förderhöhe (€/Jahr)", xaxis_title="Flächenförderung", yaxis_title="Netto-Ertrag (€/Jahr)", template="plotly_white")
    st.plotly_chart(fig64, use_container_width=True)


def erstelle_10_jahres_export_df(netto_moor_a, kosten_volk_moor_a, kosten_firma_beccs_a, kosten_volk_beccs_a, jahre_anzahl=10):
    reihen = berechne_10_jahres_reihen(
        netto_moor_a=netto_moor_a,
        kosten_volk_moor_a=kosten_volk_moor_a,
        kosten_firma_beccs_a=kosten_firma_beccs_a,
        kosten_volk_beccs_a=kosten_volk_beccs_a,
        jahre_anzahl=jahre_anzahl,
    )
    return pd.DataFrame({
        "Jahr": reihen["jahre"],
        "Moor_Netto_kum_EUR": reihen["moor_netto_kum"],
        "Moor_Kosten_Volk_kum_EUR": reihen["moor_volk_kum"],
        "BECCS_Kosten_Firma_kum_EUR": reihen["beccs_firma_kum"],
        "BECCS_Kosten_Volk_kum_EUR": reihen["beccs_volk_kum"],
    })


with st.expander("📤 10-Jahres-Zeitreihe als CSV exportieren", expanded=False):
    b66_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    if st.session_state.get("b29_netto_active") is not None:
        b66_moor_netto = float(st.session_state.get("b29_netto_active", 0.0))
        b66_moor_volk = float(st.session_state.get("b29_kv_active", 0.0))
    else:
        b66_nw = berechne_nasswiese_biomasse_kosten_und_erloes(b66_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b66_moor_netto = float(b66_nw["netto_gesamt"])
        b66_moor_volk = float(b66_fl * b66_nw["kosten_volk_ha"])
    b66_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b66_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b66_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b66_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b66_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b66_grad = float(st.session_state.get("beccs_grad", 90))
    b66_co2 = b66_menge * 1.2 * (b66_grad / 100.0)
    b66_beccs_firma = ((b66_tech_f + b66_herk_f + b66_bio_f) * b66_co2 + b66_bau * 15.0) if b66_co2 > 0 else 0.0
    b66_beccs_volk = b66_beccs_firma * 0.4
    b66_df = erstelle_10_jahres_export_df(b66_moor_netto, b66_moor_volk, b66_beccs_firma, b66_beccs_volk)
    st.dataframe(b66_df, use_container_width=True)
    st.download_button(
        label="⬇️ 10-Jahres-Zeitreihe als CSV herunterladen",
        data=b66_df.to_csv(index=False).encode("utf-8"),
        file_name="vergleich_10_jahre_moor_beccs.csv",
        mime="text/csv",
        key="b66_10j_csv_download",
    )


def berechne_spezifische_kennwerte_pro_ha(flaechen_groesse, kosten_bauer_a, kosten_volk_a, erloes_a, netto_a):
    fl = max(float(flaechen_groesse), 0.1)
    return {
        "kosten_bauer_ha": round(float(kosten_bauer_a) / fl, 2),
        "kosten_volk_ha": round(float(kosten_volk_a) / fl, 2),
        "erloes_ha": round(float(erloes_a) / fl, 2),
        "netto_ha": round(float(netto_a) / fl, 2),
    }


with st.expander("📐 Spezifische Kennwerte je Hektar (€/ha/a)", expanded=False):
    b68_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    b68_ertrag = float(st.session_state.get("moor_ertrag_val", 800.0))
    if st.session_state.get("b29_netto_active") is not None:
        b68_kb = float(st.session_state.get("b29_kb_active", 0.0))
        b68_kv = float(st.session_state.get("b29_kv_active", 0.0))
        b68_netto = float(st.session_state.get("b29_netto_active", 0.0))
        b68_erl = b68_netto + b68_kb
    else:
        b68_d = berechne_nasswiese_biomasse_kosten_und_erloes(b68_fl, b68_ertrag, "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b68_kb = b68_fl * b68_d["kosten_bauer_ha"]
        b68_kv = b68_fl * b68_d["kosten_volk_ha"]
        b68_erl = b68_fl * (b68_ertrag + b68_d["erloes_ha"])
        b68_netto = b68_d["netto_gesamt"]
    b68_kw = berechne_spezifische_kennwerte_pro_ha(b68_fl, b68_kb, b68_kv, b68_erl, b68_netto)
    c68_1, c68_2, c68_3, c68_4 = st.columns(4)
    c68_1.metric("Kosten Bauer / ha", f"{b68_kw['kosten_bauer_ha']:,.2f} €")
    c68_2.metric("Kosten Volk / ha", f"{b68_kw['kosten_volk_ha']:,.2f} €")
    c68_3.metric("Erlös / ha", f"{b68_kw['erloes_ha']:,.2f} €")
    c68_4.metric("Netto / ha", f"{b68_kw['netto_ha']:,.2f} €")


def berechne_beccs_kennzahlen_je_tonne(biomasse_t_a, abscheide_grad_pct, kosten_firma_a, kosten_volk_a, co2_preis_eur_t):
    co2_t = float(biomasse_t_a) * 1.2 * (float(abscheide_grad_pct) / 100.0)
    if co2_t <= 0:
        return {"co2_t_a": 0.0, "kosten_firma_t": 0.0, "kosten_volk_t": 0.0, "erloes_t": float(co2_preis_eur_t), "marge_t": 0.0}
    kf_t = float(kosten_firma_a) / co2_t
    kv_t = float(kosten_volk_a) / co2_t
    marge_t = float(co2_preis_eur_t) - kf_t
    return {
        "co2_t_a": round(co2_t, 2),
        "kosten_firma_t": round(kf_t, 2),
        "kosten_volk_t": round(kv_t, 2),
        "erloes_t": round(float(co2_preis_eur_t), 2),
        "marge_t": round(marge_t, 2),
    }


with st.expander("🏭 BECCS-Stückkosten & Deckungsbeitrag pro Tonne CO₂", expanded=False):
    b70_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b70_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b70_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b70_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b70_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b70_grad = float(st.session_state.get("beccs_grad", 90))
    b70_preis = float(st.session_state.get("beccs_preis", 120.0))
    b70_co2 = b70_menge * 1.2 * (b70_grad / 100.0)
    b70_kf = ((b70_tech_f + b70_herk_f + b70_bio_f) * b70_co2 + b70_bau * 15.0) if b70_co2 > 0 else 0.0
    b70_kv = b70_kf * 0.4
    b70_kw = berechne_beccs_kennzahlen_je_tonne(b70_menge, b70_grad, b70_kf, b70_kv, b70_preis)
    c70_1, c70_2, c70_3, c70_4 = st.columns(4)
    c70_1.metric("Kosten Firma / t CO₂", f"{b70_kw['kosten_firma_t']:,.2f} €")
    c70_2.metric("Kosten Volk / t CO₂", f"{b70_kw['kosten_volk_t']:,.2f} €")
    c70_3.metric("Erlös / t CO₂", f"{b70_kw['erloes_t']:,.2f} €")
    c70_4.metric("Marge / t CO₂", f"{b70_kw['marge_t']:,.2f} €")


def erstelle_projekt_steckbrief_df(session_state_obj):
    flaeche = float(session_state_obj.get("moor_flaeche_val", 10.0))
    bundesland = session_state_obj.get("moor_bundesland_val", "Schleswig-Holstein")
    moortyp = session_state_obj.get("moor_typ_val", "Hochmoor")
    vorher = session_state_obj.get("moor_vorher_val", "Grünland")
    bew = session_state_obj.get("moor_bewirtschaftung_val", "Nasswiese")
    verw = session_state_obj.get("moor_verwertung_val") or "-"
    folge = session_state_obj.get("moor_folge_val") or "-"
    co2_t = flaeche * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(moortyp, 24.0) * (1.15 if vorher == "Ackerland" else 1.0)
    if session_state_obj.get("b29_netto_active") is not None:
        kb = float(session_state_obj.get("b29_kb_active", 0.0))
        kv = float(session_state_obj.get("b29_kv_active", 0.0))
        netto = float(session_state_obj.get("b29_netto_active", 0.0))
    else:
        d71 = berechne_nasswiese_biomasse_kosten_und_erloes(flaeche, float(session_state_obj.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(session_state_obj.get("moor_kaufkosten_val", 0.0)))
        kb = flaeche * d71["kosten_bauer_ha"]
        kv = flaeche * d71["kosten_volk_ha"]
        netto = d71["netto_gesamt"]
    return pd.DataFrame([
        {"Kennzahl": "Bundesland", "Wert": bundesland},
        {"Kennzahl": "Fläche (ha)", "Wert": f"{flaeche:,.2f} ha"},
        {"Kennzahl": "Moortyp / Vornutzung", "Wert": f"{moortyp} / {vorher}"},
        {"Kennzahl": "Bewirtschaftung / Pfad", "Wert": f"{bew} – {verw} ({folge})"},
        {"Kennzahl": "CO₂-Minderung / Jahr", "Wert": f"{co2_t:,.2f} t CO₂/a"},
        {"Kennzahl": "Kosten Bauer / Jahr", "Wert": f"{kb:,.2f} €"},
        {"Kennzahl": "Kosten Volkswirtschaft / Jahr", "Wert": f"{kv:,.2f} €"},
        {"Kennzahl": "Netto-Ertrag / Jahr", "Wert": f"{netto:,.2f} €"},
    ])


with st.expander("📌 Projekt-Steckbrief & Aktueller Stand", expanded=False):
    b72_df = erstelle_projekt_steckbrief_df(st.session_state)
    st.dataframe(b72_df, use_container_width=True)
    st.download_button(
        label="⬇️ Projekt-Steckbrief als CSV laden",
        data=b72_df.to_csv(index=False).encode("utf-8"),
        file_name="projekt_steckbrief.csv",
        mime="text/csv",
        key="b72_steckbrief_csv",
    )


def berechne_break_even_co2_preis(kosten_firma_a, co2_abgeschieden_t_a):
    co2_t = float(co2_abgeschieden_t_a)
    if co2_t <= 0:
        return 0.0
    return round(float(kosten_firma_a) / co2_t, 2)


with st.expander("⚖️ Break-even CO₂-Preis für BECCS", expanded=False):
    b74_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b74_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b74_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b74_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b74_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b74_grad = float(st.session_state.get("beccs_grad", 90))
    b74_co2 = b74_menge * 1.2 * (b74_grad / 100.0)
    b74_kf = ((b74_tech_f + b74_herk_f + b74_bio_f) * b74_co2 + b74_bau * 15.0) if b74_co2 > 0 else 0.0
    b74_be_preis = berechne_break_even_co2_preis(b74_kf, b74_co2)
    b74_akt_preis = float(st.session_state.get("beccs_preis", 120.0))
    c74_1, c74_2, c74_3 = st.columns(3)
    c74_1.metric("Break-even CO₂-Preis", f"{b74_be_preis:,.2f} € / t CO₂")
    c74_2.metric("Aktueller CO₂-Preis", f"{b74_akt_preis:,.2f} € / t CO₂")
    c74_3.metric("Abstand zum Break-even", f"{b74_akt_preis - b74_be_preis:+,.2f} € / t CO₂")


def erstelle_annahmen_tabelle_df():
    return pd.DataFrame([
        {"Bereich": "Flächenkauf-Annuität", "Annahme": "Kaufkosten / 10 Jahre pro Jahr", "Quelle / Hinweis": "Modellparameter"},
        {"Bereich": "Unbekannte Transportdistanz", "Annahme": "Mittelwert aus 20 km und 30 km", "Quelle / Hinweis": "Logistik-Regel"},
        {"Bereich": "Seggen Etablierungsfaktoren", "Annahme": "Anpflanzung 1,00 | Saat 0,92 | Sukzession 0,78", "Quelle / Hinweis": "Kultur-Parameter"},
        {"Bereich": "Paludi-PV Basis", "Annahme": "33.000 €/ha/a Kosten | 2,50 €/ha/a Vergütung | Strom nach Bundesland", "Quelle / Hinweis": "PV-Parameter"},
        {"Bereich": "Torfmoos + Sonnentau", "Annahme": "Zusatzkosten Etablierung/Laufend/Ernte-Transport + 15.750 €/ha/a Erlös", "Quelle / Hinweis": "Torfmoos-Parameter"},
        {"Bereich": "BECCS CO₂-Faktor", "Annahme": "Biomasse (t/a) * 1,2 * (Abscheidegrad / 100)", "Quelle / Hinweis": "BECCS-Berechnung"},
    ])


with st.expander("📚 Modellannahmen & Formelübersicht", expanded=False):
    b76_df = erstelle_annahmen_tabelle_df()
    st.dataframe(b76_df, use_container_width=True)
    st.download_button(
        label="⬇️ Modellannahmen als CSV laden",
        data=b76_df.to_csv(index=False).encode("utf-8"),
        file_name="modellannahmen_uebersicht.csv",
        mime="text/csv",
        key="b76_annahmen_csv",
    )


def berechne_jahres_cashflow_tabelle(jaehrlicher_netto_ertrag, jaehrliche_kosten_volk, jahre_anzahl=10):
    zeilen = []
    kum_netto = 0.0
    kum_volk = 0.0
    for j in range(1, int(jahre_anzahl) + 1):
        kum_netto += float(jaehrlicher_netto_ertrag)
        kum_volk += float(jaehrliche_kosten_volk)
        zeilen.append({
            "Jahr": j,
            "Netto_Ertrag_Jahr_EUR": round(float(jaehrlicher_netto_ertrag), 2),
            "Netto_Ertrag_Kum_EUR": round(kum_netto, 2),
            "Kosten_Volk_Jahr_EUR": round(float(jaehrliche_kosten_volk), 2),
            "Kosten_Volk_Kum_EUR": round(kum_volk, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("🗓️ Kumulierte Cashflow- & Kosten-Tabelle (10 Jahre)", expanded=False):
    b78_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    if st.session_state.get("b29_netto_active") is not None:
        b78_netto = float(st.session_state.get("b29_netto_active", 0.0))
        b78_kv = float(st.session_state.get("b29_kv_active", 0.0))
    else:
        b78_d = berechne_nasswiese_biomasse_kosten_und_erloes(b78_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b78_netto = float(b78_d["netto_gesamt"])
        b78_kv = float(b78_fl * b78_d["kosten_volk_ha"])
    b78_df = berechne_jahres_cashflow_tabelle(b78_netto, b78_kv, jahre_anzahl=10)
    st.dataframe(b78_df, use_container_width=True)
    st.download_button(
        label="⬇️ 10-Jahres-Cashflow als CSV laden",
        data=b78_df.to_csv(index=False).encode("utf-8"),
        file_name="cashflow_10_jahre.csv",
        mime="text/csv",
        key="b78_cashflow_csv",
    )


def berechne_10_jahres_hektar_summen(flaechen_groesse, kosten_bauer_a, kosten_volk_a, netto_ertrag_a, jahre_anzahl=10):
    fl = max(float(flaechen_groesse), 0.1)
    j_n = float(jahre_anzahl)
    return {
        "kosten_bauer_10j_ha": round((float(kosten_bauer_a) * j_n) / fl, 2),
        "kosten_volk_10j_ha": round((float(kosten_volk_a) * j_n) / fl, 2),
        "netto_10j_ha": round((float(netto_ertrag_a) * j_n) / fl, 2),
        "kosten_bauer_10j_ges": round(float(kosten_bauer_a) * j_n, 2),
        "kosten_volk_10j_ges": round(float(kosten_volk_a) * j_n, 2),
        "netto_10j_ges": round(float(netto_ertrag_a) * j_n, 2),
    }


with st.expander("📏 10-Jahres-Summen je Hektar & Gesamtprojekt", expanded=False):
    b80_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    if st.session_state.get("b29_netto_active") is not None:
        b80_kb = float(st.session_state.get("b29_kb_active", 0.0))
        b80_kv = float(st.session_state.get("b29_kv_active", 0.0))
        b80_netto = float(st.session_state.get("b29_netto_active", 0.0))
    else:
        b80_d = berechne_nasswiese_biomasse_kosten_und_erloes(b80_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b80_kb = b80_fl * b80_d["kosten_bauer_ha"]
        b80_kv = b80_fl * b80_d["kosten_volk_ha"]
        b80_netto = b80_d["netto_gesamt"]
    b80_sum = berechne_10_jahres_hektar_summen(b80_fl, b80_kb, b80_kv, b80_netto, 10)
    b80_df = pd.DataFrame([
        {"Position": "Kosten Bauer (10 Jahre)", "EUR_pro_ha": b80_sum["kosten_bauer_10j_ha"], "EUR_gesamt": b80_sum["kosten_bauer_10j_ges"]},
        {"Position": "Kosten Volkswirtschaft (10 Jahre)", "EUR_pro_ha": b80_sum["kosten_volk_10j_ha"], "EUR_gesamt": b80_sum["kosten_volk_10j_ges"]},
        {"Position": "Netto-Ertrag (10 Jahre)", "EUR_pro_ha": b80_sum["netto_10j_ha"], "EUR_gesamt": b80_sum["netto_10j_ges"]},
    ])
    st.dataframe(b80_df, use_container_width=True)
    st.download_button(
        label="⬇️ 10-Jahres-Summen als CSV laden",
        data=b80_df.to_csv(index=False).encode("utf-8"),
        file_name="summen_10_jahre_ha_und_gesamt.csv",
        mime="text/csv",
        key="b80_10j_summen_csv",
    )


def berechne_differenz_zur_bisherigen_nutzung(flaechen_groesse, bisherige_ertraege_pro_ha, neuer_netto_ertrag_a):
    bisher_gesamt_a = float(flaechen_groesse) * float(bisherige_ertraege_pro_ha)
    neu_a = float(neuer_netto_ertrag_a)
    diff_a = neu_a - bisher_gesamt_a
    diff_ha_a = (diff_a / float(flaechen_groesse)) if float(flaechen_groesse) > 0 else 0.0
    return {
        "bisher_gesamt_a": round(bisher_gesamt_a, 2),
        "neu_gesamt_a": round(neu_a, 2),
        "differenz_a": round(diff_a, 2),
        "differenz_ha_a": round(diff_ha_a, 2),
    }


with st.expander("🔁 Vergleich gegen bisherige Flächenerträge (Opportunitäts-Check)", expanded=False):
    b82_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    b82_ertrag = float(st.session_state.get("moor_ertrag_val", 800.0))
    if st.session_state.get("b29_netto_active") is not None:
        b82_netto = float(st.session_state.get("b29_netto_active", 0.0))
    else:
        b82_d = berechne_nasswiese_biomasse_kosten_und_erloes(b82_fl, b82_ertrag, "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b82_netto = float(b82_d["netto_gesamt"])
    b82_diff = berechne_differenz_zur_bisherigen_nutzung(b82_fl, b82_ertrag, b82_netto)
    c82_1, c82_2, c82_3 = st.columns(3)
    c82_1.metric("Bisherige Erträge / Jahr", f"{b82_diff['bisher_gesamt_a']:,.2f} €")
    c82_2.metric("Aktueller Netto-Ertrag / Jahr", f"{b82_diff['neu_gesamt_a']:,.2f} €")
    c82_3.metric("Differenz / Jahr", f"{b82_diff['differenz_a']:+,.2f} € ({b82_diff['differenz_ha_a']:+,.2f} €/ha)")


def berechne_zeithorizont_vergleich_df(netto_ertrag_a, kosten_bauer_a, kosten_volk_a, horizonte=(1, 5, 10, 20)):
    zeilen = []
    for h in horizonte:
        j_n = float(h)
        zeilen.append({
            "Horizont_Jahre": int(h),
            "Netto_Ertrag_kum_EUR": round(float(netto_ertrag_a) * j_n, 2),
            "Kosten_Bauer_kum_EUR": round(float(kosten_bauer_a) * j_n, 2),
            "Kosten_Volk_kum_EUR": round(float(kosten_volk_a) * j_n, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("🕰️ Zeithorizonte im Vergleich (1, 5, 10 und 20 Jahre)", expanded=False):
    b84_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    if st.session_state.get("b29_netto_active") is not None:
        b84_kb = float(st.session_state.get("b29_kb_active", 0.0))
        b84_kv = float(st.session_state.get("b29_kv_active", 0.0))
        b84_netto = float(st.session_state.get("b29_netto_active", 0.0))
    else:
        b84_d = berechne_nasswiese_biomasse_kosten_und_erloes(b84_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b84_kb = b84_fl * b84_d["kosten_bauer_ha"]
        b84_kv = b84_fl * b84_d["kosten_volk_ha"]
        b84_netto = b84_d["netto_gesamt"]
    b84_df = berechne_zeithorizont_vergleich_df(b84_netto, b84_kb, b84_kv)
    st.dataframe(b84_df, use_container_width=True)
    st.download_button(
        label="⬇️ Zeithorizont-Tabelle als CSV laden",
        data=b84_df.to_csv(index=False).encode("utf-8"),
        file_name="zeithorizonte_1_5_10_20_jahre.csv",
        mime="text/csv",
        key="b84_horizonte_csv",
    )


def berechne_beccs_zeithorizont_df(kosten_firma_a, kosten_volk_a, erloes_a, horizonte=(1, 5, 10, 20)):
    zeilen = []
    for h in horizonte:
        j_n = float(h)
        netto_a = float(erloes_a) - float(kosten_firma_a)
        zeilen.append({
            "Horizont_Jahre": int(h),
            "BECCS_Kosten_Firma_kum_EUR": round(float(kosten_firma_a) * j_n, 2),
            "BECCS_Kosten_Volk_kum_EUR": round(float(kosten_volk_a) * j_n, 2),
            "BECCS_Erloes_kum_EUR": round(float(erloes_a) * j_n, 2),
            "BECCS_Netto_kum_EUR": round(netto_a * j_n, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("⚡ BECCS-Zeithorizonte (1, 5, 10 und 20 Jahre)", expanded=False):
    b86_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b86_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b86_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b86_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b86_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b86_grad = float(st.session_state.get("beccs_grad", 90))
    b86_preis = float(st.session_state.get("beccs_preis", 120.0))
    b86_co2 = b86_menge * 1.2 * (b86_grad / 100.0)
    b86_kf = ((b86_tech_f + b86_herk_f + b86_bio_f) * b86_co2 + b86_bau * 15.0) if b86_co2 > 0 else 0.0
    b86_kv = b86_kf * 0.4
    b86_erl = b86_co2 * b86_preis
    b86_df = berechne_beccs_zeithorizont_df(b86_kf, b86_kv, b86_erl)
    st.dataframe(b86_df, use_container_width=True)
    st.download_button(
        label="⬇️ BECCS-Zeithorizonte als CSV laden",
        data=b86_df.to_csv(index=False).encode("utf-8"),
        file_name="beccs_zeithorizonte_1_5_10_20_jahre.csv",
        mime="text/csv",
        key="b86_beccs_horizonte_csv",
    )
def erstelle_moor_vs_beccs_netto_matrix(netto_moor_a, netto_beccs_a, horizonte=(1, 5, 10, 20)):
    zeilen = []
    for h in horizonte:
        j_n = float(h)
        m_kum = round(float(netto_moor_a) * j_n, 2)
        b_kum = round(float(netto_beccs_a) * j_n, 2)
        zeilen.append({
            "Horizont_Jahre": int(h),
            "Moor_Netto_kum_EUR": m_kum,
            "BECCS_Netto_kum_EUR": b_kum,
            "Differenz_Moor_minus_BECCS_EUR": round(m_kum - b_kum, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("🆚 Direkter Netto-Vergleich: Moor vs. BECCS über Zeithorizonte", expanded=False):
    b88_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    if st.session_state.get("b29_netto_active") is not None:
        b88_moor_netto = float(st.session_state.get("b29_netto_active", 0.0))
    else:
        b88_d = berechne_nasswiese_biomasse_kosten_und_erloes(b88_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b88_moor_netto = float(b88_d["netto_gesamt"])
    b88_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b88_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b88_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b88_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b88_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b88_grad = float(st.session_state.get("beccs_grad", 90))
    b88_preis = float(st.session_state.get("beccs_preis", 120.0))
    b88_co2 = b88_menge * 1.2 * (b88_grad / 100.0)
    b88_kf = ((b88_tech_f + b88_herk_f + b88_bio_f) * b88_co2 + b88_bau * 15.0) if b88_co2 > 0 else 0.0
    b88_beccs_netto = (b88_co2 * b88_preis) - b88_kf
    b88_df = erstelle_moor_vs_beccs_netto_matrix(b88_moor_netto, b88_beccs_netto)
    st.dataframe(b88_df, use_container_width=True)
    st.download_button(
        label="⬇️ Netto-Vergleich Moor vs. BECCS als CSV laden",
        data=b88_df.to_csv(index=False).encode("utf-8"),
        file_name="netto_vergleich_moor_vs_beccs.csv",
        mime="text/csv",
        key="b88_netto_vs_csv",
    )


def berechne_co2_pro_euro_kosten(co2_t_a, kosten_eur_a):
    k_val = float(kosten_eur_a)
    if k_val <= 0:
        return 0.0
    return round(float(co2_t_a) / k_val, 6)


with st.expander("🌱 CO₂-Leistung je eingesetztem Euro (Effizienz-Check)", expanded=False):
    b90_fl = float(st.session_state.get("moor_flaeche_val", 10.0))
    b90_mtyp = st.session_state.get("moor_typ_val", "Hochmoor")
    b90_vor = st.session_state.get("moor_vorher_val", "Grünland")
    b90_co2_moor = b90_fl * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(b90_mtyp, 24.0) * (1.15 if b90_vor == "Ackerland" else 1.0)
    if st.session_state.get("b29_netto_active") is not None:
        b90_kb = float(st.session_state.get("b29_kb_active", 0.0))
        b90_kv = float(st.session_state.get("b29_kv_active", 0.0))
    else:
        b90_d = berechne_nasswiese_biomasse_kosten_und_erloes(b90_fl, float(st.session_state.get("moor_ertrag_val", 800.0)), "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, float(st.session_state.get("moor_kaufkosten_val", 0.0)))
        b90_kb = b90_fl * b90_d["kosten_bauer_ha"]
        b90_kv = b90_fl * b90_d["kosten_volk_ha"]
    b90_eff_bauer = berechne_co2_pro_euro_kosten(b90_co2_moor, b90_kb)
    b90_eff_volk = berechne_co2_pro_euro_kosten(b90_co2_moor, b90_kv)
    c90_1, c90_2 = st.columns(2)
    c90_1.metric("t CO₂ / € (Kosten Bauer)", f"{b90_eff_bauer:.6f} t/€")
    c90_2.metric("t CO₂ / € (Kosten Volkswirtschaft)", f"{b90_eff_volk:.6f} t/€")


def erstelle_abschluss_uebersicht_df(session_state_obj):
    flaeche = float(session_state_obj.get("moor_flaeche_val", 10.0))
    ertrag = float(session_state_obj.get("moor_ertrag_val", 800.0))
    kauf = float(session_state_obj.get("moor_kaufkosten_val", 0.0))
    bundesland = session_state_obj.get("moor_bundesland_val", "Schleswig-Holstein")
    moortyp = session_state_obj.get("moor_typ_val", "Hochmoor")
    vorher = session_state_obj.get("moor_vorher_val", "Grünland")
    co2_moor = flaeche * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(moortyp, 24.0) * (1.15 if vorher == "Ackerland" else 1.0)
    if session_state_obj.get("b29_netto_active") is not None:
        kb_moor = float(session_state_obj.get("b29_kb_active", 0.0))
        kv_moor = float(session_state_obj.get("b29_kv_active", 0.0))
        netto_moor = float(session_state_obj.get("b29_netto_active", 0.0))
    else:
        d91 = berechne_nasswiese_biomasse_kosten_und_erloes(flaeche, ertrag, "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, kauf)
        kb_moor = flaeche * d91["kosten_bauer_ha"]
        kv_moor = flaeche * d91["kosten_volk_ha"]
        netto_moor = d91["netto_gesamt"]
    tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(session_state_obj.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(session_state_obj.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(session_state_obj.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    bau = float(session_state_obj.get("beccs_flaeche", 2500.0))
    menge = float(session_state_obj.get("beccs_biomasse", 5000.0))
    grad = float(session_state_obj.get("beccs_grad", 90))
    preis = float(session_state_obj.get("beccs_preis", 120.0))
    co2_beccs = menge * 1.2 * (grad / 100.0)
    kb_beccs = ((tech_f + herk_f + bio_f) * co2_beccs + bau * 15.0) if co2_beccs > 0 else 0.0
    kv_beccs = kb_beccs * 0.4
    netto_beccs = (co2_beccs * preis) - kb_beccs
    return pd.DataFrame([
        {"Modul": "Moor / Paludikultur", "Bundesland": bundesland, "CO2_t_a": round(co2_moor, 2), "Kosten_Bauer_EUR_a": round(kb_moor, 2), "Kosten_Volk_EUR_a": round(kv_moor, 2), "Netto_EUR_a": round(netto_moor, 2)},
        {"Modul": "BECCS-Anlage", "Bundesland": "-", "CO2_t_a": round(co2_beccs, 2), "Kosten_Bauer_EUR_a": round(kb_beccs, 2), "Kosten_Volk_EUR_a": round(kv_beccs, 2), "Netto_EUR_a": round(netto_beccs, 2)},
    ])


with st.expander("📋 Gesamtergebnis-Übersicht (Moor vs. BECCS)", expanded=False):
    b92_df = erstelle_abschluss_uebersicht_df(st.session_state)
    st.dataframe(b92_df, use_container_width=True)
    st.download_button(
        label="⬇️ Gesamtergebnis-Übersicht als CSV laden",
        data=b92_df.to_csv(index=False).encode("utf-8"),
        file_name="gesamtergebnis_moor_vs_beccs.csv",
        mime="text/csv",
        key="b92_gesamtergebnis_csv",
    )


def erstelle_json_export_str(session_state_obj):
    import json
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    payload = {
        "projekt": {
            "bundesland": session_state_obj.get("moor_bundesland_val", "Schleswig-Holstein"),
            "flaeche_ha": float(session_state_obj.get("moor_flaeche_val", 10.0)),
            "moortyp": session_state_obj.get("moor_typ_val", "Hochmoor"),
            "vornutzung": session_state_obj.get("moor_vorher_val", "Grünland"),
            "bewirtschaftung": session_state_obj.get("moor_bewirtschaftung_val", "Nasswiese"),
            "verwertung": session_state_obj.get("moor_verwertung_val"),
            "folge": session_state_obj.get("moor_folge_val"),
        },
        "gesicherte_detailwerte": {
            "kosten_bauer_eur_a": session_state_obj.get("b29_kb_active"),
            "kosten_volk_eur_a": session_state_obj.get("b29_kv_active"),
            "netto_ertrag_eur_a": session_state_obj.get("b29_netto_active"),
            "quelle": session_state_obj.get("b29_quelle"),
        },
        "ergebnisse": df_u.to_dict(orient="records"),
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


with st.expander("🗂️ Strukturierter JSON-Export der aktuellen Modellierung", expanded=False):
    b94_json = erstelle_json_export_str(st.session_state)
    st.code(b94_json, language="json")
    st.download_button(
        label="⬇️ Modellierung als JSON-Datei herunterladen",
        data=b94_json.encode("utf-8"),
        file_name="modellierung_moor_beccs.json",
        mime="application/json",
        key="b94_json_download",
    )


if "b95_szenario_a" not in st.session_state:
    st.session_state.b95_szenario_a = None
if "b95_szenario_b" not in st.session_state:
    st.session_state.b95_szenario_b = None


def erfasse_aktuelles_szenario(session_state_obj, label="Szenario"):
    df_akt = erstelle_abschluss_uebersicht_df(session_state_obj)
    moor_row = df_akt[df_akt["Modul"] == "Moor / Paludikultur"].iloc[0] if not df_akt.empty else None
    beccs_row = df_akt[df_akt["Modul"] == "BECCS-Anlage"].iloc[0] if len(df_akt) > 1 else None
    return {
        "Label": label,
        "Bundesland": session_state_obj.get("moor_bundesland_val", "Schleswig-Holstein"),
        "Flaeche_ha": float(session_state_obj.get("moor_flaeche_val", 10.0)),
        "Moortyp": session_state_obj.get("moor_typ_val", "Hochmoor"),
        "Bewirtschaftung": session_state_obj.get("moor_bewirtschaftung_val", "Nasswiese"),
        "Moor_CO2_t_a": float(moor_row["CO2_t_a"]) if moor_row is not None else 0.0,
        "Moor_Netto_EUR_a": float(moor_row["Netto_EUR_a"]) if moor_row is not None else 0.0,
        "BECCS_CO2_t_a": float(beccs_row["CO2_t_a"]) if beccs_row is not None else 0.0,
        "BECCS_Netto_EUR_a": float(beccs_row["Netto_EUR_a"]) if beccs_row is not None else 0.0,
    }


def erstelle_szenario_ab_vergleich_df(szen_a, szen_b):
    zeilen = []
    for k in ["Bundesland", "Flaeche_ha", "Moortyp", "Bewirtschaftung", "Moor_CO2_t_a", "Moor_Netto_EUR_a", "BECCS_CO2_t_a", "BECCS_Netto_EUR_a"]:
        val_a = szen_a.get(k, "-") if szen_a else "-"
        val_b = szen_b.get(k, "-") if szen_b else "-"
        diff_str = "-"
        if isinstance(val_a, (int, float)) and isinstance(val_b, (int, float)):
            diff_str = f"{float(val_b) - float(val_a):+,.2f}"
        zeilen.append({
            "Parameter_Kennzahl": k,
            "Szenario_A": val_a,
            "Szenario_B": val_b,
            "Differenz_B_minus_A": diff_str,
        })
    return pd.DataFrame(zeilen)


with st.expander("🔀 Szenario A vs. Szenario B speichern & vergleichen", expanded=False):
    c96_1, c96_2, c96_3 = st.columns(3)
    if c96_1.button("Aktuellen Stand als Szenario A sichern", key="b96_save_a"):
        st.session_state.b95_szenario_a = erfasse_aktuelles_szenario(st.session_state, "Szenario A")
    if c96_2.button("Aktuellen Stand als Szenario B sichern", key="b96_save_b"):
        st.session_state.b95_szenario_b = erfasse_aktuelles_szenario(st.session_state, "Szenario B")
    if c96_3.button("Szenarien A & B löschen", key="b96_clear_ab"):
        st.session_state.b95_szenario_a = None
        st.session_state.b95_szenario_b = None
    if st.session_state.b95_szenario_a is not None or st.session_state.b95_szenario_b is not None:
        b96_df = erstelle_szenario_ab_vergleich_df(st.session_state.b95_szenario_a, st.session_state.b95_szenario_b)
        st.dataframe(b96_df, use_container_width=True)
        st.download_button(
            label="⬇️ Vergleich Szenario A vs. B als CSV laden",
            data=b96_df.to_csv(index=False).encode("utf-8"),
            file_name="vergleich_szenario_a_vs_b.csv",
            mime="text/csv",
            key="b96_ab_csv",
        )
    else:
        st.caption("Noch kein Szenario A oder B gesichert.")


def berechne_portfolio_mischung_df(anteil_moor_pct, netto_moor_a, co2_moor_t_a, kosten_volk_moor_a, netto_beccs_a, co2_beccs_t_a, kosten_volk_beccs_a):
    w_m = max(0.0, min(1.0, float(anteil_moor_pct) / 100.0))
    w_b = 1.0 - w_m
    misch_netto = w_m * float(netto_moor_a) + w_b * float(netto_beccs_a)
    misch_co2 = w_m * float(co2_moor_t_a) + w_b * float(co2_beccs_t_a)
    misch_kv = w_m * float(kosten_volk_moor_a) + w_b * float(kosten_volk_beccs_a)
    misch_kt_volk = (misch_kv / misch_co2) if misch_co2 > 0 else 0.0
    return pd.DataFrame([{
        "Anteil_Moor_pct": round(w_m * 100.0, 1),
        "Anteil_BECCS_pct": round(w_b * 100.0, 1),
        "Misch_CO2_t_a": round(misch_co2, 2),
        "Misch_Netto_EUR_a": round(misch_netto, 2),
        "Misch_Kosten_Volk_EUR_a": round(misch_kv, 2),
        "Misch_Kosten_Volk_EUR_pro_t": round(misch_kt_volk, 2),
    }])


with st.expander("🧩 Portfolio-Mix: Gewichtete Kombination aus Moor & BECCS", expanded=False):
    b98_anteil = st.slider("Gewichtung Moor / Paludikultur (%)", min_value=0, max_value=100, value=50, step=5, key="b98_moor_anteil")
    b98_df_u = erstelle_abschluss_uebersicht_df(st.session_state)
    b98_m_row = b98_df_u[b98_df_u["Modul"] == "Moor / Paludikultur"].iloc[0]
    b98_b_row = b98_df_u[b98_df_u["Modul"] == "BECCS-Anlage"].iloc[0]
    b98_mix_df = berechne_portfolio_mischung_df(
        b98_anteil,
        b98_m_row["Netto_EUR_a"],
        b98_m_row["CO2_t_a"],
        b98_m_row["Kosten_Volk_EUR_a"],
        b98_b_row["Netto_EUR_a"],
        b98_b_row["CO2_t_a"],
        b98_b_row["Kosten_Volk_EUR_a"],
    )
    st.dataframe(b98_mix_df, use_container_width=True)
    fig98 = go.Figure()
    anteile_x = list(range(0, 105, 10))
    netto_y = [
        round(((a / 100.0) * float(b98_m_row["Netto_EUR_a"]) + (1.0 - a / 100.0) * float(b98_b_row["Netto_EUR_a"])), 2)
        for a in anteile_x
    ]
    fig98.add_trace(go.Scatter(x=anteile_x, y=netto_y, mode="lines+markers", name="Gemischter Netto-Ertrag (€/a)"))
    fig98.update_layout(title="Netto-Ertrag in Abhängigkeit vom Moor-Anteil im Portfolio", xaxis_title="Anteil Moor / Paludikultur (%)", yaxis_title="Netto-Ertrag (€/Jahr)", template="plotly_white")
    st.plotly_chart(fig98, use_container_width=True)


def erstelle_modul_status_tabelle():
    return pd.DataFrame([
        {"Baustein": "Kulturen & Verwertungen", "Status": "Aktiv", "Details": "Nasswiese, Tierhaltung, Seggen, Torfmoos, Paludi-PV, Schilf, Rohrglanzgras, Schwarzerle, Rohrkolben"},
        {"Baustein": "Logistik & Lagerung", "Status": "Aktiv", "Details": "Distanzmatrizen, Mittelwert bei unbekannter Distanz, witterungsabhängige Lagerung"},
        {"Baustein": "BECCS & Sensitivitäten", "Status": "Aktiv", "Details": "CO₂-Zertifikatspreis, Biomassemenge & Abscheidegrad, Break-even-Preis"},
        {"Baustein": "Szenarien & Exporte", "Status": "Aktiv", "Details": "CSV-Exporte, JSON-Export, Szenario A/B-Vergleich und Portfolio-Mix"},
    ])


with st.expander("🧾 Modul-Übersicht & Ausbaustatus (Blöcke 1–100)", expanded=False):
    b100_df = erstelle_modul_status_tabelle()
    st.dataframe(b100_df, use_container_width=True)
    st.download_button(
        label="⬇️ Modul-Übersicht als CSV laden",
        data=b100_df.to_csv(index=False).encode("utf-8"),
        file_name="modul_uebersicht_1_bis_100.csv",
        mime="text/csv",
        key="b100_modul_csv",
    )


def erstelle_kombinierten_szenario_export_df(session_state_obj, anteil_moor_pct=50.0):
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    m_row = df_u[df_u["Modul"] == "Moor / Paludikultur"].iloc[0]
    b_row = df_u[df_u["Modul"] == "BECCS-Anlage"].iloc[0]
    df_mix = berechne_portfolio_mischung_df(
        anteil_moor_pct=anteil_moor_pct,
        netto_moor_a=m_row["Netto_EUR_a"],
        co2_moor_t_a=m_row["CO2_t_a"],
        kosten_volk_moor_a=m_row["Kosten_Volk_EUR_a"],
        netto_beccs_a=b_row["Netto_EUR_a"],
        co2_beccs_t_a=b_row["CO2_t_a"],
        kosten_volk_beccs_a=b_row["Kosten_Volk_EUR_a"],
    )
    mix_row = df_mix.iloc[0]
    df_ab = erstelle_szenario_ab_vergleich_df(
        session_state_obj.get("b95_szenario_a"),
        session_state_obj.get("b95_szenario_b"),
    )
    zeilen = []
    zeilen.append({
        "Kategorie": "Portfolio-Mix",
        "Bezeichnung": f"Moor {mix_row['Anteil_Moor_pct']}% / BECCS {mix_row['Anteil_BECCS_pct']}%",
        "Wert_1": f"CO2: {mix_row['Misch_CO2_t_a']} t/a",
        "Wert_2": f"Netto: {mix_row['Misch_Netto_EUR_a']} EUR/a",
        "Zusatz": f"Kosten Volk: {mix_row['Misch_Kosten_Volk_EUR_a']} EUR/a",
    })
    for _, r_ab in df_ab.iterrows():
        zeilen.append({
            "Kategorie": "Szenario A vs. B",
            "Bezeichnung": str(r_ab["Parameter_Kennzahl"]),
            "Wert_1": f"A: {r_ab['Szenario_A']}",
            "Wert_2": f"B: {r_ab['Szenario_B']}",
            "Zusatz": f"Diff (B-A): {r_ab['Differenz_B_minus_A']}",
        })
    return pd.DataFrame(zeilen)


with st.expander("📦 Kombinierter Export: Portfolio-Mix & Szenario A/B", expanded=False):
    b102_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b102_df = erstelle_kombinierten_szenario_export_df(st.session_state, anteil_moor_pct=b102_anteil)
    st.dataframe(b102_df, use_container_width=True)
    st.download_button(
        label="⬇️ Kombinierten Szenario-Export als CSV laden",
        data=b102_df.to_csv(index=False).encode("utf-8"),
        file_name="kombiniert_portfolio_und_szenario_ab.csv",
        mime="text/csv",
        key="b102_kombi_csv",
    )


def berechne_kumulierten_portfolio_cashflow(anteil_moor_pct, netto_moor_a, kosten_volk_moor_a, netto_beccs_a, kosten_volk_beccs_a, jahre_anzahl=10):
    w_m = max(0.0, min(1.0, float(anteil_moor_pct) / 100.0))
    w_b = 1.0 - w_m
    netto_mix_a = w_m * float(netto_moor_a) + w_b * float(netto_beccs_a)
    kv_mix_a = w_m * float(kosten_volk_moor_a) + w_b * float(kosten_volk_beccs_a)
    zeilen = []
    kum_netto = 0.0
    kum_kv = 0.0
    for j in range(1, int(jahre_anzahl) + 1):
        kum_netto += netto_mix_a
        kum_kv += kv_mix_a
        zeilen.append({
            "Jahr": j,
            "Portfolio_Netto_Jahr_EUR": round(netto_mix_a, 2),
            "Portfolio_Netto_Kum_EUR": round(kum_netto, 2),
            "Portfolio_Kosten_Volk_Jahr_EUR": round(kv_mix_a, 2),
            "Portfolio_Kosten_Volk_Kum_EUR": round(kum_kv, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("💹 10-Jahres-Cashflow des gewichteten Portfolio-Mix", expanded=False):
    b104_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b104_df_u = erstelle_abschluss_uebersicht_df(st.session_state)
    b104_m = b104_df_u[b104_df_u["Modul"] == "Moor / Paludikultur"].iloc[0]
    b104_b = b104_df_u[b104_df_u["Modul"] == "BECCS-Anlage"].iloc[0]
    b104_df = berechne_kumulierten_portfolio_cashflow(
        b104_anteil,
        b104_m["Netto_EUR_a"],
        b104_m["Kosten_Volk_EUR_a"],
        b104_b["Netto_EUR_a"],
        b104_b["Kosten_Volk_EUR_a"],
        jahre_anzahl=10,
    )
    st.dataframe(b104_df, use_container_width=True)
    fig104 = go.Figure()
    fig104.add_trace(go.Scatter(x=b104_df["Jahr"], y=b104_df["Portfolio_Netto_Kum_EUR"], mode="lines+markers", name="Portfolio Netto kum. (€)"))
    fig104.add_trace(go.Scatter(x=b104_df["Jahr"], y=b104_df["Portfolio_Kosten_Volk_Kum_EUR"], mode="lines", name="Portfolio Kosten Volk kum. (€)"))
    fig104.update_layout(title=f"10-Jahres-Verlauf Portfolio-Mix ({b104_anteil:.0f}% Moor)", xaxis_title="Jahre", yaxis_title="Euro (€)", template="plotly_white")
    st.plotly_chart(fig104, use_container_width=True)
    st.download_button(
        label="⬇️ Portfolio-Cashflow (10 Jahre) als CSV laden",
        data=b104_df.to_csv(index=False).encode("utf-8"),
        file_name="portfolio_cashflow_10_jahre.csv",
        mime="text/csv",
        key="b104_portfolio_cf_csv",
    )


def berechne_co2_pfad_vergleich_df(flaechen_groesse, moor_typ, vorher_nutzung, beccs_biomasse_t, beccs_abscheide_grad_pct):
    moor_co2 = float(flaechen_groesse) * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(moor_typ, 24.0) * (1.15 if vorher_nutzung == "Ackerland" else 1.0)
    beccs_co2 = float(beccs_biomasse_t) * 1.2 * (float(beccs_abscheide_grad_pct) / 100.0)
    zeilen = []
    for h in [1, 5, 10, 20]:
        j_n = float(h)
        m_kum = round(moor_co2 * j_n, 2)
        b_kum = round(beccs_co2 * j_n, 2)
        zeilen.append({
            "Horizont_Jahre": int(h),
            "Moor_CO2_kum_t": m_kum,
            "BECCS_CO2_kum_t": b_kum,
            "Gesamt_CO2_kum_t": round(m_kum + b_kum, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("🌿🔥 Kumulierte CO₂-Wirkung über Zeithorizonte (Moor & BECCS)", expanded=False):
    b106_df = berechne_co2_pfad_vergleich_df(
        float(st.session_state.get("moor_flaeche_val", 10.0)),
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("beccs_biomasse", 5000.0)),
        float(st.session_state.get("beccs_grad", 90)),
    )
    st.dataframe(b106_df, use_container_width=True)
    st.download_button(
        label="⬇️ Kumulierte CO₂-Wirkung als CSV laden",
        data=b106_df.to_csv(index=False).encode("utf-8"),
        file_name="kumulierte_co2_wirkung_horizonte.csv",
        mime="text/csv",
        key="b106_co2_horizonte_csv",
    )


def erstelle_gesamt_bundle_json(session_state_obj, anteil_moor_pct=50.0):
    import json
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    m_row = df_u[df_u["Modul"] == "Moor / Paludikultur"].iloc[0]
    b_row = df_u[df_u["Modul"] == "BECCS-Anlage"].iloc[0]
    df_mix = berechne_portfolio_mischung_df(
        anteil_moor_pct=anteil_moor_pct,
        netto_moor_a=m_row["Netto_EUR_a"],
        co2_moor_t_a=m_row["CO2_t_a"],
        kosten_volk_moor_a=m_row["Kosten_Volk_EUR_a"],
        netto_beccs_a=b_row["Netto_EUR_a"],
        co2_beccs_t_a=b_row["CO2_t_a"],
        kosten_volk_beccs_a=b_row["Kosten_Volk_EUR_a"],
    )
    df_co2_h = berechne_co2_pfad_vergleich_df(
        session_state_obj.get("moor_flaeche_val", 10.0),
        session_state_obj.get("moor_typ_val", "Hochmoor"),
        session_state_obj.get("moor_vorher_val", "Grünland"),
        session_state_obj.get("beccs_biomasse", 5000.0),
        session_state_obj.get("beccs_grad", 90),
    )
    bundle = {
        "uebersicht_module": df_u.to_dict(orient="records"),
        "portfolio_mix": df_mix.to_dict(orient="records"),
        "co2_horizonte": df_co2_h.to_dict(orient="records"),
        "szenario_a": session_state_obj.get("b95_szenario_a"),
        "szenario_b": session_state_obj.get("b95_szenario_b"),
    }
    return json.dumps(bundle, indent=2, ensure_ascii=False)


with st.expander("📦 Gesamt-Bundle (Module, Portfolio-Mix, CO₂-Horizonte & A/B)", expanded=False):
    b108_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b108_json = erstelle_gesamt_bundle_json(st.session_state, anteil_moor_pct=b108_anteil)
    st.code(b108_json, language="json")
    st.download_button(
        label="⬇️ Gesamt-Bundle als JSON laden",
        data=b108_json.encode("utf-8"),
        file_name="gesamt_bundle_klima_hub.json",
        mime="application/json",
        key="b108_bundle_json_btn",
    )


def erstelle_kennzahlen_flach_df(session_state_obj, anteil_moor_pct=50.0):
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    m_row = df_u[df_u["Modul"] == "Moor / Paludikultur"].iloc[0]
    b_row = df_u[df_u["Modul"] == "BECCS-Anlage"].iloc[0]
    df_mix = berechne_portfolio_mischung_df(
        anteil_moor_pct=anteil_moor_pct,
        netto_moor_a=m_row["Netto_EUR_a"],
        co2_moor_t_a=m_row["CO2_t_a"],
        kosten_volk_moor_a=m_row["Kosten_Volk_EUR_a"],
        netto_beccs_a=b_row["Netto_EUR_a"],
        co2_beccs_t_a=b_row["CO2_t_a"],
        kosten_volk_beccs_a=b_row["Kosten_Volk_EUR_a"],
    ).iloc[0]
    return pd.DataFrame([
        {"Kennzahl": "Moor CO2 (t/a)", "Wert": m_row["CO2_t_a"]},
        {"Kennzahl": "Moor Kosten Bauer (€/a)", "Wert": m_row["Kosten_Bauer_EUR_a"]},
        {"Kennzahl": "Moor Kosten Volk (€/a)", "Wert": m_row["Kosten_Volk_EUR_a"]},
        {"Kennzahl": "Moor Netto (€/a)", "Wert": m_row["Netto_EUR_a"]},
        {"Kennzahl": "BECCS CO2 (t/a)", "Wert": b_row["CO2_t_a"]},
        {"Kennzahl": "BECCS Kosten Firma (€/a)", "Wert": b_row["Kosten_Bauer_EUR_a"]},
        {"Kennzahl": "BECCS Kosten Volk (€/a)", "Wert": b_row["Kosten_Volk_EUR_a"]},
        {"Kennzahl": "BECCS Netto (€/a)", "Wert": b_row["Netto_EUR_a"]},
        {"Kennzahl": f"Portfolio ({df_mix['Anteil_Moor_pct']}% Moor) CO2 (t/a)", "Wert": df_mix["Misch_CO2_t_a"]},
        {"Kennzahl": f"Portfolio ({df_mix['Anteil_Moor_pct']}% Moor) Netto (€/a)", "Wert": df_mix["Misch_Netto_EUR_a"]},
        {"Kennzahl": f"Portfolio ({df_mix['Anteil_Moor_pct']}% Moor) Kosten Volk (€/a)", "Wert": df_mix["Misch_Kosten_Volk_EUR_a"]},
    ])


with st.expander("📄 Flache Kennzahlen-Tabelle für Weiterverarbeitung (CSV)", expanded=False):
    b110_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b110_df = erstelle_kennzahlen_flach_df(st.session_state, anteil_moor_pct=b110_anteil)
    st.dataframe(b110_df, use_container_width=True)
    st.download_button(
        label="⬇️ Flache Kennzahlen als CSV laden",
        data=b110_df.to_csv(index=False).encode("utf-8"),
        file_name="kennzahlen_flach_klima_hub.csv",
        mime="text/csv",
        key="b110_flach_csv_btn",
    )


def berechne_beccs_preisschwelle_fuer_gewinn(kosten_firma_a, co2_abgeschieden_t_a, ziel_netto_eur_a=0.0):
    co2_t = float(co2_abgeschieden_t_a)
    if co2_t <= 0:
        return 0.0
    return round((float(kosten_firma_a) + float(ziel_netto_eur_a)) / co2_t, 2)


with st.expander("🎯 Ziel-Nettoertrag & benötigter CO₂-Preis bei BECCS", expanded=False):
    b112_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b112_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b112_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b112_bau = float(st.session_state.get("beccs_flaeche", 2500.0))
    b112_menge = float(st.session_state.get("beccs_biomasse", 5000.0))
    b112_grad = float(st.session_state.get("beccs_grad", 90))
    b112_co2 = b112_menge * 1.2 * (b112_grad / 100.0)
    b112_kf = ((b112_tech_f + b112_herk_f + b112_bio_f) * b112_co2 + b112_bau * 15.0) if b112_co2 > 0 else 0.0
    b112_ziel_netto = st.number_input("Gewünschter jährlicher BECCS-Nettoertrag (€/a):", value=0.0, step=10000.0, key="b112_ziel_netto")
    b112_req_preis = berechne_beccs_preisschwelle_fuer_gewinn(b112_kf, b112_co2, b112_ziel_netto)
    c112_1, c112_2 = st.columns(2)
    c112_1.metric("Abgeschiedenes CO₂ / Jahr", f"{b112_co2:,.2f} t CO₂")
    c112_2.metric("Benötigter CO₂-Preis", f"{b112_req_preis:,.2f} € / t CO₂")


def berechne_flaechen_staffel_moor_df(flaechen_liste, moor_typ, vorher_nutzung, bisherige_ertraege_pro_ha, kaufkosten_gesamt):
    zeilen = []
    for fl in flaechen_liste:
        fl_val = float(fl)
        co2_t = fl_val * {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 22.0}.get(moor_typ, 24.0) * (1.15 if vorher_nutzung == "Ackerland" else 1.0)
        d_nw = berechne_nasswiese_biomasse_kosten_und_erloes(fl_val, bisherige_ertraege_pro_ha, "Landwirtschaftliche Nutzung", "Heu", None, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt)
        kb_a = fl_val * d_nw["kosten_bauer_ha"]
        kv_a = fl_val * d_nw["kosten_volk_ha"]
        netto_a = d_nw["netto_gesamt"]
        zeilen.append({
            "Flaeche_ha": fl_val,
            "CO2_Minderung_t_a": round(co2_t, 2),
            "Kosten_Bauer_EUR_a": round(kb_a, 2),
            "Kosten_Volk_EUR_a": round(kv_a, 2),
            "Netto_Ertrag_EUR_a": round(netto_a, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("📐 Flächenstaffel-Übersicht Moor (5 bis 100 ha)", expanded=False):
    b114_df = berechne_flaechen_staffel_moor_df(
        [5.0, 10.0, 25.0, 50.0, 100.0],
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
    )
    st.dataframe(b114_df, use_container_width=True)
    st.download_button(
        label="⬇️ Flächenstaffel Moor als CSV laden",
        data=b114_df.to_csv(index=False).encode("utf-8"),
        file_name="flaechenstaffel_moor_5_bis_100_ha.csv",
        mime="text/csv",
        key="b114_flaechenstaffel_csv",
    )


def berechne_biomasse_staffel_beccs_df(biomasse_liste, abscheide_grad_pct, kosten_faktor_eur_t, flaechen_kosten_a, co2_preis_eur_t):
    zeilen = []
    for bm in biomasse_liste:
        bm_val = float(bm)
        co2_t = bm_val * 1.2 * (float(abscheide_grad_pct) / 100.0)
        kf_a = ((float(kosten_faktor_eur_t) * co2_t) + float(flaechen_kosten_a)) if co2_t > 0 else 0.0
        kv_a = kf_a * 0.4
        erl_a = co2_t * float(co2_preis_eur_t)
        netto_a = erl_a - kf_a
        zeilen.append({
            "Biomasse_t_a": bm_val,
            "CO2_abgeschieden_t_a": round(co2_t, 2),
            "Kosten_Firma_EUR_a": round(kf_a, 2),
            "Kosten_Volk_EUR_a": round(kv_a, 2),
            "Netto_EUR_a": round(netto_a, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("🔥 Biomasse-Staffel BECCS (1.000 bis 25.000 t/a)", expanded=False):
    b116_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b116_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b116_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b116_df = berechne_biomasse_staffel_beccs_df(
        [1000.0, 2500.0, 5000.0, 10000.0, 25000.0],
        float(st.session_state.get("beccs_grad", 90)),
        b116_tech_f + b116_herk_f + b116_bio_f,
        float(st.session_state.get("beccs_flaeche", 2500.0)) * 15.0,
        float(st.session_state.get("beccs_preis", 120.0)),
    )
    st.dataframe(b116_df, use_container_width=True)
    st.download_button(
        label="⬇️ Biomasse-Staffel BECCS als CSV laden",
        data=b116_df.to_csv(index=False).encode("utf-8"),
        file_name="biomasse_staffel_beccs.csv",
        mime="text/csv",
        key="b116_biomasse_staffel_csv",
    )


def erstelle_kombinierten_staffel_export_df(df_moor_staffel, df_beccs_staffel):
    m_kopie = df_moor_staffel.copy()
    m_kopie.insert(0, "Pfad", "Moor (Flächenstaffel)")
    m_norm = pd.DataFrame({
        "Pfad": m_kopie["Pfad"],
        "Skalierung": m_kopie["Flaeche_ha"].astype(str) + " ha",
        "CO2_t_a": m_kopie["CO2_Minderung_t_a"],
        "Kosten_Primaer_EUR_a": m_kopie["Kosten_Bauer_EUR_a"],
        "Kosten_Volk_EUR_a": m_kopie["Kosten_Volk_EUR_a"],
        "Netto_EUR_a": m_kopie["Netto_Ertrag_EUR_a"],
    })
    b_kopie = df_beccs_staffel.copy()
    b_norm = pd.DataFrame({
        "Pfad": "BECCS (Biomasse-Staffel)",
        "Skalierung": b_kopie["Biomasse_t_a"].astype(str) + " t/a",
        "CO2_t_a": b_kopie["CO2_abgeschieden_t_a"],
        "Kosten_Primaer_EUR_a": b_kopie["Kosten_Firma_EUR_a"],
        "Kosten_Volk_EUR_a": b_kopie["Kosten_Volk_EUR_a"],
        "Netto_EUR_a": b_kopie["Netto_EUR_a"],
    })
    return pd.concat([m_norm, b_norm], ignore_index=True)


with st.expander("📤 Kombinierter Staffel-Export (Moor-Fläche & BECCS-Biomasse)", expanded=False):
    b118_m = berechne_flaechen_staffel_moor_df(
        [5.0, 10.0, 25.0, 50.0, 100.0],
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
    )
    b118_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b118_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b118_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b118_b = berechne_biomasse_staffel_beccs_df(
        [1000.0, 2500.0, 5000.0, 10000.0, 25000.0],
        float(st.session_state.get("beccs_grad", 90)),
        b118_tech_f + b118_herk_f + b118_bio_f,
        float(st.session_state.get("beccs_flaeche", 2500.0)) * 15.0,
        float(st.session_state.get("beccs_preis", 120.0)),
    )
    b118_df = erstelle_kombinierten_staffel_export_df(b118_m, b118_b)
    st.dataframe(b118_df, use_container_width=True)
    st.download_button(
        label="⬇️ Kombinierte Staffel-Tabelle als CSV laden",
        data=b118_df.to_csv(index=False).encode("utf-8"),
        file_name="kombinierte_staffeln_moor_und_beccs.csv",
        mime="text/csv",
        key="b118_kombi_staffel_csv",
    )


def berechne_staffel_summen_moor(df_moor_staffel):
    if df_moor_staffel is None or df_moor_staffel.empty:
        return {"flaeche_summe_ha": 0.0, "co2_summe_t_a": 0.0, "kosten_bauer_summe_a": 0.0, "kosten_volk_summe_a": 0.0, "netto_summe_a": 0.0}
    return {
        "flaeche_summe_ha": round(float(df_moor_staffel["Flaeche_ha"].sum()), 2),
        "co2_summe_t_a": round(float(df_moor_staffel["CO2_Minderung_t_a"].sum()), 2),
        "kosten_bauer_summe_a": round(float(df_moor_staffel["Kosten_Bauer_EUR_a"].sum()), 2),
        "kosten_volk_summe_a": round(float(df_moor_staffel["Kosten_Volk_EUR_a"].sum()), 2),
        "netto_summe_a": round(float(df_moor_staffel["Netto_Ertrag_EUR_a"].sum()), 2),
    }


with st.expander("📊 Summenwerte über die Flächenstaffel Moor (5 – 100 ha)", expanded=False):
    b120_m_df = berechne_flaechen_staffel_moor_df(
        [5.0, 10.0, 25.0, 50.0, 100.0],
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
    )
    b120_sum = berechne_staffel_summen_moor(b120_m_df)
    c120_1, c120_2, c120_3 = st.columns(3)
    c120_1.metric("Flächensumme (Staffeln)", f"{b120_sum['flaeche_summe_ha']:,.2f} ha")
    c120_2.metric("CO₂-Summe / Jahr", f"{b120_sum['co2_summe_t_a']:,.2f} t CO₂")
    c120_3.metric("Netto-Summe / Jahr", f"{b120_sum['netto_summe_a']:,.2f} €")
    c120_4, c120_5 = st.columns(2)
    c120_4.metric("Kosten Bauer Summe / Jahr", f"{b120_sum['kosten_bauer_summe_a']:,.2f} €")
    c120_5.metric("Kosten Volk Summe / Jahr", f"{b120_sum['kosten_volk_summe_a']:,.2f} €")


def berechne_staffel_summen_beccs(df_beccs_staffel):
    if df_beccs_staffel is None or df_beccs_staffel.empty:
        return {"biomasse_summe_t_a": 0.0, "co2_summe_t_a": 0.0, "kosten_firma_summe_a": 0.0, "kosten_volk_summe_a": 0.0, "netto_summe_a": 0.0}
    return {
        "biomasse_summe_t_a": round(float(df_beccs_staffel["Biomasse_t_a"].sum()), 2),
        "co2_summe_t_a": round(float(df_beccs_staffel["CO2_abgeschieden_t_a"].sum()), 2),
        "kosten_firma_summe_a": round(float(df_beccs_staffel["Kosten_Firma_EUR_a"].sum()), 2),
        "kosten_volk_summe_a": round(float(df_beccs_staffel["Kosten_Volk_EUR_a"].sum()), 2),
        "netto_summe_a": round(float(df_beccs_staffel["Netto_EUR_a"].sum()), 2),
    }


with st.expander("📈 Summenwerte über die Biomasse-Staffel BECCS (1.000 – 25.000 t/a)", expanded=False):
    b122_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b122_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b122_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b122_b_df = berechne_biomasse_staffel_beccs_df(
        [1000.0, 2500.0, 5000.0, 10000.0, 25000.0],
        float(st.session_state.get("beccs_grad", 90)),
        b122_tech_f + b122_herk_f + b122_bio_f,
        float(st.session_state.get("beccs_flaeche", 2500.0)) * 15.0,
        float(st.session_state.get("beccs_preis", 120.0)),
    )
    b122_sum = berechne_staffel_summen_beccs(b122_b_df)
    c122_1, c122_2, c122_3 = st.columns(3)
    c122_1.metric("Biomasse-Summe (Staffeln)", f"{b122_sum['biomasse_summe_t_a']:,.2f} t/a")
    c122_2.metric("CO₂-Summe / Jahr", f"{b122_sum['co2_summe_t_a']:,.2f} t CO₂")
    c122_3.metric("Netto-Summe / Jahr", f"{b122_sum['netto_summe_a']:,.2f} €")
    c122_4, c122_5 = st.columns(2)
    c122_4.metric("Kosten Firma Summe / Jahr", f"{b122_sum['kosten_firma_summe_a']:,.2f} €")
    c122_5.metric("Kosten Volk Summe / Jahr", f"{b122_sum['kosten_volk_summe_a']:,.2f} €")


def erstelle_staffel_summen_vergleich_df(moor_summen_dict, beccs_summen_dict):
    return pd.DataFrame([
        {
            "Pfad": "Moor (Flächenstaffel 5–100 ha)",
            "CO2_Summe_t_a": moor_summen_dict.get("co2_summe_t_a", 0.0),
            "Kosten_Primaer_Summe_a": moor_summen_dict.get("kosten_bauer_summe_a", 0.0),
            "Kosten_Volk_Summe_a": moor_summen_dict.get("kosten_volk_summe_a", 0.0),
            "Netto_Summe_a": moor_summen_dict.get("netto_summe_a", 0.0),
        },
        {
            "Pfad": "BECCS (Biomasse-Staffel 1.000–25.000 t/a)",
            "CO2_Summe_t_a": beccs_summen_dict.get("co2_summe_t_a", 0.0),
            "Kosten_Primaer_Summe_a": beccs_summen_dict.get("kosten_firma_summe_a", 0.0),
            "Kosten_Volk_Summe_a": beccs_summen_dict.get("kosten_volk_summe_a", 0.0),
            "Netto_Summe_a": beccs_summen_dict.get("netto_summe_a", 0.0),
        },
    ])


with st.expander("⚖️ Staffelsummen im Vergleich: Moor vs. BECCS", expanded=False):
    b124_m_df = berechne_flaechen_staffel_moor_df(
        [5.0, 10.0, 25.0, 50.0, 100.0],
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
    )
    b124_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b124_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b124_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b124_b_df = berechne_biomasse_staffel_beccs_df(
        [1000.0, 2500.0, 5000.0, 10000.0, 25000.0],
        float(st.session_state.get("beccs_grad", 90)),
        b124_tech_f + b124_herk_f + b124_bio_f,
        float(st.session_state.get("beccs_flaeche", 2500.0)) * 15.0,
        float(st.session_state.get("beccs_preis", 120.0)),
    )
    b124_df = erstelle_staffel_summen_vergleich_df(
        berechne_staffel_summen_moor(b124_m_df),
        berechne_staffel_summen_beccs(b124_b_df),
    )
    st.dataframe(b124_df, use_container_width=True)
    st.download_button(
        label="⬇️ Staffelsummen-Vergleich als CSV laden",
        data=b124_df.to_csv(index=False).encode("utf-8"),
        file_name="staffelsummen_vergleich_moor_vs_beccs.csv",
        mime="text/csv",
        key="b124_staffel_vergleich_csv",
    )


def erstelle_summen_und_ab_export_df(moor_summen_dict, beccs_summen_dict, szen_a, szen_b):
    df_s = erstelle_staffel_summen_vergleich_df(moor_summen_dict, beccs_summen_dict).copy()
    df_s.insert(0, "Bereich", "Staffelsummen")
    df_s_norm = pd.DataFrame({
        "Bereich": df_s["Bereich"],
        "Kennzahl": df_s["Pfad"],
        "Wert_Primar": df_s["CO2_Summe_t_a"],
        "Wert_Sekundaer": df_s["Netto_Summe_a"],
        "Info": "Kosten Volk: " + df_s["Kosten_Volk_Summe_a"].astype(str) + " EUR/a",
    })
    df_ab = erstelle_szenario_ab_vergleich_df(szen_a, szen_b).copy()
    df_ab_norm = pd.DataFrame({
        "Bereich": "Szenario A vs. B",
        "Kennzahl": df_ab["Parameter_Kennzahl"],
        "Wert_Primar": df_ab["Szenario_A"].astype(str),
        "Wert_Sekundaer": df_ab["Szenario_B"].astype(str),
        "Info": "Diff (B-A): " + df_ab["Differenz_B_minus_A"].astype(str),
    })
    return pd.concat([df_s_norm, df_ab_norm], ignore_index=True)


with st.expander("📦 Gesamt-Export: Staffelsummen & Szenario A/B (CSV)", expanded=False):
    b126_m_df = berechne_flaechen_staffel_moor_df(
        [5.0, 10.0, 25.0, 50.0, 100.0],
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
    )
    b126_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b126_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b126_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b126_b_df = berechne_biomasse_staffel_beccs_df(
        [1000.0, 2500.0, 5000.0, 10000.0, 25000.0],
        float(st.session_state.get("beccs_grad", 90)),
        b126_tech_f + b126_herk_f + b126_bio_f,
        float(st.session_state.get("beccs_flaeche", 2500.0)) * 15.0,
        float(st.session_state.get("beccs_preis", 120.0)),
    )
    b126_df = erstelle_summen_und_ab_export_df(
        berechne_staffel_summen_moor(b126_m_df),
        berechne_staffel_summen_beccs(b126_b_df),
        st.session_state.get("b95_szenario_a"),
        st.session_state.get("b95_szenario_b"),
    )
    st.dataframe(b126_df, use_container_width=True)
    st.download_button(
        label="⬇️ Staffelsummen & Szenario A/B als CSV laden",
        data=b126_df.to_csv(index=False).encode("utf-8"),
        file_name="staffelsummen_und_szenario_ab.csv",
        mime="text/csv",
        key="b126_summen_ab_csv",
    )


def berechne_durchschnitt_je_staffelstufe(moor_summen_dict, anzahl_stufen=5, beccs_summen_dict=None):
    stufen = max(int(anzahl_stufen), 1)
    m_co2_avg = round(float(moor_summen_dict.get("co2_summe_t_a", 0.0)) / stufen, 2)
    m_netto_avg = round(float(moor_summen_dict.get("netto_summe_a", 0.0)) / stufen, 2)
    m_kv_avg = round(float(moor_summen_dict.get("kosten_volk_summe_a", 0.0)) / stufen, 2)
    zeilen = [{
        "Pfad": "Moor (Durchschnitt / Stufe)",
        "CO2_Avg_t_a": m_co2_avg,
        "Kosten_Volk_Avg_EUR_a": m_kv_avg,
        "Netto_Avg_EUR_a": m_netto_avg,
    }]
    if beccs_summen_dict is not None:
        zeilen.append({
            "Pfad": "BECCS (Durchschnitt / Stufe)",
            "CO2_Avg_t_a": round(float(beccs_summen_dict.get("co2_summe_t_a", 0.0)) / stufen, 2),
            "Kosten_Volk_Avg_EUR_a": round(float(beccs_summen_dict.get("kosten_volk_summe_a", 0.0)) / stufen, 2),
            "Netto_Avg_EUR_a": round(float(beccs_summen_dict.get("netto_summe_a", 0.0)) / stufen, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("📊 Durchschnittswerte je Staffelstufe (Moor & BECCS)", expanded=False):
    b128_m_df = berechne_flaechen_staffel_moor_df(
        [5.0, 10.0, 25.0, 50.0, 100.0],
        st.session_state.get("moor_typ_val", "Hochmoor"),
        st.session_state.get("moor_vorher_val", "Grünland"),
        float(st.session_state.get("moor_ertrag_val", 800.0)),
        float(st.session_state.get("moor_kaufkosten_val", 0.0)),
    )
    b128_tech_f = {"Aminwäsche (Post-Combustion)": 90.0, "Oxyfuel-Verfahren": 110.0, "Druckwechseladsorption (PSA)": 80.0}.get(st.session_state.get("beccs_tech", "Aminwäsche (Post-Combustion)"), 90.0)
    b128_herk_f = {"Regional (< 50 km)": 10.0, "National (50 - 200 km)": 25.0, "International (> 200 km)": 50.0}.get(st.session_state.get("beccs_herkunft", "Regional (< 50 km)"), 10.0)
    b128_bio_f = {"Forstrestholz / Altholz": 15.0, "Landwirtschaftliche Reststoffe (Stroh)": 20.0, "Spezielle Energiepflanzen (Miscanthus)": 40.0}.get(st.session_state.get("beccs_art", "Forstrestholz / Altholz"), 15.0)
    b128_b_df = berechne_biomasse_staffel_beccs_df(
        [1000.0, 2500.0, 5000.0, 10000.0, 25000.0],
        float(st.session_state.get("beccs_grad", 90)),
        b128_tech_f + b128_herk_f + b128_bio_f,
        float(st.session_state.get("beccs_flaeche", 2500.0)) * 15.0,
        float(st.session_state.get("beccs_preis", 120.0)),
    )
    b128_df = berechne_durchschnitt_je_staffelstufe(
        berechne_staffel_summen_moor(b128_m_df),
        anzahl_stufen=5,
        beccs_summen_dict=berechne_staffel_summen_beccs(b128_b_df),
    )
    st.dataframe(b128_df, use_container_width=True)
    st.download_button(
        label="⬇️ Durchschnittswerte je Staffelstufe als CSV laden",
        data=b128_df.to_csv(index=False).encode("utf-8"),
        file_name="durchschnitt_je_staffelstufe.csv",
        mime="text/csv",
        key="b128_avg_stufen_csv",
    )


def erstelle_gesamt_projekt_zusammenfassung_df(session_state_obj, anteil_moor_pct=50.0):
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    m_row = df_u[df_u["Modul"] == "Moor / Paludikultur"].iloc[0]
    b_row = df_u[df_u["Modul"] == "BECCS-Anlage"].iloc[0]
    df_mix = berechne_portfolio_mischung_df(
        anteil_moor_pct=anteil_moor_pct,
        netto_moor_a=m_row["Netto_EUR_a"],
        co2_moor_t_a=m_row["CO2_t_a"],
        kosten_volk_moor_a=m_row["Kosten_Volk_EUR_a"],
        netto_beccs_a=b_row["Netto_EUR_a"],
        co2_beccs_t_a=b_row["CO2_t_a"],
        kosten_volk_beccs_a=b_row["Kosten_Volk_EUR_a"],
    ).iloc[0]
    return pd.DataFrame([
        {"Bereich": "Moor / Paludikultur", "CO2_t_a": m_row["CO2_t_a"], "Kosten_Primaer_EUR_a": m_row["Kosten_Bauer_EUR_a"], "Kosten_Volk_EUR_a": m_row["Kosten_Volk_EUR_a"], "Netto_EUR_a": m_row["Netto_EUR_a"]},
        {"Bereich": "BECCS-Anlage", "CO2_t_a": b_row["CO2_t_a"], "Kosten_Primaer_EUR_a": b_row["Kosten_Bauer_EUR_a"], "Kosten_Volk_EUR_a": b_row["Kosten_Volk_EUR_a"], "Netto_EUR_a": b_row["Netto_EUR_a"]},
        {"Bereich": f"Portfolio ({df_mix['Anteil_Moor_pct']}% Moor)", "CO2_t_a": df_mix["Misch_CO2_t_a"], "Kosten_Primaer_EUR_a": "-", "Kosten_Volk_EUR_a": df_mix["Misch_Kosten_Volk_EUR_a"], "Netto_EUR_a": df_mix["Misch_Netto_EUR_a"]},
    ])


with st.expander("📋 Kompakter Gesamtüberblick: Moor, BECCS & Portfolio", expanded=False):
    b130_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b130_df = erstelle_gesamt_projekt_zusammenfassung_df(st.session_state, anteil_moor_pct=b130_anteil)
    st.dataframe(b130_df, use_container_width=True)
    st.download_button(
        label="⬇️ Gesamtüberblick (Moor, BECCS & Portfolio) als CSV laden",
        data=b130_df.to_csv(index=False).encode("utf-8"),
        file_name="gesamtueberblick_moor_beccs_portfolio.csv",
        mime="text/csv",
        key="b130_gesamtueberblick_csv",
    )


def erstelle_10_jahres_portfolio_und_pfade_df(session_state_obj, anteil_moor_pct=50.0, jahre_anzahl=10):
    j_n = float(jahre_anzahl)
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    m_row = df_u[df_u["Modul"] == "Moor / Paludikultur"].iloc[0]
    b_row = df_u[df_u["Modul"] == "BECCS-Anlage"].iloc[0]
    df_mix = berechne_portfolio_mischung_df(
        anteil_moor_pct=anteil_moor_pct,
        netto_moor_a=m_row["Netto_EUR_a"],
        co2_moor_t_a=m_row["CO2_t_a"],
        kosten_volk_moor_a=m_row["Kosten_Volk_EUR_a"],
        netto_beccs_a=b_row["Netto_EUR_a"],
        co2_beccs_t_a=b_row["CO2_t_a"],
        kosten_volk_beccs_a=b_row["Kosten_Volk_EUR_a"],
    ).iloc[0]
    return pd.DataFrame([
        {
            "Pfad": "Moor / Paludikultur",
            "CO2_10J_t": round(float(m_row["CO2_t_a"]) * j_n, 2),
            "Kosten_Volk_10J_EUR": round(float(m_row["Kosten_Volk_EUR_a"]) * j_n, 2),
            "Netto_10J_EUR": round(float(m_row["Netto_EUR_a"]) * j_n, 2),
        },
        {
            "Pfad": "BECCS-Anlage",
            "CO2_10J_t": round(float(b_row["CO2_t_a"]) * j_n, 2),
            "Kosten_Volk_10J_EUR": round(float(b_row["Kosten_Volk_EUR_a"]) * j_n, 2),
            "Netto_10J_EUR": round(float(b_row["Netto_EUR_a"]) * j_n, 2),
        },
        {
            "Pfad": f"Portfolio ({df_mix['Anteil_Moor_pct']}% Moor)",
            "CO2_10J_t": round(float(df_mix["Misch_CO2_t_a"]) * j_n, 2),
            "Kosten_Volk_10J_EUR": round(float(df_mix["Misch_Kosten_Volk_EUR_a"]) * j_n, 2),
            "Netto_10J_EUR": round(float(df_mix["Misch_Netto_EUR_a"]) * j_n, 2),
        },
    ])


with st.expander("⏳ 10-Jahres-Vergleich: Moor, BECCS & Portfolio", expanded=False):
    b132_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b132_df = erstelle_10_jahres_portfolio_und_pfade_df(st.session_state, anteil_moor_pct=b132_anteil, jahre_anzahl=10)
    st.dataframe(b132_df, use_container_width=True)
    st.download_button(
        label="⬇️ 10-Jahres-Vergleich (Moor, BECCS & Portfolio) als CSV laden",
        data=b132_df.to_csv(index=False).encode("utf-8"),
        file_name="vergleich_10_jahre_moor_beccs_portfolio.csv",
        mime="text/csv",
        key="b132_10j_pfade_csv",
    )


def berechne_durchschnitt_je_jahr_df(df_10j_pfade, jahre_anzahl=10):
    j_n = max(float(jahre_anzahl), 1.0)
    zeilen = []
    for _, r in df_10j_pfade.iterrows():
        zeilen.append({
            "Pfad": str(r["Pfad"]),
            "CO2_Avg_t_a": round(float(r["CO2_10J_t"]) / j_n, 2),
            "Kosten_Volk_Avg_EUR_a": round(float(r["Kosten_Volk_10J_EUR"]) / j_n, 2),
            "Netto_Avg_EUR_a": round(float(r["Netto_10J_EUR"]) / j_n, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("📉 Jahresdurchschnitte aus dem 10-Jahres-Vergleich", expanded=False):
    b134_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b134_10j = erstelle_10_jahres_portfolio_und_pfade_df(st.session_state, anteil_moor_pct=b134_anteil, jahre_anzahl=10)
    b134_df = berechne_durchschnitt_je_jahr_df(b134_10j, jahre_anzahl=10)
    st.dataframe(b134_df, use_container_width=True)
    st.download_button(
        label="⬇️ Jahresdurchschnitte (10-Jahres-Basis) als CSV laden",
        data=b134_df.to_csv(index=False).encode("utf-8"),
        file_name="jahresdurchschnitte_10_jahre_pfade.csv",
        mime="text/csv",
        key="b134_avg_10j_csv",
    )


def erstelle_kombinierten_10j_und_durchschnitt_export_df(df_10j_pfade, df_avg_pfade):
    t1 = df_10j_pfade.copy()
    t1.insert(0, "Auswertung", "10-Jahres-Summe")
    t1_norm = pd.DataFrame({
        "Auswertung": t1["Auswertung"],
        "Pfad": t1["Pfad"],
        "CO2_t": t1["CO2_10J_t"],
        "Kosten_Volk_EUR": t1["Kosten_Volk_10J_EUR"],
        "Netto_EUR": t1["Netto_10J_EUR"],
    })
    t2 = df_avg_pfade.copy()
    t2.insert(0, "Auswertung", "Durchschnitt / Jahr (10J)")
    t2_norm = pd.DataFrame({
        "Auswertung": t2["Auswertung"],
        "Pfad": t2["Pfad"],
        "CO2_t": t2["CO2_Avg_t_a"],
        "Kosten_Volk_EUR": t2["Kosten_Volk_Avg_EUR_a"],
        "Netto_EUR": t2["Netto_Avg_EUR_a"],
    })
    return pd.concat([t1_norm, t2_norm], ignore_index=True)


with st.expander("📤 Kombinierter Export: 10-Jahres-Summen & Jahresdurchschnitte", expanded=False):
    b136_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b136_10j = erstelle_10_jahres_portfolio_und_pfade_df(st.session_state, anteil_moor_pct=b136_anteil, jahre_anzahl=10)
    b136_avg = berechne_durchschnitt_je_jahr_df(b136_10j, jahre_anzahl=10)
    b136_df = erstelle_kombinierten_10j_und_durchschnitt_export_df(b136_10j, b136_avg)
    st.dataframe(b136_df, use_container_width=True)
    st.download_button(
        label="⬇️ Kombinierten 10J- & Durchschnitts-Export als CSV laden",
        data=b136_df.to_csv(index=False).encode("utf-8"),
        file_name="kombiniert_10j_summen_und_durchschnitte.csv",
        mime="text/csv",
        key="b136_kombi_10j_csv",
    )


def erstelle_finales_gesamt_export_paket_json(session_state_obj, anteil_moor_pct=50.0):
    import json
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    df_10j = erstelle_10_jahres_portfolio_und_pfade_df(session_state_obj, anteil_moor_pct=anteil_moor_pct, jahre_anzahl=10)
    df_avg = berechne_durchschnitt_je_jahr_df(df_10j, jahre_anzahl=10)
    df_kombi = erstelle_kombinierten_10j_und_durchschnitt_export_df(df_10j, df_avg)
    paket = {
        "jahresuebersicht": df_u.to_dict(orient="records"),
        "zehn_jahres_summen": df_10j.to_dict(orient="records"),
        "jahresdurchschnitte_10j": df_avg.to_dict(orient="records"),
        "kombiniert_10j_und_durchschnitte": df_kombi.to_dict(orient="records"),
        "szenario_a": session_state_obj.get("b95_szenario_a"),
        "szenario_b": session_state_obj.get("b95_szenario_b"),
    }
    return json.dumps(paket, indent=2, ensure_ascii=False)


with st.expander("📦 Finales Gesamtpaket (Jahreswerte, 10J-Summen, Durchschnitte & A/B)", expanded=False):
    b138_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b138_json = erstelle_finales_gesamt_export_paket_json(st.session_state, anteil_moor_pct=b138_anteil)
    st.code(b138_json, language="json")
    st.download_button(
        label="⬇️ Finales Gesamtpaket als JSON laden",
        data=b138_json.encode("utf-8"),
        file_name="finales_gesamtpaket_klima_hub.json",
        mime="application/json",
        key="b138_final_json_btn",
    )


def berechne_10_jahres_co2_anteile_df(df_10j_pfade):
    if df_10j_pfade is None or df_10j_pfade.empty:
        return pd.DataFrame(columns=["Pfad", "CO2_10J_t", "Anteil_an_Einzelpfaden_pct"])
    einzel = df_10j_pfade[df_10j_pfade["Pfad"].isin(["Moor / Paludikultur", "BECCS-Anlage"])].copy()
    gesamt_einzel = float(einzel["CO2_10J_t"].sum()) if not einzel.empty else 0.0
    zeilen = []
    for _, r in df_10j_pfade.iterrows():
        pfad = str(r["Pfad"])
        co2_val = float(r["CO2_10J_t"])
        if pfad in ["Moor / Paludikultur", "BECCS-Anlage"] and gesamt_einzel > 0:
            anteil = round((co2_val / gesamt_einzel) * 100.0, 2)
        else:
            anteil = 100.0 if pfad.startswith("Portfolio") else 0.0
        zeilen.append({
            "Pfad": pfad,
            "CO2_10J_t": round(co2_val, 2),
            "Anteil_an_Einzelpfaden_pct": anteil,
        })
    return pd.DataFrame(zeilen)


with st.expander("📊 10-Jahres-CO₂-Anteile im Pfadvergleich (%)", expanded=False):
    b140_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b140_10j = erstelle_10_jahres_portfolio_und_pfade_df(st.session_state, anteil_moor_pct=b140_anteil, jahre_anzahl=10)
    b140_df = berechne_10_jahres_co2_anteile_df(b140_10j)
    st.dataframe(b140_df, use_container_width=True)
    st.download_button(
        label="⬇️ 10-Jahres-CO₂-Anteile als CSV laden",
        data=b140_df.to_csv(index=False).encode("utf-8"),
        file_name="co2_anteile_10_jahre_pfade.csv",
        mime="text/csv",
        key="b140_co2_anteile_csv",
    )


def erstelle_kombinierten_10j_anteile_export_df(df_10j_pfade, df_10j_anteile):
    t_links = df_10j_pfade.merge(df_10j_anteile[["Pfad", "Anteil_an_Einzelpfaden_pct"]], on="Pfad", how="left")
    return t_links.reset_index(drop=True)


with st.expander("📤 Kombinierter 10-Jahres-Export inkl. CO₂-Anteilen (CSV)", expanded=False):
    b142_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b142_10j = erstelle_10_jahres_portfolio_und_pfade_df(st.session_state, anteil_moor_pct=b142_anteil, jahre_anzahl=10)
    b142_ant = berechne_10_jahres_co2_anteile_df(b142_10j)
    b142_df = erstelle_kombinierten_10j_anteile_export_df(b142_10j, b142_ant)
    st.dataframe(b142_df, use_container_width=True)
    st.download_button(
        label="⬇️ Kombinierten 10J-Export inkl. Anteilen als CSV laden",
        data=b142_df.to_csv(index=False).encode("utf-8"),
        file_name="kombiniert_10j_mit_co2_anteilen.csv",
        mime="text/csv",
        key="b142_kombi_anteile_csv",
    )


def berechne_spezifische_10j_kosten_pro_t_co2(df_10j_pfade):
    zeilen = []
    for _, r in df_10j_pfade.iterrows():
        co2_10j = float(r["CO2_10J_t"])
        kv_10j = float(r["Kosten_Volk_10J_EUR"])
        netto_10j = float(r["Netto_10J_EUR"])
        kv_pro_t = round(kv_10j / co2_10j, 2) if co2_10j > 0 else 0.0
        netto_pro_t = round(netto_10j / co2_10j, 2) if co2_10j > 0 else 0.0
        zeilen.append({
            "Pfad": str(r["Pfad"]),
            "CO2_10J_t": round(co2_10j, 2),
            "Kosten_Volk_EUR_pro_t_10J": kv_pro_t,
            "Netto_EUR_pro_t_10J": netto_pro_t,
        })
    return pd.DataFrame(zeilen)


with st.expander("🧮 Spezifische 10-Jahres-Kennzahlen je Tonne CO₂ (€/t)", expanded=False):
    b144_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b144_10j = erstelle_10_jahres_portfolio_und_pfade_df(st.session_state, anteil_moor_pct=b144_anteil, jahre_anzahl=10)
    b144_df = berechne_spezifische_10j_kosten_pro_t_co2(b144_10j)
    st.dataframe(b144_df, use_container_width=True)
    st.download_button(
        label="⬇️ Spezifische 10J-Kennzahlen je t CO₂ als CSV laden",
        data=b144_df.to_csv(index=False).encode("utf-8"),
        file_name="spezifische_10j_kennzahlen_je_t_co2.csv",
        mime="text/csv",
        key="b144_spez_10j_csv",
    )


def erstelle_komplett_10j_auswertung_df(session_state_obj, anteil_moor_pct=50.0, jahre_anzahl=10):
    df_10j = erstelle_10_jahres_portfolio_und_pfade_df(session_state_obj, anteil_moor_pct=anteil_moor_pct, jahre_anzahl=jahre_anzahl)
    df_ant = berechne_10_jahres_co2_anteile_df(df_10j)
    df_spez = berechne_spezifische_10j_kosten_pro_t_co2(df_10j)
    merged = df_10j.merge(df_ant[["Pfad", "Anteil_an_Einzelpfaden_pct"]], on="Pfad", how="left")
    merged = merged.merge(df_spez[["Pfad", "Kosten_Volk_EUR_pro_t_10J", "Netto_EUR_pro_t_10J"]], on="Pfad", how="left")
    return merged.reset_index(drop=True)


with st.expander("📋 Komplett-Auswertung 10 Jahre (Summen, CO₂-Anteile & €/t)", expanded=False):
    b146_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b146_df = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b146_anteil, jahre_anzahl=10)
    st.dataframe(b146_df, use_container_width=True)
    st.download_button(
        label="⬇️ Komplett-Auswertung 10 Jahre als CSV laden",
        data=b146_df.to_csv(index=False).encode("utf-8"),
        file_name="komplett_auswertung_10_jahre.csv",
        mime="text/csv",
        key="b146_komplett_10j_csv",
    )


def ermittle_beste_10j_pfade(df_komplett_10j):
    if df_komplett_10j is None or df_komplett_10j.empty:
        return {"bester_netto_pfad": "-", "bester_netto_eur": 0.0, "bester_co2_pfad": "-", "bester_co2_t": 0.0}
    idx_netto = df_komplett_10j["Netto_10J_EUR"].idxmax()
    idx_co2 = df_komplett_10j["CO2_10J_t"].idxmax()
    row_netto = df_komplett_10j.loc[idx_netto]
    row_co2 = df_komplett_10j.loc[idx_co2]
    return {
        "bester_netto_pfad": str(row_netto["Pfad"]),
        "bester_netto_eur": round(float(row_netto["Netto_10J_EUR"]), 2),
        "bester_co2_pfad": str(row_co2["Pfad"]),
        "bester_co2_t": round(float(row_co2["CO2_10J_t"]), 2),
    }


with st.expander("🥇 Bestwert-Pfad 10 Jahre (Netto-Ertrag & CO₂-Minderung)", expanded=False):
    b148_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b148_df = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b148_anteil, jahre_anzahl=10)
    b148_best = ermittle_beste_10j_pfade(b148_df)
    c148_1, c148_2 = st.columns(2)
    c148_1.metric(
        label=f"Höchster 10J-Nettoertrag ({b148_best['bester_netto_pfad']})",
        value=f"{b148_best['bester_netto_eur']:,.2f} €",
    )
    c148_2.metric(
        label=f"Höchste 10J-CO₂-Wirkung ({b148_best['bester_co2_pfad']})",
        value=f"{b148_best['bester_co2_t']:,.2f} t CO₂",
    )


def erstelle_finalen_gesamt_report_df(session_state_obj, anteil_moor_pct=50.0, jahre_anzahl=10):
    df_kombi = erstelle_komplett_10j_auswertung_df(session_state_obj, anteil_moor_pct=anteil_moor_pct, jahre_anzahl=jahre_anzahl).copy()
    best_info = ermittle_beste_10j_pfade(df_kombi)
    df_kombi["Ist_Bester_Netto_10J"] = df_kombi["Pfad"] == best_info["bester_netto_pfad"]
    df_kombi["Ist_Bester_CO2_10J"] = df_kombi["Pfad"] == best_info["bester_co2_pfad"]
    return df_kombi.reset_index(drop=True)


with st.expander("🏁 Finaler 10-Jahres-Report inkl. Bestwert-Markierung (CSV)", expanded=False):
    b150_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b150_df = erstelle_finalen_gesamt_report_df(st.session_state, anteil_moor_pct=b150_anteil, jahre_anzahl=10)
    st.dataframe(b150_df, use_container_width=True)
    st.download_button(
        label="⬇️ Finalen 10-Jahres-Report als CSV laden",
        data=b150_df.to_csv(index=False).encode("utf-8"),
        file_name="finaler_10_jahres_report_klima_hub.csv",
        mime="text/csv",
        key="b150_final_report_csv",
    )


def erstelle_gesamt_markdown_zusammenfassung(session_state_obj, anteil_moor_pct=50.0, jahre_anzahl=10):
    df_rep = erstelle_finalen_gesamt_report_df(session_state_obj, anteil_moor_pct=anteil_moor_pct, jahre_anzahl=jahre_anzahl)
    best_inf = ermittle_beste_10j_pfade(df_rep)
    zeilen = [
        "# Zusammenfassung – Moor / Paludikultur & BECCS",
        f"- **Bester 10J-Nettoertrag:** {best_inf['bester_netto_pfad']} ({best_inf['bester_netto_eur']:,.2f} €)",
        f"- **Höchste 10J-CO₂-Wirkung:** {best_inf['bester_co2_pfad']} ({best_inf['bester_co2_t']:,.2f} t CO₂)",
        "",
        "| Pfad | CO₂ 10J (t) | Kosten Volk 10J (€) | Netto 10J (€) | €/t CO₂ Volk (10J) |",
        "|---|---:|---:|---:|---:|",
    ]
    for _, r in df_rep.iterrows():
        zeilen.append(
            f"| {r['Pfad']} | {float(r['CO2_10J_t']):,.2f} | {float(r['Kosten_Volk_10J_EUR']):,.2f} | {float(r['Netto_10J_EUR']):,.2f} | {float(r['Kosten_Volk_EUR_pro_t_10J']):,.2f} |"
        )
    return "\n".join(zeilen)


with st.expander("📝 Markdown-Zusammenfassung für Bericht & Dokumentation", expanded=False):
    b152_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b152_md = erstelle_gesamt_markdown_zusammenfassung(st.session_state, anteil_moor_pct=b152_anteil, jahre_anzahl=10)
    st.code(b152_md, language="markdown")
    st.download_button(
        label="⬇️ Markdown-Zusammenfassung als MD-Datei laden",
        data=b152_md.encode("utf-8"),
        file_name="zusammenfassung_moor_beccs.md",
        mime="text/markdown",
        key="b152_md_download",
    )


def berechne_netto_abstand_top2_10j(df_komplett_10j):
    if df_komplett_10j is None or df_komplett_10j.empty or len(df_komplett_10j) < 2:
        return {"bester_pfad": "-", "zweiter_pfad": "-", "abstand_eur": 0.0, "abstand_pct": 0.0}
    sortiert = df_komplett_10j.sort_values("Netto_10J_EUR", ascending=False).reset_index(drop=True)
    r1 = sortiert.iloc[0]
    r2 = sortiert.iloc[1]
    n1 = float(r1["Netto_10J_EUR"])
    n2 = float(r2["Netto_10J_EUR"])
    diff_eur = round(n1 - n2, 2)
    diff_pct = round((diff_eur / abs(n2)) * 100.0, 2) if abs(n2) > 0 else 0.0
    return {
        "bester_pfad": str(r1["Pfad"]),
        "zweiter_pfad": str(r2["Pfad"]),
        "abstand_eur": diff_eur,
        "abstand_pct": diff_pct,
    }


with st.expander("📏 Netto-Abstand Top-1 vs. Top-2 (10-Jahres-Horizont)", expanded=False):
    b154_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b154_df = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b154_anteil, jahre_anzahl=10)
    b154_ab = berechne_netto_abstand_top2_10j(b154_df)
    c154_1, c154_2, c154_3 = st.columns(3)
    c154_1.metric("Platz 1 (Netto 10J)", b154_ab["bester_pfad"])
    c154_2.metric("Platz 2 (Netto 10J)", b154_ab["zweiter_pfad"])
    c154_3.metric("Vorsprung Platz 1", f"{b154_ab['abstand_eur']:+,.2f} € ({b154_ab['abstand_pct']:+.2f} %)")


def berechne_co2_abstand_top2_10j(df_komplett_10j):
    if df_komplett_10j is None or df_komplett_10j.empty or len(df_komplett_10j) < 2:
        return {"bester_pfad": "-", "zweiter_pfad": "-", "abstand_t": 0.0, "abstand_pct": 0.0}
    sortiert = df_komplett_10j.sort_values("CO2_10J_t", ascending=False).reset_index(drop=True)
    r1 = sortiert.iloc[0]
    r2 = sortiert.iloc[1]
    c1 = float(r1["CO2_10J_t"])
    c2 = float(r2["CO2_10J_t"])
    diff_t = round(c1 - c2, 2)
    diff_pct = round((diff_t / abs(c2)) * 100.0, 2) if abs(c2) > 0 else 0.0
    return {
        "bester_pfad": str(r1["Pfad"]),
        "zweiter_pfad": str(r2["Pfad"]),
        "abstand_t": diff_t,
        "abstand_pct": diff_pct,
    }


with st.expander("🌿 CO₂-Abstand Top-1 vs. Top-2 (10-Jahres-Horizont)", expanded=False):
    b156_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b156_df = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b156_anteil, jahre_anzahl=10)
    b156_ab = berechne_co2_abstand_top2_10j(b156_df)
    c156_1, c156_2, c156_3 = st.columns(3)
    c156_1.metric("Platz 1 (CO₂ 10J)", b156_ab["bester_pfad"])
    c156_2.metric("Platz 2 (CO₂ 10J)", b156_ab["zweiter_pfad"])
    c156_3.metric("Vorsprung Platz 1", f"{b156_ab['abstand_t']:+,.2f} t ({b156_ab['abstand_pct']:+.2f} %)")


def erstelle_top2_abstaende_export_df(netto_ab_dict, co2_ab_dict):
    return pd.DataFrame([
        {
            "Dimension": "Netto-Ertrag (10 Jahre)",
            "Platz_1": netto_ab_dict.get("bester_pfad", "-"),
            "Platz_2": netto_ab_dict.get("zweiter_pfad", "-"),
            "Vorsprung_Absolut": netto_ab_dict.get("abstand_eur", 0.0),
            "Einheit_Absolut": "EUR",
            "Vorsprung_Pct": netto_ab_dict.get("abstand_pct", 0.0),
        },
        {
            "Dimension": "CO2-Wirkung (10 Jahre)",
            "Platz_1": co2_ab_dict.get("bester_pfad", "-"),
            "Platz_2": co2_ab_dict.get("zweiter_pfad", "-"),
            "Vorsprung_Absolut": co2_ab_dict.get("abstand_t", 0.0),
            "Einheit_Absolut": "t CO2",
            "Vorsprung_Pct": co2_ab_dict.get("abstand_pct", 0.0),
        },
    ])


with st.expander("📤 Export: Top-1 vs. Top-2 Abstände (Netto & CO₂, 10 Jahre)", expanded=False):
    b158_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b158_df_k = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b158_anteil, jahre_anzahl=10)
    b158_n_ab = berechne_netto_abstand_top2_10j(b158_df_k)
    b158_c_ab = berechne_co2_abstand_top2_10j(b158_df_k)
    b158_df = erstelle_top2_abstaende_export_df(b158_n_ab, b158_c_ab)
    st.dataframe(b158_df, use_container_width=True)
    st.download_button(
        label="⬇️ Top-1 vs. Top-2 Abstände als CSV laden",
        data=b158_df.to_csv(index=False).encode("utf-8"),
        file_name="top2_abstaende_10_jahre.csv",
        mime="text/csv",
        key="b158_top2_csv",
    )


def erstelle_10j_ranking_df(df_komplett_10j):
    if df_komplett_10j is None or df_komplett_10j.empty:
        return pd.DataFrame(columns=["Rang_Netto", "Rang_CO2", "Pfad", "Netto_10J_EUR", "CO2_10J_t", "Kosten_Volk_EUR_pro_t_10J"])
    df_r = df_komplett_10j.copy()
    df_r["Rang_Netto"] = df_r["Netto_10J_EUR"].rank(ascending=False, method="min").astype(int)
    df_r["Rang_CO2"] = df_r["CO2_10J_t"].rank(ascending=False, method="min").astype(int)
    df_r = df_r.sort_values(["Rang_Netto", "Rang_CO2"]).reset_index(drop=True)
    return df_r[["Rang_Netto", "Rang_CO2", "Pfad", "Netto_10J_EUR", "CO2_10J_t", "Kosten_Volk_EUR_pro_t_10J"]]


with st.expander("🏆 10-Jahres-Ranking der Pfade (Netto-Ertrag & CO₂-Wirkung)", expanded=False):
    b160_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b160_df_k = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b160_anteil, jahre_anzahl=10)
    b160_df = erstelle_10j_ranking_df(b160_df_k)
    st.dataframe(b160_df, use_container_width=True)
    st.download_button(
        label="⬇️ 10-Jahres-Ranking als CSV laden",
        data=b160_df.to_csv(index=False).encode("utf-8"),
        file_name="ranking_10_jahre_pfade.csv",
        mime="text/csv",
        key="b160_ranking_10j_csv",
    )


def berechne_gewichteten_score_10j(df_komplett_10j, gewicht_netto=0.5, gewicht_co2=0.5):
    if df_komplett_10j is None or df_komplett_10j.empty:
        return pd.DataFrame(columns=["Pfad", "Score_0_100", "Netto_10J_EUR", "CO2_10J_t"])
    g_n = max(float(gewicht_netto), 0.0)
    g_c = max(float(gewicht_co2), 0.0)
    summe_g = (g_n + g_c) if (g_n + g_c) > 0 else 1.0
    wn = g_n / summe_g
    wc = g_c / summe_g

    n_vals = df_komplett_10j["Netto_10J_EUR"].astype(float)
    c_vals = df_komplett_10j["CO2_10J_t"].astype(float)
    n_span = float(n_vals.max() - n_vals.min())
    c_span = float(c_vals.max() - c_vals.min())

    zeilen = []
    for _, r in df_komplett_10j.iterrows():
        n_norm = ((float(r["Netto_10J_EUR"]) - float(n_vals.min())) / n_span) if n_span > 0 else 1.0
        c_norm = ((float(r["CO2_10J_t"]) - float(c_vals.min())) / c_span) if c_span > 0 else 1.0
        score = round(((wn * n_norm) + (wc * c_norm)) * 100.0, 2)
        zeilen.append({
            "Pfad": str(r["Pfad"]),
            "Score_0_100": score,
            "Netto_10J_EUR": round(float(r["Netto_10J_EUR"]), 2),
            "CO2_10J_t": round(float(r["CO2_10J_t"]), 2),
        })
    return pd.DataFrame(zeilen).sort_values("Score_0_100", ascending=False).reset_index(drop=True)


with st.expander("🎚️ Gewichteter Ziel-Score (Netto-Ertrag vs. CO₂-Wirkung, 10 Jahre)", expanded=False):
    b162_w_netto = st.slider("Gewichtung Netto-Ertrag", min_value=0.0, max_value=1.0, value=0.5, step=0.05, key="b162_gewicht_netto")
    b162_w_co2 = round(1.0 - float(b162_w_netto), 2)
    st.caption(f"Aktive Gewichtung: {b162_w_netto:.2f} Netto-Ertrag / {b162_w_co2:.2f} CO₂-Wirkung")
    b162_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b162_df_k = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b162_anteil, jahre_anzahl=10)
    b162_df = berechne_gewichteten_score_10j(b162_df_k, gewicht_netto=b162_w_netto, gewicht_co2=b162_w_co2)
    st.dataframe(b162_df, use_container_width=True)
    st.download_button(
        label="⬇️ Gewichteten Ziel-Score als CSV laden",
        data=b162_df.to_csv(index=False).encode("utf-8"),
        file_name="gewichteter_ziel_score_10_jahre.csv",
        mime="text/csv",
        key="b162_score_csv",
    )


def erstelle_score_sieger_export_df(df_score_10j, df_komplett_10j):
    if df_score_10j is None or df_score_10j.empty:
        return pd.DataFrame(columns=["Pfad", "Score_0_100", "Netto_10J_EUR", "CO2_10J_t", "Kosten_Volk_10J_EUR", "Kosten_Volk_EUR_pro_t_10J"])
    sieger = df_score_10j.iloc[0]
    pfad_name = str(sieger["Pfad"])
    detail = df_komplett_10j[df_komplett_10j["Pfad"] == pfad_name]
    kv_10j = float(detail["Kosten_Volk_10J_EUR"].iloc[0]) if not detail.empty else 0.0
    kv_pro_t = float(detail["Kosten_Volk_EUR_pro_t_10J"].iloc[0]) if not detail.empty else 0.0
    return pd.DataFrame([{
        "Pfad": pfad_name,
        "Score_0_100": round(float(sieger["Score_0_100"]), 2),
        "Netto_10J_EUR": round(float(sieger["Netto_10J_EUR"]), 2),
        "CO2_10J_t": round(float(sieger["CO2_10J_t"]), 2),
        "Kosten_Volk_10J_EUR": round(kv_10j, 2),
        "Kosten_Volk_EUR_pro_t_10J": round(kv_pro_t, 2),
    }])


with st.expander("🏅 Score-Sieger & Kennzahlen-Export (10 Jahre)", expanded=False):
    b164_w_netto = float(st.session_state.get("b162_gewicht_netto", 0.5))
    b164_w_co2 = round(1.0 - b164_w_netto, 2)
    b164_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b164_df_k = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b164_anteil, jahre_anzahl=10)
    b164_df_s = berechne_gewichteten_score_10j(b164_df_k, gewicht_netto=b164_w_netto, gewicht_co2=b164_w_co2)
    b164_df = erstelle_score_sieger_export_df(b164_df_s, b164_df_k)
    st.dataframe(b164_df, use_container_width=True)
    st.download_button(
        label="⬇️ Score-Sieger (10 Jahre) als CSV laden",
        data=b164_df.to_csv(index=False).encode("utf-8"),
        file_name="score_sieger_10_jahre.csv",
        mime="text/csv",
        key="b164_score_sieger_csv",
    )


def berechne_pfad_differenz_matrix_10j(df_komplett_10j):
    if df_komplett_10j is None or df_komplett_10j.empty:
        return pd.DataFrame(columns=["Pfad", "Netto_10J_EUR", "Diff_Netto_zu_Max_EUR", "CO2_10J_t", "Diff_CO2_zu_Max_t"])
    max_netto = float(df_komplett_10j["Netto_10J_EUR"].max())
    max_co2 = float(df_komplett_10j["CO2_10J_t"].max())
    zeilen = []
    for _, r in df_komplett_10j.iterrows():
        n_val = float(r["Netto_10J_EUR"])
        c_val = float(r["CO2_10J_t"])
        zeilen.append({
            "Pfad": str(r["Pfad"]),
            "Netto_10J_EUR": round(n_val, 2),
            "Diff_Netto_zu_Max_EUR": round(n_val - max_netto, 2),
            "CO2_10J_t": round(c_val, 2),
            "Diff_CO2_zu_Max_t": round(c_val - max_co2, 2),
        })
    return pd.DataFrame(zeilen)


with st.expander("↔️ Pfad-Abstände zum jeweiligen Maximum (10 Jahre)", expanded=False):
    b166_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b166_df_k = erstelle_komplett_10j_auswertung_df(st.session_state, anteil_moor_pct=b166_anteil, jahre_anzahl=10)
    b166_df = berechne_pfad_differenz_matrix_10j(b166_df_k)
    st.dataframe(b166_df, use_container_width=True)
    st.download_button(
        label="⬇️ Pfad-Abstände zum Maximum als CSV laden",
        data=b166_df.to_csv(index=False).encode("utf-8"),
        file_name="pfad_abstaende_maximum_10_jahre.csv",
        mime="text/csv",
        key="b166_max_diff_csv",
    )


def ermittle_aktive_top_kennzahlen(session_state_obj, anteil_moor_pct=50.0, gewicht_netto=0.5):
    df_komplett = erstelle_komplett_10j_auswertung_df(
        session_state_obj,
        anteil_moor_pct=anteil_moor_pct,
        jahre_anzahl=10,
    )
    gewicht_co2 = round(1.0 - float(gewicht_netto), 2)
    df_score = berechne_gewichteten_score_10j(
        df_komplett,
        gewicht_netto=gewicht_netto,
        gewicht_co2=gewicht_co2,
    )
    df_sieger = erstelle_score_sieger_export_df(df_score, df_komplett)
    sieger_row = df_sieger.iloc[0] if not df_sieger.empty else None
    df_u = erstelle_abschluss_uebersicht_df(session_state_obj)
    m_row = df_u[df_u["Modul"] == "Moor / Paludikultur"].iloc[0] if not df_u.empty else None
    b_row = df_u[df_u["Modul"] == "BECCS-Anlage"].iloc[0] if len(df_u) > 1 else None
    return {
        "top_pfad": str(sieger_row["Pfad"]) if sieger_row is not None else "-",
        "top_score": float(sieger_row["Score_0_100"]) if sieger_row is not None else 0.0,
        "top_netto_10j": float(sieger_row["Netto_10J_EUR"]) if sieger_row is not None else 0.0,
        "top_co2_10j": float(sieger_row["CO2_10J_t"]) if sieger_row is not None else 0.0,
        "moor_netto_a": float(m_row["Netto_EUR_a"]) if m_row is not None else 0.0,
        "beccs_netto_a": float(b_row["Netto_EUR_a"]) if b_row is not None else 0.0,
    }


def wende_beste_option_hervorhebung_an(optionen, bester_wert):
    if not optionen:
        return []
    if "beste_option_ermitteln" in globals() and callable(globals()["beste_option_ermitteln"]):
        try:
            ermittelt = globals()["beste_option_ermitteln"](optionen, bester_wert)
            if isinstance(ermittelt, (list, tuple)):
                return list(ermittelt)
        except Exception:
            pass
    return [
        f"🟢 {opt}" if str(opt) == str(bester_wert) and not str(opt).startswith("🟢 ") else str(opt)
        for opt in optionen
    ]


with st.expander("🚀 Direkte Top-Kennzahlen (`tab1`) & Bestwert-Markierung", expanded=False):
    b169_anteil = float(st.session_state.get("b98_moor_anteil", 50))
    b169_w_netto = float(st.session_state.get("b162_gewicht_netto", 0.5))
    b169_top = ermittle_aktive_top_kennzahlen(
        st.session_state,
        anteil_moor_pct=b169_anteil,
        gewicht_netto=b169_w_netto,
    )
    if "top_kennzahlen_container" in globals() and globals()["top_kennzahlen_container"] is not None:
        with globals()["top_kennzahlen_container"]:
            t1_c1, t1_c2, t1_c3 = st.columns(3)
            t1_c1.metric("Führender Pfad (10J-Score)", b169_top["top_pfad"], f"{b169_top['top_score']:.2f} / 100")
            t1_c2.metric("Netto-Ertrag (10 Jahre)", f"{b169_top['top_netto_10j']:,.2f} €")
            t1_c3.metric("CO₂-Wirkung (10 Jahre)", f"{b169_top['top_co2_10j']:,.2f} t CO₂")
    else:
        c169_1, c169_2, c169_3 = st.columns(3)
        c169_1.metric("Führender Pfad (10J-Score)", b169_top["top_pfad"], f"{b169_top['top_score']:.2f} / 100")
        c169_2.metric("Netto-Ertrag (10 Jahre)", f"{b169_top['top_netto_10j']:,.2f} €")
        c169_3.metric("CO₂-Wirkung (10 Jahre)", f"{b169_top['top_co2_10j']:,.2f} t CO₂")

    b169_pfade = ["Moor / Paludikultur", "BECCS-Anlage", f"Portfolio ({b169_anteil:.1f}% Moor)"]
    b169_bester = b169_top["top_pfad"]
    b169_markiert = wende_beste_option_hervorhebung_an(b169_pfade, b169_bester)
    st.selectbox(
        "Pfad-Auswahl mit Bestwert-Hervorhebung:",
        options=b169_markiert,
        index=0,
        key="b169_pfad_select_best",
    )
