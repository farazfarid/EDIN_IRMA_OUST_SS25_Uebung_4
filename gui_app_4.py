import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Rechnungswesen Übung 4", layout="wide")

st.title("📊 Rechnungswesen Übung 4: Erlöskontrolle & Abweichungsanalyse")

# --------------------------------------------------------------------------------
# SIDEBAR / DATACENTER
# --------------------------------------------------------------------------------
st.sidebar.header("Dateneingabe (Plan vs. Ist)")

st.sidebar.markdown("### 1. Marktvolumen")
# Convert Liters to Bottles (0.5L)
# Plan: 175,000 L -> 350,000 Bottles
# Ist: 250,000 L -> 500,000 Bottles
vol_m_plan_liters = st.sidebar.number_input("Marktvolumen Plan (Liter)", 175000)
vol_m_ist_liters = st.sidebar.number_input("Marktvolumen Ist (Liter)", 250000)
bottle_size = 0.5
vol_m_plan = vol_m_plan_liters / bottle_size
vol_m_ist = vol_m_ist_liters / bottle_size

st.sidebar.info(f"Markt Plan: {vol_m_plan:,.0f} Flaschen\nMarkt Ist: {vol_m_ist:,.0f} Flaschen")

st.sidebar.markdown("### 2. Preise (€/Flasche)")
p_m_plan = st.sidebar.number_input("Marktpreis Plan", 0.65)
p_m_ist = st.sidebar.number_input("Marktpreis Ist", 0.70)
p_own_plan = st.sidebar.number_input("Absatzpreis Plan", 0.80)
p_own_ist = st.sidebar.number_input("Absatzpreis Ist", 0.80)

st.sidebar.markdown("### 3. Absatzmenge (Flaschen)")
x_plan = st.sidebar.number_input("Absatz Plan", 20000)
x_ist = st.sidebar.number_input("Absatz Ist", 25000)

# MARKET SHARES
share_plan = x_plan / vol_m_plan if vol_m_plan > 0 else 0
share_ist = x_ist / vol_m_ist if vol_m_ist > 0 else 0

st.sidebar.metric("Marktanteil Plan", f"{share_plan*100:.2f} %")
st.sidebar.metric("Marktanteil Ist", f"{share_ist*100:.2f} %")

# REVENUES
rev_plan = x_plan * p_own_plan
rev_ist = x_ist * p_own_ist
total_variance = rev_ist - rev_plan

st.sidebar.markdown("---")
st.sidebar.metric("Erlös Plan", f"{rev_plan:,.2f} €")
st.sidebar.metric("Erlös Ist", f"{rev_ist:,.2f} €")
st.sidebar.metric("Gesamtabweichung", f"{total_variance:,.2f} €", delta_color="normal")


# --------------------------------------------------------------------------------
# TABS
# --------------------------------------------------------------------------------
tab_a, tab_b, tab_c = st.tabs(["a) Theorie", "b) Differenzierte Analyse", "c) Methodenvergleich"])

# --------------------------------------------------------------------------------
# TAB A: THEORIE
# --------------------------------------------------------------------------------
with tab_a:
    st.header("a) Aussagekraft einfacher Abweichungsanalysen")
    st.markdown("""
    **Frage**: Wieso ist eine Erlösabweichungsanalyse nur auf Basis von Preis- und Mengenabweichungen wenig aussagekräftig?
    
    **Antwort**:
    Eine reine Betrachtung von $\Delta Preis$ und $\Delta Menge$ vernachlässigt die **Ursachen** der Mengenabweichung, die gerade im Erlösbereich extern getrieben sein können:
    *   **Marktvolumenänderung**: Der gesamte Markt wächst oder schrumpft (exogener Faktor, kaum beeinflussbar).
    *   **Marktanteilsänderung**: Das Unternehmen gewinnt oder verliert relativ zur Konkurrenz (endogener Faktor, Maß für Wettbewerbsstärke).
    
    Nur durch die Aufspaltung der Mengenabweichung in diese beiden Komponenten kann beurteilt werden, ob z.B. ein Mehrabsatz auf eigene Leistung (Marktanteilsgewinn) oder nur auf einen allgemeinen Boom ("Mitnahmeeffekt") zurückzuführen ist.
    """)

