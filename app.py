import streamlit as st

st.set_page_config(page_title="Klima- & Berechnungs-Hub", layout="wide")

if "moor_step" not in st.session_state:
    st.session_state.moor_step = 0


def render_hover_bild(schluessel: str, titel: str, untertitel: str = "", extra_url: str | None = None):
    bild_daten = {
        "moor_start": ("Moor & Klimaschutz", "Wiedervernässung, CO₂-Bindung & Paludikultur", "#065f46", "#1d4ed8", "🌿"),
        "Nasswiese": ("Nasswiese", "Feuchtgrünland, Biodiversität & Biomasse", "#15803d", "#0284c7", "🌾"),
        "Tierhaltung": ("Extensive Tierhaltung", "Wasserbüffel, Robustrinder & Wildgatter", "#78350f", "#047857", "🐃"),
        "Seggen": ("Seggen-Paludikultur", "Nasse Seggenbestände & stoffliche Nutzung", "#0f766e", "#1e40af", "🌱"),
        "Torfmoos": ("Torfmoos (Sphagnum)", "Substratrohstoff & Hochmoor-Renaturierung", "#047857", "#0369a1", "💧"),
        "Paludi-PV": ("Paludi-Photovoltaik", "Solarstrom + nasse Flächennutzung kombiniert", "#1e3a8a", "#0d9488", "☀️"),
        "Rohrglanzgras": ("Rohrglanzgras", "Sommer- oder Wintermahd & Veredelung", "#166534", "#2563eb", "🌿"),
        "Schwarzerle": ("Schwarzerle", "Lang- oder Kurzumtrieb auf nassen Böden", "#14532d", "#334155", "🌳"),
        "Schilf": ("Schilf (Phragmites)", "Dachreed, Dämmstoffe & energetische Pfade", "#0f766e", "#1d4ed8", "🌾"),
        "Rohrkolben": ("Rohrkolben (Typha)", "Hohe Wasserstände & vielseitige Biomasse", "#1e40af", "#059669", "🪴"),
        "Konventionelles Grünland / Acker": ("Ausgangsfläche", "Konventionelle Nutzung vs. Wiedervernässung", "#475569", "#64748b", "🚜"),
        "beccs_anlage": ("BECCS-Technologie", "Biomasse, CO₂-Abscheidung & Speicherung", "#0f172a", "#2563eb", "⚡"),
    }
    svg_titel, svg_sub, c1, c2, emoji = bild_daten.get(schluessel, bild_daten["moor_start"])
    grad_id = f"grad_{abs(hash(schluessel))}"
    sub_html = f'<div style="font-size:0.82rem; opacity:0.8; margin-top:2px;">{untertitel}</div>' if untertitel else ""

    if extra_url and extra_url.startswith("http"):
        medien_html = f'<img src="{extra_url}" alt="{titel}" style="width:100%; height:175px; object-fit:cover; display:block;"/>'
    else:
        medien_html = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 320" '
            f'preserveAspectRatio="xMidYMid slice" style="width:100%; height:175px; display:block;">'
            f'<defs><linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/>'
            f'</linearGradient></defs>'
            f'<rect width="640" height="320" fill="url(#{grad_id})"/>'
            f'<circle cx="540" cy="70" r="95" fill="#ffffff" fill-opacity="0.10"/>'
            f'<circle cx="95" cy="275" r="120" fill="#ffffff" fill-opacity="0.08"/>'
            f'<text x="36" y="84" font-size="42">{emoji}</text>'
            f'<text x="36" y="152" fill="#ffffff" font-family="sans-serif" font-size="28" font-weight="800">{svg_titel}</text>'
            f'<text x="36" y="190" fill="#e2e8f0" font-family="sans-serif" font-size="17">{svg_sub}</text>'
            f'</svg>'
        )

    st.markdown(
        f'<div style="border:1px solid rgba(128,128,128,0.35); border-radius:12px; overflow:hidden; margin-bottom:12px;">'
        f'{medien_html}'
        f'<div style="padding:10px 14px;">'
        f'<div style="font-size:0.95rem; font-weight:700;">{titel}</div>'
        f'{sub_html}'
        f'</div></div>',
        unsafe_allow_html=True,
    )


def render_stepper(current_step: int):
    steps = [
        ("Schritt 1", "Fläche & Ausgangslage"),
        ("Schritt 2", "Bewirtschaftung & Pegel"),
        ("Schritt 3", "Nutzung, Logistik & Ergebnis"),
    ]
    cols = st.columns(3)
    for idx, (num, title) in enumerate(steps):
        status = " • Aktiv" if idx == current_step else (" ✓" if idx < current_step else "")
        with cols[idx]:
            st.info(f"**{num}{status}**\n\n{title}")


st.title("🌱 Klima- & Berechnungs-Hub")
st.caption("Interaktive Wirtschaftlichkeits- & Klimawirkungsanalyse für Moor-Wiedervernässung, Paludikultur und BECCS")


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


