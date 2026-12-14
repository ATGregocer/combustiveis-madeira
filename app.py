import streamlit as st
import json
import os
from datetime import datetime, timedelta

# Configuração da Página
st.set_page_config(page_title="Madeira Fuel Tracker", layout="wide", page_icon="⛽")

# CSS Premium para replicar o design da referência
st.markdown("""
    <style>
        /* Fundo e Tipografia Base */
        .main {background-color: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif;}
        [data-testid="stAppViewContainer"] {background-color: #0f172a;}
        
        /* Cards Estilo Referência */
        .fuel-card {
            background: linear-gradient(145deg, #1e293b, #0f172a);
            border: 1px solid #334155;
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
            transition: transform 0.2s;
        }
        .fuel-card:hover {transform: translateY(-2px); border-color: #3b82f6;}
        
        /* Títulos e Labels */
        .card-label {color: #94a3b8; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 8px;}
        .card-price {color: #ffffff; font-size: 2.5rem; font-weight: 800; line-height: 1.1; margin: 10px 0;}
        .card-unit {color: #64748b; font-size: 1rem; font-weight: 500;}
        .card-footer {color: #475569; font-size: 0.7rem; margin-top: 12px; border-top: 1px solid #1e293b; padding-top: 8px;}
        
        /* Header e Info Boxes */
        .header-box {
            background-color: #1e293b; border-left: 4px solid #3b82f6; 
            padding: 16px 24px; border-radius: 8px; margin-bottom: 30px;
            display: flex; justify-content: space-between; align-items: center;
        }
        .countdown-badge {
            background-color: #0ea5e9; color: white; padding: 6px 16px; 
            border-radius: 20px; font-weight: 700; font-size: 0.9rem;
        }
        
        /* Simulador Estilizado */
        .simulator-box {
            background-color: #1e293b; border-radius: 16px; padding: 30px;
            border: 1px solid #334155;
        }
        .result-highlight {
            background-color: #059669; color: white; padding: 12px 24px; 
            border-radius: 8px; font-size: 1.2rem; font-weight: 700; text-align: center;
        }
        
        /* Overrides Streamlit Defaults */
        .stSelectbox label, .stSlider label {color: #cbd5e1 !important; font-size: 0.9rem !important;}
        div[data-baseweb="select"] > div {background-color: #334155 !important; border-radius: 8px !important;}
        div[data-baseweb="slider"] > div {background-color: #334155 !important;}
    </style>
""", unsafe_allow_html=True)

# --- LÓGICA DE DADOS ---
def get_joram_prices():
    fallback = {'Unleaded 95': 1.769, 'Road Diesel': 1.919, 'Marked Diesel': 1.472}
    try:
        if os.path.exists('prices.json'):
            with open('prices.json', 'r') as f: return json.load(f)
    except Exception: pass
    return fallback

def get_additives_prices():
    return {'Unleaded 95 Additive': 1.829, 'Unleaded 98': 1.929, 'Diesel Additive': 1.979}

def get_countdown():
    today = datetime.now()
    days = (7 - today.weekday()) % 7 or 7
    next_mon = today + timedelta(days=days)
    delta = next_mon.replace(hour=0, minute=0, second=0, microsecond=0) - today
    return f"{delta.days:02d}d {delta.seconds//3600:02d}h {(delta.seconds%3600)//60:02d}m"

# --- INTERFACE PREMIUM ---
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.markdown('<div class="header-box"><div><h1 style="margin:0; font-size:1.8rem;">Madeira Fuel Tracker</h1><p style="margin:4px 0 0; color:#94a3b8; font-size:0.85rem;">Preços Regulados pelo JORAM • Região Autónoma da Madeira</p></div></div>', unsafe_allow_html=True)
with col_h2:
    st.markdown(f'<div class="header-box" style="justify-content:center;"><span class="countdown-badge">⏱ {get_countdown()}</span></div>', unsafe_allow_html=True)

prices_joram = get_joram_prices()
prices_add = get_additives_prices()

# Renderização Manual dos Cards (Substituindo st.metric)
st.markdown('<div style="color:#64748b; font-size:0.8rem; text-transform:uppercase; letter-spacing:2px; margin-bottom:15px;">Preços Teto Regionais (JORAM)</div>', unsafe_allow_html=True)
cols = st.columns(3)
fuels_joram = [('Unleaded 95', 'Gasolina 95'), ('Road Diesel', 'Gasóleo Normal'), ('Marked Diesel', 'Gasóleo Marcado')]

for i, (key, label) in enumerate(fuels_joram):
    with cols[i]:
        price = prices_joram.get(key, 0)
        st.markdown(f"""
            <div class="fuel-card">
                <div class="card-label">{label}</div>
                <div class="card-price">€{price:.3f}<span class="card-unit">/L</span></div>
                <div class="card-footer">Despacho n.º 109/2026 • IVA incluído</div>
            </div>
        """, unsafe_allow_html=True)

st.markdown('<div style="color:#64748b; font-size:0.8rem; text-transform:uppercase; letter-spacing:2px; margin:30px 0 15px;">Combustíveis Aditivados e Premium</div>', unsafe_allow_html=True)
cols2 = st.columns(3)
fuels_add = [('Unleaded 95 Additive', 'Gasolina 95 Aditivada'), ('Unleaded 98', 'Gasolina 98'), ('Diesel Additive', 'Gasóleo Aditivado')]

for i, (key, label) in enumerate(fuels_add):
    with cols2[i]:
        price = prices_add.get(key, 0)
        st.markdown(f"""
            <div class="fuel-card">
                <div class="card-label">{label}</div>
                <div class="card-price">€{price:.3f}<span class="card-unit">/L</span></div>
                <div class="card-footer">Média Nacional DGEG • Sujeito a variação</div>
            </div>
        """, unsafe_allow_html=True)

# Simulador Premium
st.markdown('<div class="simulator-box">', unsafe_allow_html=True)
col_s1, col_s2 = st.columns([1, 2])
with col_s1:
    sim_labels = ["Gasolina 95", "Gasóleo Normal", "Gasóleo Marcado", "Gasolina 95 Aditivada", "Gasolina 98", "Gasóleo Aditivado"]
    selected_fuel = st.selectbox("Combustível", sim_labels)
    tank_vol = st.slider("Volume do Depósito (Litros)", 10, 100, 45)

with col_s2:
    map_fuel = {'Gasolina 95': 'Unleaded 95', 'Gasóleo Normal': 'Road Diesel', 'Gasóleo Marcado': 'Marked Diesel',
                'Gasolina 95 Aditivada': 'Unleaded 95 Additive', 'Gasolina 98': 'Unleaded 98', 'Gasóleo Aditivado': 'Diesel Additive'}
    current_p = {**prices_joram, **prices_add}.get(map_fuel.get(selected_fuel, ''), 0)
    
    if current_p > 0:
        total = current_p * tank_vol
        st.markdown(f'<div class="result-highlight">Custo Estimado: €{total:.2f}</div>', unsafe_allow_html=True)
        st.caption("Compara com a semana anterior para decidir se abasteces hoje ou esperas.", unsafe_allow_html=True)
    else:
        st.info("Aguardando carregamento de preços...", icon="ℹ️")
st.markdown('</div>', unsafe_allow_html=True)

st.caption("Dados JORAM: Atualizados automaticamente via GitHub Actions. Dados Aditivados: Média Nacional DGEG.")
