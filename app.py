import streamlit as st

# 1. Standardwerte vorab setzen, damit nie ein NameError entsteht
beste_km = 0.0
transport_distanz_unbekannt = False
lagerung_aktiv = False
lagerdauer_monate = 0

st.subheader("Torfmoos – Transport und Lagerung")

# 2. Transport separat abfragen (Ja / Nein)
transport_ja_nein = st.radio(
    "Findet ein Transport für das Torfmoos statt?",
    options=["Nein", "Ja"],
    key="torfmoos_transport_jn",
    horizontal=True,
)

if transport_ja_nein == "Ja":
    transport_distanz_unbekannt = st.checkbox(
        "Distanz ist mir nicht bekannt (Standardwert verwenden)",
        value=False,
        key="torfmoos_distanz_unbekannt",
    )

    if transport_distanz_unbekannt:
        # Fallback-/Standardwert bei "Weiß ich nicht" (ggf. an dein Modell anpassen)
        beste_km = 50.0
        st.info(f"Es wird mit einer Standarddistanz von {beste_km:.0f} km gerechnet.")
    else:
        beste_km = st.number_input(
            "Transportdistanz (in km)",
            min_value=0.0,
            step=1.0,
            value=10.0,
            key="torfmoos_distanz_km",
        )
else:
    beste_km = 0.0

# 3. Lagerung separat abfragen (Ja / Nein)
lagerung_ja_nein = st.radio(
    "Findet eine Lagerung für das Torfmoos statt?",
    options=["Nein", "Ja"],
    key="torfmoos_lagerung_jn",
    horizontal=True,
)

if lagerung_ja_nein == "Ja":
    lagerung_aktiv = True
    lagerdauer_monate = st.number_input(
        "Lagerdauer (in Monaten)",
        min_value=1,
        step=1,
        value=3,
        key="torfmoos_lagerdauer",
    )
else:
    lagerung_aktiv = False
    lagerdauer_monate = 0