def render_gruenen_stern_hinweis(beste_opt, aktiv: bool):
    if aktiv and beste_opt is not None:
        st.markdown(
            f'<div style="margin: 2px 0 12px 0; font-size: 0.9rem; font-weight: 700;">'
            f'<span style="color: #22c55e; font-size: 1.15rem; margin-right: 6px;">★</span>'
            f'<span>Beste Option: {beste_opt}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )


def render_radio_gruenen_hinweis(beste_opt, aktiv: bool, format_func=None):
    if aktiv and beste_opt is not None:
        label_txt = format_func(beste_opt) if format_func is not None else str(beste_opt)
        st.markdown(
            f'<div style="margin: -4px 0 12px 0; padding: 6px 10px; border-radius: 8px; '
            f'background: rgba(34, 197, 94, 0.12); border-left: 3px solid #22c55e; '
            f'font-size: 0.88rem; font-weight: 600; display: inline-flex; align-items: center; gap: 6px;">'
            f'<span style="color: #16a34a; font-size: 1.05rem;">● ★</span>'
            f'<span>Beste Option: <strong>{label_txt}</strong></span>'
            f'</div>',
            unsafe_allow_html=True,
        )


def best_radio(label, options, key, aktiv=True, beste_opt=None, index=0, format_func=None):
    if not options:
        return None
    sicherer_idx = index if isinstance(index, int) and 0 <= index < len(options) else 0

    def _fmt(opt):
        basis = format_func(opt) if format_func is not None else str(opt)
        if aktiv and beste_opt is not None and opt == beste_opt:
            return f"★ {basis} (Beste Option)"
        return basis

    val = st.radio(label, options, index=sicherer_idx, format_func=_fmt, key=key)
    render_radio_gruenen_hinweis(beste_opt, aktiv, format_func=format_func)
    return val


def opt_selectbox(label, options, key, aktiv=True, beste_opt=None, index=None, format_func=None, beste_label=None):
    if not options:
        return None
    if index is not None:
        default_idx = min(index, len(options) - 1)
    elif aktiv and beste_opt in options:
        default_idx = options.index(beste_opt)
    else:
        default_idx = 0

    def _fmt(opt):
        text = format_func(opt) if format_func is not None else str(opt)
        if aktiv and beste_opt is not None and opt == beste_opt:
            return f"★ {text}"
        return text

    val = st.selectbox(label, options, index=default_idx, format_func=_fmt, key=key)
    anzeige = beste_label if beste_label is not None else beste_opt
    render_gruenen_stern_hinweis(anzeige, aktiv)
    return val


WASSERSTAND_BEREICHE = {
    "Konventionelles Grünland / Acker": (-100, -50),
    "Tierhaltung": (-90, -30),
    "Nasswiese": (-80, -10),
    "Rohrglanzgras": (-70, -10),
    "Schwarzerle": (-50, 10),
    "Schilf": (-30, 20),
    "Torfmoos": (-10, 0),
    "Seggen": (-20, 15),
    "Rohrkolben": (0, 40),
    "Paludi-PV": (-20, 0),
}


def wasserstand_mittelwert(bewirtschaftung):
    w_min, w_max = WASSERSTAND_BEREICHE.get(bewirtschaftung, (-20, 0))
    return int(round((w_min + w_max) / 2))


def render_wasserstand_pegel_skala(bewirtschaftung, w_min, w_max):
    skala_min = -100
    skala_max = 50
    gesamt_spanne = skala_max - skala_min

    null_linie_top = ((skala_max - 0) / gesamt_spanne) * 100.0
    bereich_top = ((skala_max - w_max) / gesamt_spanne) * 100.0
    bereich_height = max(2.5, ((w_max - w_min) / gesamt_spanne) * 100.0)

    ticks_teile = []
    for val in range(40, -101, -10):
        top_pct = ((skala_max - val) / gesamt_spanne) * 100.0
        ist_null = val == 0
        farbe = "#2563eb" if (val > 0 or ist_null) else "#dc2626"
        schrift = "700" if ist_null else "600"
        label_txt = "0 cm (Flur)" if ist_null else f"{val:+d} cm"
        y_shift = "0%" if val == -100 else ("-100%" if val == 50 else "-50%")
        ticks_teile.append(
            f'<div style="position:absolute; top:{top_pct:.2f}%; left:0; right:0; transform:translateY({y_shift}); display:flex; align-items:center;">'
            f'<div style="width:12px; height:2px; background:{farbe};"></div>'
            f'<span style="margin-left:6px; font-size:0.76rem; font-weight:{schrift}; color:{farbe}; white-space:nowrap;">{label_txt}</span>'
            f'</div>'
        )
    ticks_html = "".join(ticks_teile)

    html = (
        f'<div style="border:1.5px solid #93c5fd; border-radius:12px; padding:14px 18px; margin:10px 0 14px 0; background:rgba(59,130,246,0.06);">'
        f'<div style="font-weight:700; font-size:0.98rem; margin-bottom:2px;">'
        f'💧 Zulässiger Wasserstand für „{bewirtschaftung}“: {w_min:+d} cm bis {w_max:+d} cm'
        f'</div>'
        f'<div style="font-size:0.84rem; opacity:0.85; margin-bottom:10px;">'
        f'Wasserstand relativ zur Geländeoberkante (0 cm).'
        f'</div>'
        f'<div style="flex:1; height:230px; position:relative; border:1px solid rgba(128,128,128,0.4); border-radius:8px; overflow:hidden; max-width:520px;">'
        f'<div style="position:absolute; top:{null_linie_top:.2f}%; bottom:0; left:0; right:0; background:rgba(56,189,248,0.16);"></div>'
        f'<div style="position:absolute; top:{bereich_top:.2f}%; height:{bereich_height:.2f}%; left:0; right:0; background:rgba(37,99,235,0.30); border-top:2px solid #2563eb; border-bottom:2px solid #2563eb; display:flex; align-items:center; justify-content:flex-end; padding-right:10px;">'
        f'<span style="background:#1d4ed8; color:#ffffff; font-size:0.78rem; font-weight:700; padding:2px 8px; border-radius:999px;">'
        f'{w_min:+d} bis {w_max:+d} cm'
        f'</span>'
        f'</div>'
        f'<div style="position:absolute; top:{null_linie_top:.2f}%; left:0; right:0; border-top:2px dashed #dc2626; z-index:2;"></div>'
        f'<div style="position:absolute; top:0; bottom:0; left:8px; right:0; z-index:3;">{ticks_html}</div>'
        f'</div></div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def bewirtschaftung_optionen_fuer_moortyp(moor_typ):
    alle = [
        "Nasswiese",
        "Tierhaltung",
        "Seggen",
        "Torfmoos",
        "Paludi-PV",
        "Rohrglanzgras",
        "Schwarzerle",
        "Schilf",
        "Rohrkolben",
    ]
    if moor_typ == "Niedermoor":
        alle = [b for b in alle if b != "Torfmoos"]
    return alle


def berechne_wasserstand_co2_faktor(wasserstand_cm):
    if wasserstand_cm <= -90:
        return 0.05
    if wasserstand_cm < -10:
        return max(0.05, min(1.0, (wasserstand_cm + 95.0) / 85.0))
    if wasserstand_cm <= 0:
        return 1.00
    if wasserstand_cm <= 10:
        return 0.96
    return 0.92


PALUDIKULTUR_BEWIRTSCHAFTUNGEN = {"Torfmoos", "Schilf", "Rohrkolben", "Rohrglanzgras", "Seggen", "Schwarzerle"}


def berechne_foerderung_wiedervernaesste_boeden(
    flaechen_groesse: float,
    bundesland: str,
    wasserstand_cm: int,
    bewirtschaftung: str,
    vorher_nutzung: str = "Grünland",
    verwertung: str | None = None,
    tier_art: str | None = None,
    tier_mit_vns: bool = True,
    umtrieb_art: str | None = None,
):
    if flaechen_groesse <= 0:
        return {
            "saeule1_basis": 0.0,
            "saeule1_umverteilung": 0.0,
            "saeule1_oeko_tiere": 0.0,
            "saeule1_gesamt": 0.0,
            "saeule2_moor_programm": 0.0,
            "saeule2_ausgleich": 0.0,
            "saeule2_gesamt": 0.0,
            "foerderung_gesamt": 0.0,
            "foerderung_pro_ha": 0.0,
            "details": [],
        }

    details = []
    ist_wiedervernaesst = wasserstand_cm >= -50 and bewirtschaftung != "Konventionelles Grünland / Acker"
    ist_paludikultur = (bewirtschaftung in PALUDIKULTUR_BEWIRTSCHAFTUNGEN) or (
        bewirtschaftung == "Paludi-PV" and verwertung == "Torfmoos"
    )

    flaechen_faktor_s1 = 0.85 if bewirtschaftung == "Paludi-PV" else 1.0
    foerder_ha_s1 = flaechen_groesse * flaechen_faktor_s1

    basis_satz = 147.38
    s1_basis = foerder_ha_s1 * basis_satz
    details.append(f"Säule 1 – Einkommensgrundstützung ({basis_satz:.2f} €/ha): {s1_basis:,.2f} €/a")

    ha_stufe1 = min(foerder_ha_s1, 40.0)
    ha_stufe2 = max(0.0, min(foerder_ha_s1 - 40.0, 20.0))
    s1_umverteilung = ha_stufe1 * 65.31 + ha_stufe2 * 39.19
    details.append(f"Säule 1 – Umverteilungsprämie: {s1_umverteilung:,.2f} €/a")

    s1_oeko_tiere = 0.0
    ist_tierhaltung = (
        bewirtschaftung == "Tierhaltung"
        or (bewirtschaftung == "Nasswiese" and verwertung == "Tierhaltung")
        or (bewirtschaftung == "Paludi-PV" and verwertung == "Tierhaltung")
    )

    if bewirtschaftung == "Konventionelles Grünland / Acker":
        if wasserstand_cm >= -70:
            s1_oeko_tiere = foerder_ha_s1 * 60.0
            details.append(f"Säule 1 – ÖR 2 Vielfältige Kulturen: {s1_oeko_tiere:,.2f} €/a")
    elif ist_tierhaltung:
        oer4 = foerder_ha_s1 * 100.0
        s1_oeko_tiere += oer4
        details.append(f"Säule 1 – ÖR 4 Extensivierung: {oer4:,.2f} €/a")
        if tier_art in ["Wasserbüffel", "Robustrinder"]:
            tiere_anzahl = foerder_ha_s1 * 0.7
            if tiere_anzahl >= 3.0:
                mutterkuh = tiere_anzahl * 85.22
                s1_oeko_tiere += mutterkuh
                details.append(f"Säule 1 – Mutterkuhprämie: {mutterkuh:,.2f} €/a")
    elif bewirtschaftung == "Schwarzerle":
        gehoelz_anteil = 0.40 if umtrieb_art == "Kurzumtrieb" else 0.35
        oer3 = foerder_ha_s1 * gehoelz_anteil * 600.0
        s1_oeko_tiere += oer3
        details.append(f"Säule 1 – ÖR 3 Agroforst: {oer3:,.2f} €/a")
    elif bewirtschaftung in ["Nasswiese", "Seggen"]:
        if wasserstand_cm >= -80:
            oer5 = foerder_ha_s1 * 210.0
            s1_oeko_tiere += oer5
            details.append(f"Säule 1 – ÖR 5 Artenreiches Grünland: {oer5:,.2f} €/a")
    elif bewirtschaftung in ["Rohrglanzgras", "Schilf", "Rohrkolben", "Torfmoos", "Paludi-PV"]:
        oer7 = foerder_ha_s1 * 40.0
        s1_oeko_tiere += oer7
        details.append(f"Säule 1 – ÖR 7 Moor-Gebietskulisse: {oer7:,.2f} €/a")

    s1_gesamt = s1_basis + s1_umverteilung + s1_oeko_tiere

    if wasserstand_cm >= -10:
        stufe = "sehr_hoch"
    elif wasserstand_cm >= -30:
        stufe = "hoch"
    elif wasserstand_cm >= -50:
        stufe = "mittel"
    else:
        stufe = "niedrig"

    if bundesland == "Bayern":
        if wasserstand_cm >= -10 and ist_paludikultur:
            moor_satz_ha = 2200.0
            prog_bezeichnung = "Bayern: Moorbauernprogramm – Paludikultur (2.200,00 €/ha)"
        elif wasserstand_cm >= -10:
            moor_satz_ha = 1450.0 if vorher_nutzung == "Grünland" else 1650.0
            prog_bezeichnung = "Bayern: Moorbauernprogramm / VNP (≥ -10 cm)"
        elif stufe == "hoch":
            moor_satz_ha = 1450.0
            prog_bezeichnung = "Bayern: Moorbauernprogramm / VNP (-30 bis -10 cm)"
        elif stufe == "mittel":
            moor_satz_ha = 900.0 if bewirtschaftung == "Nasswiese" else 820.0
            prog_bezeichnung = "Bayern: Wiedervernässtes Grünland (-50 bis -30 cm)"
        else:
            moor_satz_ha = 420.0
            prog_bezeichnung = "Bayern: KULAP Extensive Bewirtschaftung (< -50 cm)"
    elif bundesland == "Mecklenburg-Vorpommern":
        if wasserstand_cm >= -10 and ist_paludikultur:
            moor_satz_ha = 650.0
            prog_bezeichnung = "MV: Paludikultur- & Moorschutzrichtlinie"
        elif stufe in ["sehr_hoch", "hoch"]:
            moor_satz_ha = 450.0
            prog_bezeichnung = "MV: Moorschonende Stauhaltung"
        elif stufe == "mittel":
            moor_satz_ha = 320.0
            prog_bezeichnung = "MV: AUKM Moorgrünland"
        else:
            moor_satz_ha = 210.0
            prog_bezeichnung = "MV: AUKM Extensive Bewirtschaftung"
    elif bundesland == "Niedersachsen":
        if wasserstand_cm >= -10 and ist_paludikultur:
            moor_satz_ha = 780.0
            prog_bezeichnung = "Niedersachsen: Moor- & Paludikulturförderung"
        elif wasserstand_cm >= -10:
            moor_satz_ha = 620.0
            prog_bezeichnung = "Niedersachsen: AUKM Wiedervernässtes Moorgrünland"
        elif stufe == "hoch":
            moor_satz_ha = 560.0
            prog_bezeichnung = "Niedersachsen: AUKM Stauhaltung"
        elif stufe == "mittel":
            moor_satz_ha = 390.0
            prog_bezeichnung = "Niedersachsen: AUKM Feuchtgrünland"
        else:
            moor_satz_ha = 260.0
            prog_bezeichnung = "Niedersachsen: AUKM Extensive Bewirtschaftung"
    else:
        if wasserstand_cm >= -10 and ist_paludikultur:
            moor_satz_ha = 720.0
            prog_bezeichnung = "Schleswig-Holstein: VNS / Moorschutz Paludikultur"
        elif wasserstand_cm >= -10:
            moor_satz_ha = 580.0
            prog_bezeichnung = "Schleswig-Holstein: VNS / Moorschutz Stauziel"
        elif stufe == "hoch":
            moor_satz_ha = 520.0
            prog_bezeichnung = "Schleswig-Holstein: VNS / Moorschutz"
        elif stufe == "mittel":
            moor_satz_ha = 360.0
            prog_bezeichnung = "Schleswig-Holstein: VNS Feuchtgrünland"
        else:
            moor_satz_ha = 240.0
            prog_bezeichnung = "Schleswig-Holstein: VNS Extensive Bewirtschaftung"

    if ist_tierhaltung and not tier_mit_vns:
        moor_satz_ha *= 0.65
        prog_bezeichnung += " (ohne VNS-Aufschlag)"
    elif bewirtschaftung == "Torfmoos":
        moor_satz_ha *= 1.10
        prog_bezeichnung += " (Sphagnum +10 %)"

    if ist_wiedervernaesst and vorher_nutzung == "Ackerland" and bundesland != "Bayern":
        moor_satz_ha += 120.0
        prog_bezeichnung += " + Acker-Bonus (+120 €/ha)"

    s2_moor_programm = foerder_ha_s1 * moor_satz_ha
    s2_ausgleich = foerder_ha_s1 * 65.0
    s2_gesamt = s2_moor_programm + s2_ausgleich

    details.append(f"Säule 2 – {prog_bezeichnung}: {s2_moor_programm:,.2f} €/a")
    details.append(f"Säule 2 – Ausgleichszulage (65,00 €/ha): {s2_ausgleich:,.2f} €/a")

    foerderung_gesamt = s1_gesamt + s2_gesamt
    return {
        "saeule1_basis": s1_basis,
        "saeule1_umverteilung": s1_umverteilung,
        "saeule1_oeko_tiere": s1_oeko_tiere,
        "saeule1_gesamt": s1_gesamt,
        "saeule2_moor_programm": s2_moor_programm,
        "saeule2_ausgleich": s2_ausgleich,
        "saeule2_gesamt": s2_gesamt,
        "foerderung_gesamt": foerderung_gesamt,
        "foerderung_pro_ha": foerderung_gesamt / flaechen_groesse,
        "details": details,
    }


HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR = 0.60
TIERHALTUNG_EINSTIEG_OPTIONEN = ["Wasserbüffel", "Robustrinder", "Wildgatter"]


def tierhaltung_optionen_fuer_moortyp(moor_typ):
    return ["Wasserbüffel", "Robustrinder", "Wildgatter"]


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
    moor_typ="Weiß ich nicht",
):
    ta = tier_art or "Wasserbüffel"
    va = vermarktung_art or "Wasserbüffel"
    hs = haltung_system or "Teilweidesystem"
    pz = produktionsziel or "Fleisch"
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    bereitstellung_ha = 547.50
    if va == "Wildgatter" or ta == "Wildgatter":
        hs = "Vollweidesystem"
        tier_kosten_ha = 1532.50 if pz == "Zucht" else 1862.50
        markterloes_ha = (620.00 if pz == "Zucht" else 950.00) * ertrags_faktor
    elif hs == "Teilweidesystem":
        if ta == "Wasserbüffel":
            tier_kosten_ha = 1551.00 if pz == "Zucht" else 1981.00
            markterloes_ha = (920.00 if pz == "Zucht" else 1450.00) * ertrags_faktor
        else:
            tier_kosten_ha = 1466.00 if pz == "Zucht" else 1871.00
            markterloes_ha = (820.00 if pz == "Zucht" else 1320.00) * ertrags_faktor
    else:
        if ta == "Wasserbüffel":
            tier_kosten_ha = 1128.00 if pz == "Zucht" else 1507.00
            markterloes_ha = (790.00 if pz == "Zucht" else 1250.00) * ertrags_faktor
        else:
            tier_kosten_ha = 1078.00 if pz == "Zucht" else 1437.00
            markterloes_ha = (710.00 if pz == "Zucht" else 1146.50) * ertrags_faktor

    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = bereitstellung_ha + tier_kosten_ha + kauf_annuitaet_pro_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + markterloes_ha) - kosten_pro_ha) * flaechen_groesse
    return {
        "bereitstellung": bereitstellung_ha,
        "tier_kosten": tier_kosten_ha,
        "erloes_ha": markterloes_ha,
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
    erlaubte_einstiege=None,
    moor_typ="Weiß ich nicht",
):
    basis_optionen = erlaubte_einstiege if erlaubte_einstiege is not None else TIERHALTUNG_EINSTIEG_OPTIONEN
    einstieg_liste = [einstieg_art] if einstieg_art is not None else basis_optionen
    vns_liste = [mit_vertragsnaturschutz] if mit_vertragsnaturschutz is not None else [True, False]
    pz_liste = [produktionsziel] if produktionsziel is not None else ["Fleisch", "Zucht"]
    bester_netto = None
    for ea in einstieg_liste:
        ta_kandidaten = ["Wildgatter"] if ea == "Wildgatter" else ([tier_art] if tier_art in ["Wasserbüffel", "Robustrinder"] else [ea])
        hs_erlaubt = tierhaltung_haltungssysteme_fuer(ea)
        hs_liste = [haltung_system] if (haltung_system is not None and haltung_system in hs_erlaubt) else hs_erlaubt
        for ta in ta_kandidaten:
            for hs in hs_liste:
                for pz in pz_liste:
                    for vns in vns_liste:
                        netto = berechne_tierhaltung_kosten_und_erloes(
                            flaechen_groesse, bisherige_ertraege_pro_ha, ta, ea, hs, pz, kaufkosten_gesamt, vns, moor_typ=moor_typ
                        )["netto_gesamt"]
                        if bester_netto is None or netto > bester_netto:
                            bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