# --------------------------------------------------------------------------------
# TAB B: DIFFERENTIATED ANALYSIS
# --------------------------------------------------------------------------------
with tab_b:
    st.header("b) Differenziert-kumulative Abweichungsanalyse")
    
    st.markdown("### 1. Berechnungsgrundlagen")
    # Calculation Logic
    # 1. Price Variance (Endogenous)
    dev_price_pure = (p_own_ist - p_own_plan) * x_plan
    
    # 2. Volume Variance components
    x_ref = vol_m_ist * share_plan
    
    # Market Volume Variance (Exogenous)
    dev_vol_market_qty = (x_ref - x_plan)
    dev_vol_market_val = dev_vol_market_qty * p_own_plan
    
    # Market Share Variance (Endogenous)
    dev_vol_share_qty = (x_ist - x_ref)
    dev_vol_share_val = dev_vol_share_qty * p_own_plan
    
    # 3. Mixed Variance (2. Order)
    dev_mixed = (p_own_ist - p_own_plan) * (x_ist - x_plan)
    
    # Display Results first
    col_1, col_2 = st.columns(2)
    with col_1:
        st.markdown("**Ergebnisse:**")
        st.write(f"Preisabweichung (Rein): {dev_price_pure:,.2f} €")
        st.write(f"Marktvolumenabweichung (Exogen): {dev_vol_market_val:,.2f} €")
        st.write(f"Marktanteilsabweichung (Endogen): {dev_vol_share_val:,.2f} €")
        st.write(f"Abweichung 2. Grades (Misch): {dev_mixed:,.2f} €")
        
        sum_check = dev_price_pure + dev_vol_market_val + dev_vol_share_val + dev_mixed
        st.success(f"Summe der Abweichungen: {sum_check:,.2f} € (={total_variance:,.2f} €)")
        
    with col_2:
        st.info("Hinweis: Da der Preis unverändert blieb (0,80 €), sind alle preisbezogenen Abweichungen 0 €.")

    st.markdown("---")
    st.markdown("### 2. Detaillierte Herleitung & Formeln")
    
    with st.expander("Rechenschritte anzeigen (Differenziert)", expanded=True):
        st.markdown(r"""
        **Schritt 1: Referenzmenge ($x_{ref}$) bestimmen**
        Wie viel hätten wir abgesetzt, wenn wir unseren Marktanteil am neuen Marktvolumen gehalten hätten?
        $$
        x_{ref} = V_{Ist} \cdot s_{Plan}
        $$
        $$
        x_{ref} = 500.000 \, \text{Fl.} \cdot 5,71\% (= \frac{20.000}{350.000}) = \mathbf{28.571,43 \, \text{Stück}}
        $$
        *(Hinweis: Das Marktvolumen wurde von Litern in 0,5l Flaschen umgerechnet: 250.000 L = 500.000 Flaschen)*
        
        **Schritt 2: Teilabweichungen berechnen**
        
        **A) Marktvolumenabweichung (Exogen):**
        Wirkung des Marktwachstums auf den Umsatz (bei konst. Preis & Anteil).
        $$
        \Delta E_{Vol} = (x_{ref} - x_{Plan}) \cdot p_{Plan}
        $$
        $$
        \Delta E_{Vol} = (28.571,43 - 20.000) \cdot 0,80 \, € = \mathbf{6.857,14 \, €}
        $$
        
        **B) Marktanteilsabweichung (Endogen):**
        Wirkung der Marktanteilsänderung (Verlust) auf den Umsatz.
        $$
        \Delta E_{Anteil} = (x_{Ist} - x_{ref}) \cdot p_{Plan}
        $$
        $$
        \Delta E_{Anteil} = (25.000 - 28.571,43) \cdot 0,80 \, € = \mathbf{-2.857,14 \, €}
        $$
        
        **C) Reine Preisabweichung (Endogen):**
        $$
        \Delta E_{Preis} = (p_{Ist} - p_{Plan}) \cdot x_{Plan}
        $$
        $$
        \Delta E_{Preis} = (0,80 - 0,80) \cdot 20.000 = \mathbf{0,00 \, €}
        $$
        
        **D) Mischabweichung (Abw. 2. Grades):**
        Interaktion aus Preis- und Mengenänderung.
        $$
        \Delta E_{Mix} = (p_{Ist} - p_{Plan}) \cdot (x_{Ist} - x_{Plan})
        $$
        $$
        \Delta E_{Mix} = (0,80 - 0,80) \cdot (25.000 - 20.000) = \mathbf{0,00 \, €}
        $$
        """)

    st.markdown("### 3. Interpretation")
    st.markdown(f"""
    *   **Marktvolumen (+{dev_vol_market_val:,.2f} €)**: Der Gesamtmarkt ist extrem gewachsen (Boom). Dies ist ein externer Effekt ("Geschenk des Marktes"), den das Unternehmen nicht direkt beeinflusst hat.
    *   **Marktanteil ({dev_vol_share_val:,.2f} €)**: Das Unternehmen ist langsamer gewachsen als der Markt. Man hat Marktanteile verloren. Dies ist eine **negative Leistung** des Unternehmens (z.B. Marketing war nicht effektiv genug).
    *   **Fazit**: Der positive Gesamteffekt (+5.000 €) verdeckt die Tatsache, dass man eigentlich Marktanteile verloren hat. Ohne den Marktboom wäre der Umsatz gesunken.
    """)

