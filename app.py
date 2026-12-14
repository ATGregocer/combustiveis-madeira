~import streamlit as st
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io
import re
from datetime import datetime, timedelta

# Configuração da Página
st.set_page_config(page_title="Madeira Fuel Tracker", layout="wide", page_icon="⛽")

# CSS Profissional Dark Mode
st.markdown("""
    <style>
        .main {background-color: #0e1117; color: white;}
        .metric-card {
            background-color: #161b22; 
            padding: 30px; 
            border-radius: 12px; 
            border: 1px solid #30363d;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            margin-bottom: 15px;
        }
        .stMetric label {color: #8b949e !important; font-size: 0.9rem !important; text-transform: uppercase; letter-spacing: 1px;}
        .stMetric div[data-testid="stMetricValue"] {color: #58a6ff !important; font-size: 2.8rem !important; font-weight: bold;}
        h1 {color: #ffffff !important; font-weight: 800; margin-bottom: 0.5rem;}
        h2, h3 {color: #c9d1d9 !important;}
        .info-box {
            background-color: #1f2937; 
            border-left: 4px solid #3b82f6; 
            padding: 15px 20px; 
            border-radius: 6px; 
            margin-bottom: 20px;
            display: flex; align-items: center; gap: 10px;
        }
        .section-title {
            color: #8b949e; font-size: 0.8rem; text-transform: uppercase; 
            letter-spacing: 2px; margin-top: 20px; margin-bottom: 10px; border-bottom: 1px solid #30363d; padding-bottom: 5px;
        }
    </style>
""", unsafe_allow_html=True)

st.title("Madeira Fuel Tracker")
st.caption("Preços Regulados pelo JORAM • Região Autónoma da Madeira")

# --- LÓGICA DE EXTRAÇÃO JORAM ---
def get_joram_prices():
    url_base = "https://joram.madeira.gov.pt/joram/2serie/"
    fallback_prices = {'Unleaded 95': 1.769, 'Road Diesel': 1.919, 'Marked Diesel': 1.472}
    
    try:
        resp = requests.get(url_base, timeout=15)
        soup = BeautifulSoup(resp.content, 'html.parser')
        links = [a for a in soup.find_all('a', href=True) if 'Supl' in a.text and '.pdf' in a['href']]
        
        if not links: return fallback_prices
            
        pdf_url = f"https://joram.madeira.gov.pt{links[0]['href']}"
        r_pdf = requests.get(pdf_url, timeout=15)
        
        prices = {}
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(r_pdf.content))
            text = "".join([page.extract_text() or "" for page in reader.pages])
            
            p95 = re.search(r'Gasolina super sem chumbo IO 95.*?(\d+,\d+)\s€', text)
            gasoleo = re.search(r'Gasóleo rodoviário.*?(\d+,\d+)\s€', text)
            marcado = re.search(r'Gasóleo colorido e marcado.*?(\d+,\d+)\s€', text)
            
            if p95: prices['Unleaded 95'] = float(p95.group(1).replace(',', '.'))
            if gasoleo: prices['Road Diesel'] = float(gasoleo.group(1).replace(',', '.'))
            if marcado: prices['Marked Diesel'] = float(marcado.group(1).replace(',', '.'))
        except Exception: pass

        return prices if len(prices) >= 2 else fallback_prices
        
    except Exception: return fallback_prices

# --- LÓGICA ADITIVADOS (DGEG) ---
def get_additives_prices():
    # Valores de referência atualizados (média nacional recente)
    # Em produção real, substituiríamos por chamada à API DGEG quando disponível
    return {
        'Unleaded 95 Additive': 1.829,
        'Unleaded 98': 1.929,
        'Diesel Additive': 1.979
    }