def render_tierhaltung_auswahl(prefix, flaeche, ertrag, kaufkosten, moor_typ="Weiß ich nicht", aktiv=True):
    erlaubte_einstiege = tierhaltung_optionen_fuer_moortyp(moor_typ)
    beste_einstieg, _ = beste_option_ermitteln(
        erlaubte_einstiege,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten, einstieg_art=opt, erlaubte_einstiege=erlaubte_einstiege, moor_typ=moor_typ
        ),
    )
    einstieg_val = opt_selectbox(
        "Tierart bzw. Nutzungsform wählen:",
        erlaubte_einstiege,
        key=f"{prefix}_einstieg_art_{moor_typ}",
        aktiv=aktiv,
        beste_opt=beste_einstieg,
    )
    tier_val = einstieg_val
    beste_vns_wahl, _ = beste_option_ermitteln(
        ["Ja", "Nein"],
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten, einstieg_art=einstieg_val, tier_art=tier_val, mit_vertragsnaturschutz=(opt == "Ja"),
            erlaubte_einstiege=erlaubte_einstiege, moor_typ=moor_typ
        ),
    )
    vns_wahl_str = best_radio(
        "Vertragsnaturschutz (Säule 2 Aufschlag) mit einbeziehen?",
        ["Ja", "Nein"],
        key=f"{prefix}_mit_vns_{moor_typ}",
        aktiv=aktiv,
        beste_opt=beste_vns_wahl,
    )
    mit_vns_val = vns_wahl_str == "Ja"

    hs_opts = tierhaltung_haltungssysteme_fuer(einstieg_val)
    beste_hs, _ = beste_option_ermitteln(
        hs_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten, einstieg_art=einstieg_val, tier_art=tier_val, haltung_system=opt,
            mit_vertragsnaturschutz=mit_vns_val, erlaubte_einstiege=erlaubte_einstiege, moor_typ=moor_typ
        ),
    )
    hs_val = opt_selectbox(
        "Welches Weide- bzw. Haltungssystem soll eingesetzt werden?",
        hs_opts,
        key=f"{prefix}_haltung_{einstieg_val}_{moor_typ}",
        aktiv=aktiv,
        beste_opt=beste_hs,
    )
    pz_opts = ["Fleisch", "Zucht"]
    beste_pz, _ = beste_option_ermitteln(
        pz_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten, einstieg_art=einstieg_val, tier_art=tier_val, haltung_system=hs_val,
            produktionsziel=opt, mit_vertragsnaturschutz=mit_vns_val, erlaubte_einstiege=erlaubte_einstiege, moor_typ=moor_typ
        ),
    )
    pz_val = best_radio(
        "Welches Produktionsziel verfolgen Sie?",
        pz_opts,
        key=f"{prefix}_produktionsziel_{moor_typ}",
        aktiv=aktiv,
        beste_opt=beste_pz,
    )
    vns_label = " + Vertragsnaturschutz" if mit_vns_val else ""
    return {
        "einstieg_art": einstieg_val,
        "tier_art": tier_val,
        "mit_vertragsnaturschutz": mit_vns_val,
        "haltung_system": hs_val,
        "produktionsziel": pz_val,
        "folge": f"{tier_val}{vns_label} – {hs_val} – {pz_val}",
    }


def berechne_schwarzerle_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, umtrieb_art, verwertung, kaufkosten_gesamt, moor_typ="Weiß ich nicht"):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    etab_ha = 35.38 if etablierungs_art == "Natürliche Sukzession" else 75.77
    eingriff_ha = 21.00
    ernte_ha = 120.00
    laufend_ha = 45.00
    if umtrieb_art == "Kurzumtrieb":
        erloes_ha = 280.00 * ertrags_faktor
    elif verwertung == "Mit Stammholz":
        erloes_ha = 232.00 * ertrags_faktor
    else:
        erloes_ha = 190.00 * ertrags_faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = etab_ha + eingriff_ha + ernte_ha + laufend_ha + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_pro_ha) * flaechen_groesse
    return {"etablierung": etab_ha, "eingriff": eingriff_ha, "ernte": ernte_ha, "laufend": laufend_ha, "erloes_ha": erloes_ha, "netto_gesamt": netto_gesamt}


def max_netto_fuer_schwarzerle_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=None, umtrieb_art=None, verwertung=None, moor_typ="Weiß ich nicht"):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    umtrieb_liste = [umtrieb_art] if umtrieb_art is not None else ["Langumtrieb", "Kurzumtrieb"]
    bester_netto = None
    for ea in etab_liste:
        for ua in umtrieb_liste:
            verw_liste = [verwertung] if verwertung is not None else (["Industrie-/Brennholz"] if ua == "Kurzumtrieb" else ["Mit Stammholz", "Nur Brenn-/Industrieholz"])
            for v in verw_liste:
                netto = berechne_schwarzerle_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, ea, ua, v, kaufkosten_gesamt, moor_typ=moor_typ)["netto_gesamt"]
                if bester_netto is None or netto > bester_netto:
                    bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


def rohrglanzgras_ernteformen_fuer_mahd(mahd):
    opts = ["Häckselgut", "Rundballen", "Quaderballen", "Bunde", "Loses Langgut"]
    if mahd != "Sommermahd":
        opts.extend(["Pelletierte Form (mobile Pelletierungsmaschine)", "Brikettierte Form (mobile Brikettierungsmaschine)"])
    return opts


def rohrglanzgras_pfade_fuer(etab_art, mahd, ernteform):
    if ernteform == "Häckselgut":
        return [("Energetische Verwertung", "Biogasproduktion", None), ("Bau- und Werkstoffe", "Faserplatten und Biokunststoffe", None), ("Gartenbau und Landwirtschaft", "Torf- und Kompostersatz", None)]
    if ernteform in ["Rundballen", "Quaderballen", "Bunde"]:
        return [("Pferdeheu", None, None), ("Raufutter", None, None), ("Einstreu", None, None), ("Bau- & Dämmstoffe", "Plattenwerkstoffe", None)]
    if ernteform == "Loses Langgut":
        return [("Direkte Nutzung", "Raufutter", None), ("Direkte Nutzung", "Mulchmaterial", None)]
    return [("Tiereinstreu", "Tiereinstreu", None), ("Torfersatz in Kultursubstraten", "Torfersatz in Kultursubstraten", None)]


def berechne_rohrglanzgras_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, mahd_zeitpunkt, ernteform_biomasse, verwertung, folge_auswahl, ballen_winter_option, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ="Weiß ich nicht"):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    etab_ha = 35.0 if etablierungs_art == "Erstetablierung" else 0.0
    laufend_ha = 60.0
    ernte_ha = 310.0 if ernteform_biomasse == "Häckselgut" else 350.0
    transport_ha = (transport_km * 4.5 if transport_bekannt == "Ja" else 45.0) * ertrags_faktor
    lager_ha = (90.0 if lagerung_geplant == "Ja" else 0.0) * ertrags_faktor
    basis_erloes = 1650.0 if mahd_zeitpunkt == "Sommermahd" else 980.0
    if folge_auswahl in ["Pferdeheu", "Tiereinstreu"]:
        basis_erloes = 1765.0 if mahd_zeitpunkt == "Sommermahd" else 1120.0
    erloes_ha = basis_erloes * ertrags_faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - (etab_ha + laufend_ha + ernte_ha + transport_ha + lager_ha + kauf_ann_ha)) * flaechen_groesse
    return {"etablierung": etab_ha, "laufend": laufend_ha, "ernte": ernte_ha, "endprodukt": 0.0, "transport": transport_ha, "lager": lager_ha, "erloes_ha": erloes_ha, "netto_gesamt": netto_gesamt}