# --------------------------------------------------------------------------------
# TAB C: METHODS
# --------------------------------------------------------------------------------
with tab_c:
    st.header("c) Methodenvergleich")
    
    st.markdown("Vergleich der Ergebnisse bei unterschiedlichen Berechnungsmethoden.")
    
    # Calculation Logic (Same as before)
    delta_p = p_own_ist - p_own_plan
    avg_p = (p_own_ist + p_own_plan) / 2
    
    # 1. Differenziert
    # 2. Kumulativ (Exogen First)
    res_2_exo = (x_ref - x_plan) * p_own_plan
    res_2_endo = (x_ist - x_ref) * p_own_plan
    res_2_price = (p_own_ist - p_own_plan) * x_ist # Absorbs mixed
    res_2_mixed = 0 
    
    # 3. Symmetrisch
    res_3_exo = (x_ref - x_plan) * avg_p
    res_3_endo = (x_ist - x_ref) * avg_p
    res_3_price = (p_own_ist - p_own_plan) * (x_ist + x_plan) / 2
    res_3_mixed = 0
    
    # 4. Alternativ (Kumulativ Endogen First? Or Price First?)
    # Assuming "Alternative" here typically means calculating "Endogen" on Plan Base and "Exogen" on top?
    # Or changing order of Vol/Price?
    # Let's stick to Price First cumulative.
    res_4_price = (p_own_ist - p_own_plan) * x_plan
    res_4_exo = (x_ref - x_plan) * p_own_ist
    res_4_endo = (x_ist - x_ref) * p_own_ist
    res_4_mixed = 0
    
    # Table
    comp_data = {
        "Methode": ["Differenziert-Kumulativ", "Kumulativ (Exogen -> Endogen -> Preis)", "Symmetrisch", "Alternativ (Preis -> Exogen -> Endogen)"],
        "Marktvolumen (Exogen)": [dev_vol_market_val, res_2_exo, res_3_exo, res_4_exo],
        "Marktanteil (Endogen)": [dev_vol_share_val, res_2_endo, res_3_endo, res_4_endo],
        "Preis": [dev_price_pure, res_2_price, res_3_price, res_4_price],
        "Mischabweichung": [dev_mixed, res_2_mixed, res_3_mixed, res_4_mixed]
    }
    df_comp = pd.DataFrame(comp_data)
    st.dataframe(df_comp.style.format("{:,.2f} €", subset=["Marktvolumen (Exogen)", "Marktanteil (Endogen)", "Preis", "Mischabweichung"]))
    
    st.markdown("### Detaillierte Formeln der Methoden")
    
    with st.expander("Details anzeigen"):
        st.markdown(r"""
        **1. Differenziert-Kumulativ (Referenzmethode aus b):**
        *   Trennt reine Teilabweichungen und weist den Rest als "Mischabweichung" aus.
        *   Preis: $(p_I - p_P) \cdot x_P$
        *   Menge: $(x_I - x_P) \cdot p_P$ 
            *   Marktvolumen: $(x_{ref} - x_P) \cdot p_P$
            *   Marktanteil: $(x_I - x_{ref}) \cdot p_P$
        
        **2. Kumulativ (Reihenfolge: Exogen $\to$ Endogen $\to$ Preis):**
        *   Die Mischabweichungen werden sukzessive dem nächsten Faktor zugeschlagen.
        *   Schritt 1 (Exogen): $(x_{ref} - x_P) \cdot p_P$
        *   Schritt 2 (Endogen): $(x_I - x_{ref}) \cdot p_P$ (Hier ändert sich nichts ggü. Differenziert, da $p_P$ Basis)
        *   Schritt 3 (Preis): $(p_I - p_P) \cdot x_I$ (Nimmt die Mengenänderung mit auf)
        
        **3. Symmetrisch:**
        *   Verteilt Mischabweichungen gleichmäßig (50/50).
        *   Nutzt Durchschnittswerte: $\bar{p} = \frac{p_P + p_I}{2}$
        *   Exogen: $(x_{ref} - x_P) \cdot \bar{p}$
        *   Endogen: $(x_I - x_{ref}) \cdot \bar{p}$
        *   Preis: $(p_I - p_P) \cdot \frac{x_P + x_I}{2}$
        
        **4. Alternativ (Preis $\to$ Exogen $\to$ Endogen):**
        *   Preis zuerst (Basis Planmenge): $(p_I - p_P) \cdot x_P$
        *   Menge danach (bewertet zu Ist-Preisen):
            *   Exogen: $(x_{ref} - x_P) \cdot p_I$
            *   Endogen: $(x_I - x_{ref}) \cdot p_I$

        **Beobachtung:**
        Da in diesem Fall $p_{Plan} = p_{Ist} = 0,80 €$ ist, fallen alle Mischterme $(p_I - p_P) \cdot \Delta x$ weg. Deshalb liefern alle Methoden **identische Ergebnisse**.
        """)