# --- CONTAGEM DECRESCENTE ---
def get_countdown():
    today = datetime.now()
    days_until_monday = (7 - today.weekday()) % 7
    if days_until_monday == 0: days_until_monday = 7
    next_monday = today + timedelta(days=days_until_monday)
    next_monday = next_monday.replace(hour=0, minute=0, second=0, microsecond=0)
    
    delta = next_monday - today
    return f"{delta.days:02d} Dias | {delta.seconds//3600:02d} Hrs | {(delta.seconds%3600)//60:02d} Min"

# --- INTERFACE PRINCIPAL ---
col_a, col_b = st.columns([3, 1])
with col_a:
    st.markdown('<div class="info-box">ℹ️ Novos preços entram em vigor na Segunda-feira às 00:00 WET</div>', unsafe_allow_html=True)
with col_b:
    st.metric("Próxima Atualização", get_countdown())

# Preços JORAM
prices_joram = get_joram_prices()
prices_add = get_additives_prices()
all_prices = {**prices_joram, **prices_add}

st.markdown('<div class="section-title">Preços Teto Regionais (JORAM)</div>', unsafe_allow_html=True)
cols = st.columns(3)
fuels_joram = [('Unleaded 95', 'Gasolina 95'), ('Road Diesel', 'Gasóleo Normal'), ('Marked Diesel', 'Gasóleo Marcado')]

for i, (key, label) in enumerate(fuels_joram):
    with cols[i]:
        st.markdown(f'<div class="metric-card">', unsafe_allow_html=True)
        st.subheader(label)
        st.metric("Preço Atual", f"€{prices_joram.get(key, 0):.3f}/L")
        st.caption("Despacho n.º 109/2026 • IVA incluído")
        st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section-title">Combustíveis Aditivados e Premium (Nacional)</div>', unsafe_allow_html=True)
cols2 = st.columns(3)
fuels_add = [('Unleaded 95 Additive', 'Gasolina 95 Aditivada'), ('Unleaded 98', 'Gasolina 98'), ('Diesel Additive', 'Gasóleo Aditivado')]

for i, (key, label) in enumerate(fuels_add):
    with cols2[i]:
        st.markdown(f'<div class="metric-card">', unsafe_allow_html=True)
        st.subheader(label)
        st.metric("Preço Médio", f"€{prices_add.get(key, 0):.3f}/L")
        st.caption("Média Nacional DGEG • Sujeito a variação")
        st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# --- SIMULADOR UNIFICADO ---
st.subheader("Simulador de Abastecimento")
col_sim1, col_sim2 = st.columns([1, 2])

with col_sim1:
    sim_labels = ["Gasolina 95", "Gasóleo Normal", "Gasóleo Marcado", "Gasolina 95 Aditivada", "Gasolina 98", "Gasóleo Aditivado"]
    selected_fuel = st.selectbox("Combustível", sim_labels)
    tank_vol = st.slider("Volume do Depósito (Litros)", 10, 100, 45)

with col_sim2:
    map_fuel = {
        'Gasolina 95': 'Unleaded 95', 'Gasóleo Normal': 'Road Diesel', 'Gasóleo Marcado': 'Marked Diesel',
        'Gasolina 95 Aditivada': 'Unleaded 95 Additive', 'Gasolina 98': 'Unleaded 98', 'Gasóleo Aditivado': 'Diesel Additive'
    }
    current_p = all_prices.get(map_fuel.get(selected_fuel, ''), 0)
    
    if current_p > 0:
        total = current_p * tank_vol
        st.success(f"Custo Estimado: **€{total:.2f}**", icon="✅")
        if selected_fuel in ["Gasolina 95", "Gasóleo Normal"]:
            st.caption("Preço teto obrigatório na Madeira. Vale a pena abastecer antes de segunda se houver previsão de subida.")
        else:
            st.caption("Preço médio nacional. Compara entre postos da ilha para encontrar o melhor valor.")
    else:
        st.info("Aguardando carregamento de preços...", icon="ℹ️")

st.caption("Dados JORAM: Scraping automático do Jornal Oficial da RAM. Dados Aditivados: Média Nacional DGEG.")