def max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=None, mahd=None, ernteform=None, verwertung=None, folge=None, ballen_winter=None, moor_typ="Weiß ich nicht"):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    mahd_liste = [mahd] if mahd is not None else ["Sommermahd", "Wintermahd"]
    bester = None
    for ea in etab_liste:
        for m in mahd_liste:
            ef_liste = [ernteform] if ernteform is not None else rohrglanzgras_ernteformen_fuer_mahd(m)
            for ef in ef_liste:
                for v, f, bw in rohrglanzgras_pfade_fuer(ea, m, ef):
                    if verwertung is not None and v != verwertung:
                        continue
                    if folge is not None and f != folge:
                        continue
                    netto = berechne_rohrglanzgras_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, ea, m, ef, v, f, bw, "Nein", 20.0, "Nein", None, kaufkosten_gesamt, moor_typ=moor_typ)["netto_gesamt"]
                    if bester is None or netto > bester:
                        bester = netto
    return bester if bester is not None else 0.0


def schilf_ernteformen_fuer_mahd(mahd):
    return rohrglanzgras_ernteformen_fuer_mahd(mahd)


def schilf_pfade_fuer(mahd, ernteform):
    if mahd == "Wintermahd":
        return [("Dachreed", "Sortierung zu Dachreetbunden", None), ("Dämmen", "Dämmplatten", None), ("Thermische Verwertung", "Verbrennung", None)]
    return [("Dämmen", "Dämmplatten", None), ("Kultursubstrate", None, None)]


def berechne_schilf_netto_pro_ha(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, etablierungs_detail, mahd_zeitpunkt, ernteform_biomasse, verwertung, folge_auswahl, ballen_winter_option, erntetechnik, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ="Weiß ich nicht"):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    etab_ha = 378.50 if etablierungs_art == "Erstetablierung" else 224.00
    laufend_ha = 693.75
    ernte_ha = 410.00
    transport_ha = (transport_km * 4.0 if transport_bekannt == "Ja" else 40.0) * ertrags_faktor
    lager_ha = (85.0 if lagerung_geplant == "Ja" else 0.0) * ertrags_faktor
    erloes_ha = (4704.00 if verwertung == "Dachreed" else (4410.00 if verwertung == "Dämmplatten" else 1250.00)) * ertrags_faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    return ((bisherige_ertraege_pro_ha + erloes_ha) - (etab_ha + laufend_ha + ernte_ha + transport_ha + lager_ha + kauf_ann_ha)) * flaechen_groesse


def max_netto_fuer_schilf_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=None, etab_detail=None, mahd=None, ernteform=None, verwertung=None, folge=None, ballen_winter=None, moor_typ="Weiß ich nicht"):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    mahd_liste = [mahd] if mahd is not None else ["Sommermahd", "Wintermahd"]
    bester = None
    for ea in etab_liste:
        for m in mahd_liste:
            ef_liste = [ernteform] if ernteform is not None else schilf_ernteformen_fuer_mahd(m)
            for ef in ef_liste:
                for v, f, bw in schilf_pfade_fuer(m, ef):
                    if verwertung is not None and v != verwertung:
                        continue
                    if folge is not None and f != folge:
                        continue
                    netto = berechne_schilf_netto_pro_ha(flaechen_groesse, bisherige_ertraege_pro_ha, ea, etab_detail, m, ef, v, f, bw, None, "Nein", 20.0, "Nein", None, kaufkosten_gesamt, moor_typ=moor_typ)
                    if bester is None or netto > bester:
                        bester = netto
    return bester if bester is not None else 0.0


def berechne_rohrkolben_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, mahd_zeitpunkt, ernteform_biomasse, verwertung, folge_auswahl, ballen_winter_option, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ="Weiß ich nicht"):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    etab_ha = 65.0 if etablierungs_art == "Erstetablierung" else 0.0
    laufend_ha = 70.0
    ernte_ha = 320.0
    transport_ha = (transport_km * 4.2 if transport_bekannt == "Ja" else 42.0) * ertrags_faktor
    lager_ha = (95.0 if lagerung_geplant == "Ja" else 0.0) * ertrags_faktor
    erloes_ha = (1850.0 if mahd_zeitpunkt == "Sommermahd" else 1150.0) * ertrags_faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - (etab_ha + laufend_ha + ernte_ha + transport_ha + lager_ha + kauf_ann_ha)) * flaechen_groesse
    return {"etablierung": etab_ha, "laufend": laufend_ha, "ernte": ernte_ha, "endprodukt": 0.0, "transport": transport_ha, "lager": lager_ha, "erloes_ha": erloes_ha, "netto_gesamt": netto_gesamt}


def max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=None, mahd=None, ernteform=None, verwertung=None, folge=None, ballen_winter=None, moor_typ="Weiß ich nicht"):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    mahd_liste = [mahd] if mahd is not None else ["Sommermahd", "Wintermahd"]
    bester = None
    for ea in etab_liste:
        for m in mahd_liste:
            ef_liste = [ernteform] if ernteform is not None else rohrglanzgras_ernteformen_fuer_mahd(m)
            for ef in ef_liste:
                for v, f, bw in rohrglanzgras_pfade_fuer(ea, m, ef):
                    if verwertung is not None and v != verwertung:
                        continue
                    if folge is not None and f != folge:
                        continue
                    netto = berechne_rohrkolben_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, ea, m, ef, v, f, bw, "Nein", 20.0, "Nein", None, kaufkosten_gesamt, moor_typ=moor_typ)["netto_gesamt"]
                    if bester is None or netto > bester:
                        bester = netto
    return bester if bester is not None else 0.0


SEGGEN_ETAB_KOSTEN = {"Natürliche Sukzession": 85.0, "Saat": 165.0, "Anpflanzung": 365.0}
SEGGEN_ETAB_FAKTOR = {"Anpflanzung": 1.0, "Saat": 0.92, "Natürliche Sukzession": 0.78}
SEGGEN_VERWERTUNG_BASIS = {
    "Gepresste Ballen (Feldrand -> Verbrennung / Industrie)": (691.00, 1250.00, "ballen"),
    "Stroh-Ersatz / Einstreu (gehächselt / Ballen)": (729.25, 1320.00, "ballen"),
    "Einweggeschirr / Formfaser (inkl. Presswerk)": (3139.00, 4743.00, "ballen"),
    "Bio- / Aktivkohle (Pyrolyse, ~2,07 t Kohle/ha)": (1609.00, 2450.00, "kohle"),
    "Bioraffinerie / Plattformchemikalien (Biokunststoffe)": (2108.00, 3200.00, "pellets"),
}
SEGGEN_TRANSPORT_MATRIZEN = {
    "haeck_gross": {5.0: 83.39, 10.0: 111.69, 20.0: 167.53, 30.0: 224.15, 50.0: 336.60},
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


def berechne_seggen_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etab_art, folge, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lager_art, kaufkosten_gesamt, moor_typ="Weiß ich nicht"):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    ea = etab_art if etab_art in SEGGEN_ETAB_KOSTEN else "Natürliche Sukzession"
    faktor = SEGGEN_ETAB_FAKTOR[ea] * ertrags_faktor
    etab_kost = SEGGEN_ETAB_KOSTEN[ea]
    k_prod, e_basis, grp = SEGGEN_VERWERTUNG_BASIS.get(folge, (710.00, 1200.00, "ballen"))
    t_basis = 0.0
    if transport_gewuenscht == "Ja":
        t_map = SEGGEN_TRANSPORT_MATRIZEN.get(grp, SEGGEN_TRANSPORT_MATRIZEN["ballen"])
        t_basis = t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0) if transport_bekannt == "Ja" else ((t_map[20.0] + t_map[30.0]) / 2.0)
    l_basis = seggen_lager_kosten_basis(grp, lager_art) if lagerung_geplant == "Ja" else 0.0
    erloes_ha = e_basis * faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = etab_kost + k_prod + t_basis * faktor + l_basis * faktor + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_bauer_ha) * flaechen_groesse
    return {"kosten_bauer_ha": kosten_bauer_ha, "erloes_ha": erloes_ha, "netto_gesamt": netto_gesamt, "gruppe": grp}


def max_netto_fuer_seggen_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=None, folge=None, moor_typ="Weiß ich nicht"):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Saat", "Anpflanzung"]
    folge_liste = [folge] if folge is not None else list(SEGGEN_VERWERTUNG_BASIS.keys())
    bester = None
    for ea in etab_liste:
        for f in folge_liste:
            netto = berechne_seggen_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, ea, f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt, moor_typ=moor_typ)["netto_gesamt"]
            if bester is None or netto > bester:
                bester = netto
    return bester if bester is not None else 0.0


TORFMOOS_STANDORTE = {
    "Abgetrocknetes Moor": {"etab_ha": 9000.0, "weisstorf_erloes": 925.00, "orchidee_erloes": 4125.00, "saatgut_erloes": 30000.0, "verband_kosten_20j": 3482.75, "verband_erloes": 9000.00, "absorp_kosten_20j": 2282.75, "absorp_erloes": 4500.00, "substrat_kosten_20j": 1702.00, "substrat_erloes": 4050.00},
    "Ehemaliges Moorgrasland": {"etab_ha": 5000.0, "weisstorf_erloes": 809.38, "orchidee_erloes": 3300.00, "saatgut_erloes": 26250.0, "verband_kosten_20j": 3282.75, "verband_erloes": 9500.00, "absorp_kosten_20j": 2082.75, "absorp_erloes": 4750.00, "substrat_kosten_20j": 1502.00, "substrat_erloes": 4275.00},
    "Schwimmende Matten ohne Vorbehandlung": {"etab_ha": 12000.0, "weisstorf_erloes": 1156.25, "orchidee_erloes": 5775.00, "saatgut_erloes": 37500.0, "verband_kosten_20j": 3632.75, "verband_erloes": 10000.00, "absorp_kosten_20j": 2432.75, "absorp_erloes": 5000.00, "substrat_kosten_20j": 1852.00, "substrat_erloes": 4500.00},
    "Vorbehandelte Sphagnum-Matten": {"etab_ha": 15000.0, "weisstorf_erloes": 925.00, "orchidee_erloes": 4455.00, "saatgut_erloes": 30000.0, "verband_kosten_20j": 3782.75, "verband_erloes": 10800.00, "absorp_kosten_20j": 2582.75, "absorp_erloes": 5400.00, "substrat_kosten_20j": 2002.00, "substrat_erloes": 4860.00},
}


def berechne_torfmoos_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, standort, verwertung, mit_sonnentau, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lager_art, kaufkosten_gesamt):
    st_info = TORFMOOS_STANDORTE.get(standort, TORFMOOS_STANDORTE["Abgetrocknetes Moor"])
    ernte_transport_basis = 2775.0
    if verwertung == "Kultursubstrate herstellen (Weißtorf)":
        erloes_basis, kosten_basis = st_info["weisstorf_erloes"], st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Kultursubstrate herstellen (Orchideenzucht)":
        erloes_basis, kosten_basis = st_info["orchidee_erloes"], st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Saatgut ernten":
        erloes_basis, kosten_basis = st_info["saatgut_erloes"], st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Verbands- & Hygieneartikel":
        erloes_basis, kosten_basis = st_info["verband_erloes"], st_info["verband_kosten_20j"]
    elif verwertung == "Absorptionsmittel & Wasserfilter":
        erloes_basis, kosten_basis = st_info["absorp_erloes"], st_info["absorp_kosten_20j"]
    else:
        erloes_basis, kosten_basis = st_info["substrat_erloes"], st_info["substrat_kosten_20j"]

    if mit_sonnentau == "Ja":
        kosten_basis += 650.0 + 650.0 + 3675.0
        erloes_basis += 15750.0
    t_zusatz = (transport_km * 5.0 if transport_bekannt == "Ja" else 120.0) if transport_gewuenscht == "Ja" else 0.0
    l_zusatz = (42.50 if lager_art == "Miete / BigBag auf befestigtem Platz (8,50 €/t TM)" else 0.0) if lagerung_geplant == "Ja" else 0.0
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = kosten_basis + t_zusatz + l_zusatz + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_basis) - kosten_bauer_ha) * flaechen_groesse
    return {"kosten_bauer_ha": kosten_bauer_ha, "erloes_ha": erloes_basis, "netto_gesamt": netto_gesamt}


def max_netto_fuer_torfmoos_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, standort=None, verwertung=None, mit_sonnentau=None):
    st_liste = [standort] if standort is not None else list(TORFMOOS_STANDORTE.keys())
    v_liste = [verwertung] if verwertung is not None else [
        "Kultursubstrate herstellen (Weißtorf)", "Kultursubstrate herstellen (Orchideenzucht)", "Saatgut ernten",
        "Verbands- & Hygieneartikel", "Absorptionsmittel & Wasserfilter", "Gartenbau-Substrat",
    ]
    s_liste = [mit_sonnentau] if mit_sonnentau is not None else ["Nein", "Ja"]
    bester = None
    for st_item in st_liste:
        for v_item in v_liste:
            for s_item in s_liste:
                netto = berechne_torfmoos_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, st_item, v_item, s_item, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt)["netto_gesamt"]
                if bester is None or netto > bester:
                    bester = netto
    return bester if bester is not None else 0.0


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
        ("Raufutter", None, 470.00, 670.00),
        ("Heu", None, 475.00, 575.00),
        ("Silage", None, 560.00, 425.00),
        ("Einstreu", None, 535.00, 450.00),
    ],
    "Stoffliche und industrielle Verwertung": [
        ("Papier- und Kartonherstellung", None, 450.00, 1245.00),
        ("Dämm- und Baustoffe", None, 945.00, 1100.00),
    ],
    "Energetische Verwertung": [
        ("Biogasproduktion", None, 590.00, 400.00),
        ("Brennstoff-Pellets / Briketts", None, 765.80, 725.00),
        ("Direkte Verbrennung", "Häckselgut", 660.00, 280.00),
        ("Direkte Verbrennung", "Ballen", 660.00, 280.00),
    ],
}


def berechne_nasswiese_biomasse_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, verwertung, folge, unter_folge, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ="Weiß ich nicht"):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    k_basis, e_basis = 550.0, 750.0
    for e in NASSWIESE_PFADE.get(verwertung, []):
        if len(e) == 4 and e[0] == folge and e[1] == unter_folge:
            k_basis, e_basis = e[2], e[3]
            break
        if len(e) == 4 and e[0] == folge and e[1] is None:
            k_basis, e_basis = e[2], e[3]
            break
    e_basis *= ertrags_faktor
    t_kost = ((transport_km * 3.0 if transport_bekannt == "Ja" else 50.0) if transport_gewuenscht == "Ja" else 0.0) * ertrags_faktor
    l_kost = (75.0 if lagerung_geplant == "Ja" else 0.0) * ertrags_faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = k_basis + t_kost + l_kost + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + e_basis) - kosten_bauer_ha) * flaechen_groesse
    return {"kosten_bauer_ha": kosten_bauer_ha, "erloes_ha": e_basis, "netto_gesamt": netto_gesamt}


def max_netto_fuer_nasswiese_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, verwertung=None, folge=None, moor_typ="Weiß ich nicht"):
    kat_liste = [verwertung] if verwertung is not None else ["Tierhaltung", "Landwirtschaftliche Nutzung", "Stoffliche und industrielle Verwertung", "Energetische Verwertung"]
    bester = None
    for kat in kat_liste:
        if kat == "Tierhaltung":
            netto = max_netto_fuer_tierhaltung_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, moor_typ=moor_typ)
            if bester is None or netto > bester:
                bester = netto
        else:
            for e in NASSWIESE_PFADE.get(kat, []):
                if folge is not None and e[0] != folge:
                    continue
                netto = berechne_nasswiese_biomasse_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, kat, e[0], e[1], "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt, moor_typ=moor_typ)["netto_gesamt"]
                if bester is None or netto > bester:
                    bester = netto
    return bester if bester is not None else 0.0


def max_netto_fuer_bewirtschaftung(bew, flaeche, ertrag, kaufkosten, moor_typ="Weiß ich nicht"):
    if bew == "Tierhaltung":
        return max_netto_fuer_tierhaltung_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Schwarzerle":
        return max_netto_fuer_schwarzerle_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Rohrglanzgras":
        return max_netto_fuer_rohrglanzgras_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Schilf":
        return max_netto_fuer_schilf_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Rohrkolben":
        return max_netto_fuer_rohrkolben_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Seggen":
        return max_netto_fuer_seggen_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Torfmoos":
        return max_netto_fuer_torfmoos_teilbaum(flaeche, ertrag, kaufkosten)
    if bew == "Nasswiese":
        return max_netto_fuer_nasswiese_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Paludi-PV":
        return max(
            max_netto_fuer_torfmoos_teilbaum(flaeche, ertrag, kaufkosten) if moor_typ != "Niedermoor" else -1e9,
            max_netto_fuer_tierhaltung_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ),
        ) - flaeche * 33000.0
    return 0.0


tab1, tab2, tab3 = st.tabs(["🌱 Moor-Berechnung", "⚡ BECCS-Berechnung", "📊 Vergleich & Volkswirtschaft"])

with tab1:
    st.header("Moor-Wiedervernässung & Paludikultur")
    render_stepper(st.session_state.moor_step)

    flaechen_groesse = st.session_state.get("moor_flaeche_val", 10.0)
    bundesland = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    moor_typ = st.session_state.get("moor_typ_val", "Hochmoor")
    besitz_status = st.session_state.get("moor_besitz_val", "Bereits im Besitz")
    vorher_nutzung = st.session_state.get("moor_vorher_val", "Grünland")
    bisherige_ertraege_pro_ha = 0.0
    kaufkosten_gesamt = st.session_state.get("moor_kaufkosten_val", 0.0)
    co2_schadenskosten_satz = st.session_state.get("moor_co2_schaden_val", 990.0)

    bew_optionen_aktuell = bewirtschaftung_optionen_fuer_moortyp(moor_typ)
    bewirtschaftung = st.session_state.get("moor_bewirtschaftung_val", bew_optionen_aktuell[0])
    if bewirtschaftung not in bew_optionen_aktuell:
        bewirtschaftung = bew_optionen_aktuell[0]

    wasserstand_cm = st.session_state.get("moor_wasserstand_val", wasserstand_mittelwert(bewirtschaftung))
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

    w_min_akt, w_max_akt = WASSERSTAND_BEREICHE.get(bewirtschaftung, (-20, 0))

    if st.session_state.moor_step >= 1:
        info_teile = [
            f"**Bundesland:** {bundesland}",
            f"**Fläche:** {flaechen_groesse:.1f} ha",
            f"**Moortyp:** {moor_typ}",
            f"**Status:** {besitz_status}",
            f"**Vorher:** {vorher_nutzung}",
        ]
        if st.session_state.moor_step == 2:
            info_teile.append(f"**Bewirtschaftung:** {bewirtschaftung}")
            info_teile.append(f"**Wasserstandsspanne:** {w_min_akt:+d} bis {w_max_akt:+d} cm")
        st.info("📌 **Aktuelle Auswahl:** " + "  |  ".join(info_teile))

    if st.session_state.moor_step == 0:
        render_gruenen_stern_hinweis("Beste wirtschaftliche Option", True)
        col_f0, col_b0 = st.columns([2, 1])
        with col_b0:
            render_hover_bild("moor_start", "Moorlandschaft im Wandel", "Wiedervernässung & CO₂-Minderung")
        with col_f0:
            st.subheader("Schritt 1 von 3: Startmaske – Fläche & Ausgangslage")
            bundesland_optionen = ["Schleswig-Holstein", "Bayern", "Niedersachsen", "Mecklenburg-Vorpommern"]
            bundesland_input = st.selectbox(
                "In welchem Bundesland liegt das Moor?",
                bundesland_optionen,
                index=bundesland_optionen.index(bundesland) if bundesland in bundesland_optionen else 0,
                key="input_bundesland",
            )
            flaeche_input = st.number_input("Wie viel Hektar (ha) möchten Sie wiedervernässen?", min_value=0.1, value=float(flaechen_groesse), step=0.1, key="input_flaeche")
            moor_typ_input = st.selectbox("Um welchen Moortyp handelt es sich?", ["Hochmoor", "Niedermoor", "Weiß ich nicht"], index=["Hochmoor", "Niedermoor", "Weiß ich nicht"].index(moor_typ), key="input_moortyp")
            besitz_input = best_radio(
                "Besitzen Sie die Fläche bereits oder müssen Sie sie kaufen?",
                ["Bereits im Besitz", "Muss gekauft werden"],
                key="input_besitz",
                aktiv=True,
                beste_opt="Bereits im Besitz",
                index=["Bereits im Besitz", "Muss gekauft werden"].index(besitz_status),
            )
            kaufpreis_bundesland_map = {"Schleswig-Holstein": 26875.0, "Bayern": 60864.0, "Niedersachsen": 33497.0, "Mecklenburg-Vorpommern": 21822.0}
            kaufkosten_tmp = 0.0
            if besitz_input == "Muss gekauft werden":
                preis_bekannt = best_radio("Kennen Sie den Kaufpreis für das Grundstück?", ["Ja", "Nein"], key="input_preis_bekannt", aktiv=False)
                if preis_bekannt == "Ja":
                    kaufpreis_pro_ha = st.number_input("Kaufpreis (€/ha):", min_value=0.0, value=float(kaufpreis_bundesland_map[bundesland_input]), step=500.0, key="input_kaufpreis_ha")
                    kaufkosten_tmp = kaufpreis_pro_ha * flaeche_input
                else:
                    kaufkosten_tmp = kaufpreis_bundesland_map[bundesland_input] * flaeche_input
            vorher_input = st.selectbox("Was war die Fläche vorher?", ["Ackerland", "Grünland"], index=["Ackerland", "Grünland"].index(vorher_nutzung), key="input_vorher")
            co2_schaden_input = st.number_input("Eingesparte CO₂-Folgekosten (€ / t CO₂, UBA-Methodenkonvention 4.0):", min_value=0.0, value=float(co2_schadenskosten_satz), step=10.0, key="input_co2_schaden")

        st.markdown("---")
        if st.button("Weiter →", type="primary", key="btn_weiter_0"):
            st.session_state.moor_bundesland_val = bundesland_input
            st.session_state.moor_flaeche_val = flaeche_input
            st.session_state.moor_typ_val = moor_typ_input
            st.session_state.moor_besitz_val = besitz_input
            st.session_state.moor_kaufkosten_val = kaufkosten_tmp
            st.session_state.moor_vorher_val = vorher_input
            st.session_state.moor_co2_schaden_val = co2_schaden_input
            erlaubte_bew_neu = bewirtschaftung_optionen_fuer_moortyp(moor_typ_input)
            if st.session_state.get("moor_bewirtschaftung_val") not in erlaubte_bew_neu:
                st.session_state.moor_bewirtschaftung_val = erlaubte_bew_neu[0]
            go_next()
            st.rerun()

    elif st.session_state.moor_step == 1:
        nav_col1, nav_col2, _ = st.columns([1, 1, 4])
        with nav_col1:
            st.button("← Schritt zurück", on_click=go_back, key="btn_zurueck_1")
        with nav_col2:
            st.button("🏠 Zur Startseite", on_click=go_to_start, key="btn_start_1")
        st.subheader("Schritt 2 von 3: Bewirtschaftung & Wasserstand")

        ertrag_tmp = 0.0
        bew_optionen = bewirtschaftung_optionen_fuer_moortyp(moor_typ)
        aktuelle_bew = bewirtschaftung if bewirtschaftung in bew_optionen else bew_optionen[0]
        beste_bew, _ = beste_option_ermitteln(
            bew_optionen,
            lambda opt: max_netto_fuer_bewirtschaftung(opt, flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, moor_typ=moor_typ),
        )

        col_s1_left, col_s1_right = st.columns([1.45, 1.0])
        with col_s1_left:
            bew_tmp = opt_selectbox(
                "Wie möchten Sie wirtschaften?",
                bew_optionen,
                key=f"input_bewirtschaftung_{moor_typ}",
                aktiv=True,
                beste_opt=beste_bew,
                index=bew_optionen.index(aktuelle_bew),
            )
            w_min_sel, w_max_sel = WASSERSTAND_BEREICHE.get(bew_tmp, (-20, 0))
            wasserstand_tmp = wasserstand_mittelwert(bew_tmp)
            render_wasserstand_pegel_skala(bew_tmp, w_min_sel, w_max_sel)
        with col_s1_right:
            render_hover_bild(bew_tmp, bew_tmp, f"Richtpegel: {w_min_sel:+d} bis {w_max_sel:+d} cm (Moortyp: {moor_typ})")

        etab_tmp = etablierungs_art
        etab_detail_tmp = etablierungs_detail
        torfmoos_standort_tmp = torfmoos_standort
        torfmoos_sonnentau_tmp = torfmoos_sonnentau

        if bew_tmp == "Seggen":
            seggen_etab_opts = ["Natürliche Sukzession", "Saat", "Anpflanzung"]
            beste_seggen_etab, _ = beste_option_ermitteln(
                seggen_etab_opts,
                lambda opt: max_netto_fuer_seggen_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ),
            )
            etab_tmp = best_radio(
                "Wie entsteht / erfolgt die Etablierung der Seggen?",
                seggen_etab_opts,
                key="input_seggen_etab",
                aktiv=True,
                beste_opt=beste_seggen_etab,
                index=seggen_etab_opts.index(etablierungs_art) if etablierungs_art in seggen_etab_opts else 0,
            )
        elif bew_tmp == "Torfmoos":
            torfmoos_etab_opts = ["Ansaat", "Anpflanzung"]
            etab_tmp = best_radio(
                "Wie erfolgt die Etablierung bei Torfmoos? (Spontane Sukzession entfällt)",
                torfmoos_etab_opts,
                key="input_torfmoos_etab",
                aktiv=False,
                index=torfmoos_etab_opts.index(etablierungs_art) if etablierungs_art in torfmoos_etab_opts else 0,
            )
            torfmoos_standort_opts = list(TORFMOOS_STANDORTE.keys())
            beste_tm_st, _ = beste_option_ermitteln(
                torfmoos_standort_opts,
                lambda opt: max_netto_fuer_torfmoos_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, standort=opt),
            )
            torfmoos_standort_tmp = opt_selectbox(
                "Ausgangszustand / Etablierungsverfahren für Torfmoos:",
                torfmoos_standort_opts,
                key="input_torfmoos_standort",
                aktiv=True,
                beste_opt=beste_tm_st,
                index=torfmoos_standort_opts.index(torfmoos_standort) if torfmoos_standort in torfmoos_standort_opts else 0,
            )
            beste_tm_sonne, _ = beste_option_ermitteln(
                ["Nein", "Ja"],
                lambda opt: max_netto_fuer_torfmoos_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, standort=torfmoos_standort_tmp, mit_sonnentau=opt),
            )
            torfmoos_sonnentau_tmp = best_radio(
                "Begleitkultur Sonnentau (Drosera) integrieren?",
                ["Nein", "Ja"],
                key="input_torfmoos_sonnentau",
                aktiv=True,
                beste_opt=beste_tm_sonne,
                index=["Nein", "Ja"].index(torfmoos_sonnentau) if torfmoos_sonnentau in ["Nein", "Ja"] else 0,
            )
        elif bew_tmp in ["Schwarzerle", "Rohrglanzgras", "Schilf", "Rohrkolben"]:
            etab_opts = ["Natürliche Sukzession", "Erstetablierung"]
            beste_etab, _ = beste_option_ermitteln(
                etab_opts,
                lambda opt: (
                    max_netto_fuer_schwarzerle_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                    if bew_tmp == "Schwarzerle"
                    else (
                        max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                        if bew_tmp == "Rohrglanzgras"
                        else (
                            max_netto_fuer_schilf_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                            if bew_tmp == "Schilf"
                            else max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                        )
                    )
                ),
            )
            etab_tmp = best_radio(
                f"Wie entsteht / erfolgt die Etablierung bei {bew_tmp}?",
                etab_opts,
                key=f"input_{bew_tmp.lower()}_etab",
                aktiv=True,
                beste_opt=beste_etab,
                index=etab_opts.index(etablierungs_art) if etablierungs_art in etab_opts else 0,
            )
            if bew_tmp == "Schilf" and etab_tmp == "Erstetablierung":
                det_opts = ["Anpflanzung mit Jungpflanzen", "Ansaat"]
                beste_det, _ = beste_option_ermitteln(
                    det_opts,
                    lambda opt: max_netto_fuer_schilf_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=etab_tmp, etab_detail=opt, moor_typ=moor_typ),
                )
                etab_detail_tmp = opt_selectbox(
                    "Welche Form der Erstetablierung bei Schilf?",
                    det_opts,
                    key="input_schilf_etab_detail",
                    aktiv=True,
                    beste_opt=beste_det,
                )

        st.markdown("---")
        if st.button("Weiter →", type="primary", key="btn_weiter_1"):
            st.session_state.moor_ertrag_val = 0.0
            st.session_state.moor_bewirtschaftung_val = bew_tmp
            st.session_state.moor_wasserstand_val = int(wasserstand_tmp)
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

        render_hover_bild(bewirtschaftung, f"Pfadkonfiguration: {bewirtschaftung}", "Nutzung, Logistik und Ergebnisberechnung")

        if bewirtschaftung == "Tierhaltung":
            verwertung_tmp = "Tierhaltung"
            th_res = render_tierhaltung_auswahl("direkt_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, moor_typ=moor_typ, aktiv=True)
            tier_vermarktung_art_tmp = th_res["einstieg_art"]
            tier_art_tmp = th_res["tier_art"]
            tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
            tier_haltung_tmp = th_res["haltung_system"]
            tier_produktionsziel_tmp = th_res["produktionsziel"]
            folge_tmp = th_res["folge"]

        elif bewirtschaftung == "Schwarzerle":
            verwertung_tmp = "Schwarzerle-Nutzung"
            umtrieb_opts = ["Langumtrieb", "Kurzumtrieb"]
            beste_umt, _ = beste_option_ermitteln(
                umtrieb_opts,
                lambda opt: max_netto_fuer_schwarzerle_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, umtrieb_art=opt, moor_typ=moor_typ),
            )
            umtrieb_val = best_radio("Welcher Umtrieb soll bei der Schwarzerle gewählt werden?", umtrieb_opts, key="sel_umtrieb_schwarzerle", aktiv=True, beste_opt=beste_umt)
            verw_opts = ["Mit Stammholz", "Nur Brenn-/Industrieholz"] if umtrieb_val == "Langumtrieb" else ["Industrie-/Brennholz"]
            beste_verw_se, _ = beste_option_ermitteln(
                verw_opts,
                lambda opt: max_netto_fuer_schwarzerle_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, umtrieb_art=umtrieb_val, verwertung=opt, moor_typ=moor_typ),
            )
            folge_tmp = opt_selectbox("Welche Verwertung der Schwarzerle soll erfolgen?", verw_opts, key="sel_folge_schwarzerle", aktiv=True, beste_opt=beste_verw_se)
            unter_folge_tmp = umtrieb_val

        elif bewirtschaftung in ["Rohrglanzgras", "Schilf", "Rohrkolben"]:
            verwertung_tmp = f"{bewirtschaftung}-Nutzung"
            mahd_opts = ["Sommermahd", "Wintermahd"]

            def _max_mahd(m_opt):
                if bewirtschaftung == "Rohrglanzgras":
                    return max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=m_opt, moor_typ=moor_typ)
                if bewirtschaftung == "Schilf":
                    return max_netto_fuer_schilf_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, etab_detail=etablierungs_detail, mahd=m_opt, moor_typ=moor_typ)
                return max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=m_opt, moor_typ=moor_typ)

            beste_mahd, _ = beste_option_ermitteln(mahd_opts, _max_mahd)
            mahd_val = best_radio(f"Wann erfolgt die Mahd bei {bewirtschaftung}?", mahd_opts, key=f"sel_mahd_{bewirtschaftung.lower()}", aktiv=True, beste_opt=beste_mahd)

            ernte_opts = rohrglanzgras_ernteformen_fuer_mahd(mahd_val) if bewirtschaftung != "Schilf" else schilf_ernteformen_fuer_mahd(mahd_val)

            def _max_ef(ef_opt):
                if bewirtschaftung == "Rohrglanzgras":
                    return max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_opt, moor_typ=moor_typ)
                if bewirtschaftung == "Schilf":
                    return max_netto_fuer_schilf_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, etab_detail=etablierungs_detail, mahd=mahd_val, ernteform=ef_opt, moor_typ=moor_typ)
                return max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_opt, moor_typ=moor_typ)

            beste_ef, _ = beste_option_ermitteln(ernte_opts, _max_ef)
            ef_val = opt_selectbox(f"Welche Ernte- bzw. Aufbereitungsform für {bewirtschaftung}?", ernte_opts, key=f"sel_ef_{bewirtschaftung.lower()}", aktiv=True, beste_opt=beste_ef)

            pfade = rohrglanzgras_pfade_fuer(etablierungs_art, mahd_val, ef_val) if bewirtschaftung != "Schilf" else schilf_pfade_fuer(mahd_val, ef_val)
            pfad_labels = [f"{v} – {f}" if f else f"{v}" for v, f, _ in pfade]

            def _max_pfad_idx(idx_opt):
                v_p, f_p, bw_p = pfade[idx_opt]
                if bewirtschaftung == "Rohrglanzgras":
                    return max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_val, verwertung=v_p, folge=f_p, ballen_winter=bw_p, moor_typ=moor_typ)
                if bewirtschaftung == "Schilf":
                    return max_netto_fuer_schilf_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, etab_detail=etablierungs_detail, mahd=mahd_val, ernteform=ef_val, verwertung=v_p, folge=f_p, ballen_winter=bw_p, moor_typ=moor_typ)
                return max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_val, verwertung=v_p, folge=f_p, ballen_winter=bw_p, moor_typ=moor_typ)

            beste_p_idx, _ = beste_option_ermitteln(list(range(len(pfade))), _max_pfad_idx)
            chosen_p_idx = opt_selectbox(
                "Welcher Verwertungs- bzw. Nutzungspfad soll gewählt werden?",
                list(range(len(pfade))),
                key=f"sel_pfad_{bewirtschaftung.lower()}",
                aktiv=True,
                beste_opt=beste_p_idx,
                format_func=lambda idx: pfad_labels[idx],
                beste_label=pfad_labels[beste_p_idx] if pfade else None,
            )
            v_sel, f_sel, bw_sel = pfade[chosen_p_idx]
            folge_tmp = f"{mahd_val} | {ef_val} | {pfad_labels[chosen_p_idx]}"
            unter_folge_tmp = f"{mahd_val}||{ef_val}||{v_sel}||{f_sel or ''}||{bw_sel or ''}"

            st.markdown("---")
            st.subheader(f"Transport & Lagerung ({bewirtschaftung})")
            transport_gewuenscht_tmp = best_radio("Möchten Sie die Biomasse transportieren?", ["Nein", "Ja"], key=f"{bewirtschaftung.lower()}_t_gew", aktiv=False)
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = best_radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key=f"{bewirtschaftung.lower()}_t_bek", aktiv=False)
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox("Transportentfernung (km):", [2.5, 5.0, 10.0, 20.0, 30.0, 50.0], index=2, format_func=lambda x: f"{x:g} km", key=f"{bewirtschaftung.lower()}_t_km")
            lagerung_geplant_tmp = best_radio("Möchten Sie lagern?", ["Nein", "Ja"], key=f"{bewirtschaftung.lower()}_l_gew", aktiv=False)
            if lagerung_geplant_tmp == "Ja":
                lagerung_art_tmp = st.selectbox("Wo möchten Sie lagern?", ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"], key=f"{bewirtschaftung.lower()}_l_art")

        elif bewirtschaftung == "Seggen":
            verwertung_tmp = "Seggen-Verwertung"
            seggen_verw_opts = list(SEGGEN_VERWERTUNG_BASIS.keys())
            beste_seg_verw, _ = beste_option_ermitteln(
                seggen_verw_opts,
                lambda opt: max_netto_fuer_seggen_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, folge=opt, moor_typ=moor_typ),
            )
            folge_tmp = opt_selectbox("Welche Verwertung / Aufbereitung für Seggen soll erfolgen?", seggen_verw_opts, key=f"sel_folge_seggen_{moor_typ}", aktiv=True, beste_opt=beste_seg_verw)
            grp_s = SEGGEN_VERWERTUNG_BASIS[folge_tmp][2]
            st.markdown("---")
            st.subheader("Transport & Lagerung (Seggen)")
            transport_gewuenscht_tmp = best_radio("Möchten Sie die Seggen-Biomasse transportieren?", ["Nein", "Ja"], key="seggen_transport_gewuenscht", aktiv=False)
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = best_radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key="seggen_transport_bekannt", aktiv=False)
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox("Transportentfernung (km):", [5.0, 10.0, 20.0, 30.0, 50.0], index=2, format_func=lambda x: f"{x:g} km", key="seggen_transport_km")
            lagerung_geplant_tmp = best_radio("Möchten Sie lagern?", ["Nein", "Ja"], key="seggen_lagerung_geplant", aktiv=False)
            if lagerung_geplant_tmp == "Ja":
                lagerung_art_tmp = st.selectbox("Wo möchten Sie lagern?", seggen_lager_optionen_fuer_gruppe(grp_s), key="seggen_lagerung_art")

        elif bewirtschaftung == "Torfmoos":
            torf_opts = [
                "Kultursubstrate herstellen (Weißtorf)", "Kultursubstrate herstellen (Orchideenzucht)", "Saatgut ernten",
                "Verbands- & Hygieneartikel", "Absorptionsmittel & Wasserfilter", "Gartenbau-Substrat",
            ]
            beste_torf_v, _ = beste_option_ermitteln(
                torf_opts,
                lambda opt: max_netto_fuer_torfmoos_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, standort=torfmoos_standort, verwertung=opt, mit_sonnentau=torfmoos_sonnentau),
            )
            verwertung_tmp = opt_selectbox("Was möchten Sie mit Torfmoos tun?", torf_opts, key="sel_verwertung_torfmoos", aktiv=True, beste_opt=beste_torf_v)
            folge_tmp = verwertung_tmp
            st.markdown("---")
            st.subheader("Lieferung / Transport & Lagerung (Torfmoos)")
            transport_gewuenscht_tmp = best_radio("Möchten Sie die Ware liefern / transportieren?", ["Nein", "Ja"], key="torf_transport_gewuenscht", aktiv=False)
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = best_radio("Wissen Sie, wie weit geliefert / transportiert werden soll?", ["Ja", "Nein"], key="torf_transport_bekannt", aktiv=False)
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox("Liefer- / Transportentfernung (km):", [5.0, 10.0, 20.0, 30.0, 50.0], index=2, format_func=lambda x: f"{x:g} km", key="torf_transport_km")
            lagerung_geplant_tmp = best_radio("Möchten Sie lagern?", ["Nein", "Ja"], key="torf_lagerung_geplant", aktiv=False)
            if lagerung_geplant_tmp == "Ja":
                lagerung_art_tmp = st.selectbox("Welche Lagerungsart möchten Sie wählen?", ["Miete / BigBag auf befestigtem Platz (8,50 €/t TM)", "Keine zusätzliche Flächenlagerung"], key="torf_lagerung_art")

        elif bewirtschaftung == "Paludi-PV":
            pv_unternutzung_opts = (["Torfmoos"] if moor_typ != "Niedermoor" else []) + ["Nasswiese", "Tierhaltung", "Ohne Zusatzkultur"]
            verwertung_tmp = st.selectbox("Welche landwirtschaftliche Nutzung unter den PV-Anlagen soll erfolgen?", pv_unternutzung_opts, key=f"sel_pv_unternutzung_{moor_typ}")
            folge_tmp = verwertung_tmp
            if verwertung_tmp == "Tierhaltung":
                th_res = render_tierhaltung_auswahl("pv_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, moor_typ=moor_typ, aktiv=True)
                tier_vermarktung_art_tmp = th_res["einstieg_art"]
                tier_art_tmp = th_res["tier_art"]
                tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
                tier_haltung_tmp = th_res["haltung_system"]
                tier_produktionsziel_tmp = th_res["produktionsziel"]

        elif bewirtschaftung == "Nasswiese":
            nw_kategorien = ["Tierhaltung", "Landwirtschaftliche Nutzung", "Stoffliche und industrielle Verwertung", "Energetische Verwertung"]
            beste_nw_kat, _ = beste_option_ermitteln(
                nw_kategorien,
                lambda opt: max_netto_fuer_nasswiese_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, verwertung=opt, moor_typ=moor_typ),
            )
            verwertung_tmp = opt_selectbox("Welche Nutzung auf der Nasswiese streben Sie an?", nw_kategorien, key=f"sel_verwertung_nasswiese_{moor_typ}", aktiv=True, beste_opt=beste_nw_kat)
            if verwertung_tmp == "Tierhaltung":
                th_res = render_tierhaltung_auswahl("nasswiese_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, moor_typ=moor_typ, aktiv=True)
                tier_vermarktung_art_tmp = th_res["einstieg_art"]
                tier_art_tmp = th_res["tier_art"]
                tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
                tier_haltung_tmp = th_res["haltung_system"]
                tier_produktionsziel_tmp = th_res["produktionsziel"]
                folge_tmp = th_res["folge"]
            else:
                eintraege = NASSWIESE_PFADE.get(verwertung_tmp, [])
                nw_opts = []
                for e in eintraege:
                    if e[0] not in nw_opts:
                        nw_opts.append(e[0])
                beste_nw_opt, _ = beste_option_ermitteln(
                    nw_opts,
                    lambda opt: max_netto_fuer_nasswiese_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, verwertung=verwertung_tmp, folge=opt, moor_typ=moor_typ),
                )
                folge_tmp = opt_selectbox("Welche Nutzung soll erfolgen?", nw_opts, key=f"nasswiese_folge_{verwertung_tmp}_{moor_typ}", aktiv=True, beste_opt=beste_nw_opt)
                if folge_tmp == "Direkte Verbrennung":
                    unter_folge_tmp = best_radio("In welcher Form erfolgt die direkte Verbrennung?", ["Häckselgut", "Ballen"], key="nasswiese_direkt_verbrennung_form", aktiv=True, beste_opt="Häckselgut")

                st.markdown("---")
                st.subheader("Transport & Lagerung (Nasswiese)")
                transport_gewuenscht_tmp = best_radio("Möchten Sie die Biomasse / das Produkt transportieren?", ["Nein", "Ja"], key="nasswiese_transport_gewuenscht", aktiv=False)
                if transport_gewuenscht_tmp == "Ja":
                    transport_bekannt_tmp = best_radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key="nasswiese_transport_bekannt", aktiv=False)
                    if transport_bekannt_tmp == "Ja":
                        transport_km_tmp = st.selectbox("Transportentfernung (km):", [5.0, 10.0, 20.0, 30.0, 50.0], index=2, format_func=lambda x: f"{x:g} km", key="nasswiese_transport_km")
                lagerung_geplant_tmp = best_radio("Möchten Sie lagern?", ["Nein", "Ja"], key="nasswiese_lagerung_geplant", aktiv=False)
                if lagerung_geplant_tmp == "Ja":
                    lagerung_art_tmp = st.selectbox("Wo möchten Sie lagern?", ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"], key="nasswiese_lagerung_art")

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

        st.markdown("---")
        if st.button("Berechnung aktualisieren / Weiter →", type="primary", key="btn_weiter_2"):
            st.session_state.moor_step = 2
            st.rerun()

    moor_basis_co2 = {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 26.0}[moor_typ]
    vorher_aufschlag = 1.15 if vorher_nutzung == "Ackerland" else 1.0
    wasserstand_faktor = berechne_wasserstand_co2_faktor(wasserstand_cm)
    co2_minderung_moor = flaechen_groesse * moor_basis_co2 * vorher_aufschlag * wasserstand_faktor
    kauf_annuitaet_jahr = kaufkosten_gesamt / 50.0

    foerder_daten = berechne_foerderung_wiedervernaesste_boeden(
        flaechen_groesse=flaechen_groesse,
        bundesland=bundesland,
        wasserstand_cm=wasserstand_cm,
        bewirtschaftung=bewirtschaftung,
        vorher_nutzung=vorher_nutzung,
        verwertung=verwertung,
        tier_art=tier_art,
        tier_mit_vns=tier_mit_vns,
        umtrieb_art=unter_folge_auswahl if bewirtschaftung == "Schwarzerle" else None,
    )
    foerderung_gesamt_jahr = foerder_daten["foerderung_gesamt"]

    if (
        bewirtschaftung == "Tierhaltung"
        or (bewirtschaftung == "Nasswiese" and verwertung == "Tierhaltung")
        or (bewirtschaftung == "Paludi-PV" and verwertung == "Tierhaltung")
    ):
        tier_daten = berechne_tierhaltung_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, tier_art, tier_vermarktung_art, tier_haltungssystem, tier_produktionsziel, kaufkosten_gesamt, tier_mit_vns, moor_typ=moor_typ)
        pv_zusatz_kosten = flaechen_groesse * 33000.0 if bewirtschaftung == "Paludi-PV" else 0.0
        pv_zusatz_erloes = flaechen_groesse * 2.50 if bewirtschaftung == "Paludi-PV" else 0.0
        kosten_bauer_jahr = flaechen_groesse * (tier_daten["bereitstellung"] + tier_daten["tier_kosten"]) + kauf_annuitaet_jahr + pv_zusatz_kosten
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + tier_daten["erloes_ha"]) + pv_zusatz_erloes
    elif bewirtschaftung == "Schwarzerle":
        se_d = berechne_schwarzerle_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, unter_folge_auswahl or "Langumtrieb", folge_auswahl or "Mit Stammholz", kaufkosten_gesamt, moor_typ=moor_typ)
        kosten_bauer_jahr = flaechen_groesse * (se_d["etablierung"] + se_d["eingriff"] + se_d["ernte"] + se_d["laufend"]) + kauf_annuitaet_jahr
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + se_d["erloes_ha"])
    elif bewirtschaftung in ["Rohrglanzgras", "Schilf", "Rohrkolben"]:
        parts = (unter_folge_auswahl or "Sommermahd||Häckselgut||Energetische Verwertung||Biogasproduktion||").split("||")
        m_p = parts[0] if len(parts) > 0 and parts[0] else "Sommermahd"
        ef_p = parts[1] if len(parts) > 1 and parts[1] else "Häckselgut"
        v_p = parts[2] if len(parts) > 2 and parts[2] else None
        f_p = parts[3] if len(parts) > 3 and parts[3] else None
        bw_p = parts[4] if len(parts) > 4 and parts[4] else None
        if bewirtschaftung == "Rohrglanzgras":
            rg_d = berechne_rohrglanzgras_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, m_p, ef_p, v_p, f_p, bw_p, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ)
            kosten_bauer_jahr = flaechen_groesse * (rg_d["etablierung"] + rg_d["laufend"] + rg_d["ernte"] + rg_d["transport"] + rg_d["lager"]) + kauf_annuitaet_jahr
            markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + rg_d["erloes_ha"])
        elif bewirtschaftung == "Schilf":
            netto_ohne_gap = berechne_schilf_netto_pro_ha(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, etablierungs_detail, m_p, ef_p, v_p, f_p, bw_p, None, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ)
            markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + 1250.0 * (HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0))
            kosten_bauer_jahr = max(0.0, markterloes_moor_jahr - netto_ohne_gap)
        else:
            rk_d = berechne_rohrkolben_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, m_p, ef_p, v_p, f_p, bw_p, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ)
            kosten_bauer_jahr = flaechen_groesse * (rk_d["etablierung"] + rk_d["laufend"] + rk_d["ernte"] + rk_d["transport"] + rk_d["lager"]) + kauf_annuitaet_jahr
            markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + rk_d["erloes_ha"])
    elif bewirtschaftung == "Seggen":
        s_daten = berechne_seggen_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, folge_auswahl, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ)
        kosten_bauer_jahr = flaechen_groesse * s_daten["kosten_bauer_ha"]
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + s_daten["erloes_ha"])
    elif bewirtschaftung == "Torfmoos":
        t_daten = berechne_torfmoos_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, torfmoos_standort, verwertung or "Kultursubstrate herstellen (Weißtorf)", torfmoos_sonnentau, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt)
        kosten_bauer_jahr = flaechen_groesse * t_daten["kosten_bauer_ha"]
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + t_daten["erloes_ha"])
    elif bewirtschaftung == "Paludi-PV":
        kosten_bauer_jahr = flaechen_groesse * 33000.0 + kauf_annuitaet_jahr
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + 2.50)
    else:
        nw_daten = berechne_nasswiese_biomasse_kosten_und_erloes(flaechen_groesse, bisherige_ertraege_pro_ha, verwertung, folge_auswahl, unter_folge_auswahl, transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ)
        kosten_bauer_jahr = flaechen_groesse * nw_daten["kosten_bauer_ha"]
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + nw_daten["erloes_ha"])

    gesamterloes_bauer_jahr = markterloes_moor_jahr + foerderung_gesamt_jahr
    netto_ertrag_moor = gesamterloes_bauer_jahr - kosten_bauer_jahr
    netto_pro_t_bauer = (netto_ertrag_moor / co2_minderung_moor) if co2_minderung_moor > 0 else 0.0

    kosten_volk_jahr = foerderung_gesamt_jahr
    erloes_volk_jahr = co2_minderung_moor * co2_schadenskosten_satz
    netto_volk_jahr = erloes_volk_jahr - kosten_volk_jahr
    kosten_pro_t_volk = (kosten_volk_jahr / co2_minderung_moor) if co2_minderung_moor > 0 else 0.0

    if st.session_state.moor_step == 2:
        st.markdown("---")
        st.subheader("💶 Förderung wiedervernässter Böden (GAP Säule 1 & Säule 2)")
        f_col1, f_col2, f_col3 = st.columns(3)
        with f_col1:
            st.metric("Förderung Säule 1 (Direktzahlungen)", f"{foerder_daten['saeule1_gesamt']:,.2f} €/Jahr")
        with f_col2:
            st.metric(f"Förderung Säule 2 ({bundesland})", f"{foerder_daten['saeule2_gesamt']:,.2f} €/Jahr")
        with f_col3:
            st.metric("Gesamte Fördergelder", f"{foerderung_gesamt_jahr:,.2f} €/Jahr", delta=f"{foerder_daten['foerderung_pro_ha']:,.2f} €/ha/Jahr")
        with st.expander("Aufschlüsselung der Förderbedingungen nach Wasserstand, Bewirtschaftung & Bundesland"):
            for zeile in foerder_daten["details"]:
                st.write(f"- {zeile}")

        st.markdown("---")
        st.subheader("📊 Gesamtergebnis: Betrieb (Bauer) & Volkswirtschaft")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Eingespartes CO₂ (im Boden gebunden)", f"{co2_minderung_moor:,.1f} t/Jahr")
            st.metric("Gesamterlös Bauer (Markt + Fördergelder)", f"{gesamterloes_bauer_jahr:,.2f} €/Jahr")
            st.metric("Gesamtkosten / Jahr (Bauer)", f"{kosten_bauer_jahr:,.2f} €/Jahr")
            st.metric("Netto-Ertrag Bauer (Erlös inkl. Förderung - Kosten)", f"{netto_ertrag_moor:,.2f} €/Jahr")
            st.metric("Netto-Erlös pro Tonne CO₂ (Bauer)", f"{netto_pro_t_bauer:,.2f} € / t CO₂")
        with col2:
            st.metric("Gesamterlös Volkswirtschaft (CO₂-Schadenskosten)", f"{erloes_volk_jahr:,.2f} €/Jahr")
            st.metric("Gesamtkosten / Jahr (Volkswirtschaft / Fördergelder)", f"{kosten_volk_jahr:,.2f} €/Jahr")
            st.metric("Netto-Ertrag Volkswirtschaft", f"{netto_volk_jahr:,.2f} €/Jahr")
            st.metric("Förderkosten pro Tonne CO₂ (Volkswirtschaft)", f"{kosten_pro_t_volk:,.2f} € / t CO₂")


with tab2:
    st.header("BECCS-Berechnung (Bioenergy with Carbon Capture and Storage)")
    col_b2_left, col_b2_right = st.columns([1.8, 1.0])
    with col_b2_right:
        render_hover_bild("beccs_anlage", "BECCS-Prozesskette", "Biomasse • Abscheidung • Speicherung")
    with col_b2_left:
        biomasse_menge = st.number_input("Biomasse-Einsatz (t Trockenmasse / Jahr)", min_value=0.0, value=10000.0, step=500.0)
        abscheiderate = st.slider("CO₂-Abscheiderate (%)", min_value=50, max_value=99, value=90)
        kosten_pro_t_beccs = st.number_input("Vollkosten BECCS (€ / t CO₂)", min_value=0.0, value=115.0, step=5.0)
        erloes_pro_t_beccs = st.number_input("Erlös / Zertifikate (€ / t CO₂)", min_value=0.0, value=140.0, step=5.0)

    co2_entfernt_beccs = biomasse_menge * 1.65 * (abscheiderate / 100.0)
    kosten_beccs_jahr = co2_entfernt_beccs * kosten_pro_t_beccs
    erloes_beccs_jahr = co2_entfernt_beccs * erloes_pro_t_beccs
    netto_beccs_jahr = erloes_beccs_jahr - kosten_beccs_jahr

    c1, c2, c3 = st.columns(3)
    c1.metric("Entferntes CO₂ / Jahr", f"{co2_entfernt_beccs:,.1f} t")
    c2.metric("Gesamtkosten BECCS / Jahr", f"{kosten_beccs_jahr:,.0f} €")
    c3.metric("Netto-Ertrag BECCS / Jahr", f"{netto_beccs_jahr:,.0f} €")


with tab3:
    st.header("Vergleich Moor-Wiedervernässung vs. BECCS")
    st.write(
        f"**Moor ({bewirtschaftung}):** {co2_minderung_moor:,.1f} t CO₂/Jahr | "
        f"Netto-Ertrag Bauer: {netto_ertrag_moor:,.0f} €/Jahr | "
        f"Netto-Ertrag Volkswirtschaft: {netto_volk_jahr:,.0f} €/Jahr"
    )
    st.write(
        f"**BECCS:** {co2_entfernt_beccs:,.1f} t CO₂/Jahr | "
        f"Netto-Ertrag: {netto_beccs_jahr:,.0f} €/Jahr"
    )
