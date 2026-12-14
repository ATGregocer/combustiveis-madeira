import streamlit as st
import requests
from bs4 import BeautifulSoup
import pdfplumber
import io
import re
import pandas as pd
from datetime import datetime, timedelta

# Configuração da Página
st.set_page_config(page_title="Madeira Fuel Tracker", layout="wide", page_icon="⛽")

# CSS para estilo escuro profissional
st.markdown("""
    <style>
        .main {background-color: #0e1117; color: white;}
        .metric-card {
            background-color: #161b22; 
            padding: 25px; 
            border-radius: 12px; 
            border: 1px solid #30363d;
            text-align: center;
        }
        .stMetric label {color: #8b949e !important; font-size: 1rem !important;}
        .stMetric div[data-testid="stMetricValue"] {color: #58a6ff !important; font-size: 2.5rem !important;}
        h1 {color: #ffffff !important; font-weight: 700;}
        h2, h3 {color: #c9d1d9 !important;}
        .info-box {
            background-color: #1f2937; 
            border-left: 4px solid #3b82f6; 
            padding: 15px; 
            border-radius: 6px; 
            margin-bottom: 20px;
        }
    </style>
""", unsafe_allow_html=True)

st.title("Madeira Fuel Tracker")
st.caption("Preços Regulados pelo JORAM • Região Autónoma da Madeira")

# --- LÓGICA DE EXTRAÇÃO ---
def get_joram_prices():
    url_base = "https://joram.madeira.gov.pt/joram/2serie/"
    try:
        resp = requests.get(url_base, timeout=15)
        soup = BeautifulSoup(resp.content, 'html.parser')
        
        links = [a for a in soup.find_all('a', href=True) if 'Supl' in a.text and '.pdf' in a['href']]
        if not links: return None
        
        pdf_url = f"https://joram.madeira.gov.pt{links[0]['href']}"
        r_pdf = requests.get(pdf_url, timeout=15)
        
        with pdfplumber.open(io.BytesIO(r_pdf.content)) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""
                
        prices = {}
        # Regex otimizado para o Despacho Conjunto
        p95 = re.search(r'Gasolina super sem chumbo IO 95.*?(\d+,\d+)\s€', text)
        gasoleo = re.search(r'Gasóleo rodoviário.*?(\d+,\d+)\s€', text)
        marcado = re.search(r'Gasóleo colorido e marcado.*?(\d+,\d+)\s€', text)
        
        if p95: prices['Unleaded 95'] = float(p95.group(1).replace(',', '.'))
        if gasoleo: prices['Road Diesel'] = float(gasoleo.group(1).replace(',', '.'))
        if marcado: prices['Marked Diesel'] = float(marcado.group(1).replace(',', '.'))
            
        return prices if prices else None
    except Exception as e:
        st.error(f"Erro de conexão: {e}")
        return None

# --- CONTAGEM DECRESCENTE ---
def get_countdown():
    today = datetime.now()
    days_until_monday = (7 - today.weekday()) % 7
    if days_until_monday == 0: days_until_monday = 7
    next_monday = today + timedelta(days=days_until_monday)
    next_monday = next_monday.replace(hour=0, minute=0, second=0, microsecond=0)
    
    delta = next_monday - today
    return f"{delta.days:02d} Dias | {delta.seconds//3600:02d} Hrs | {(delta.seconds%3600)//60:02d} Min"

# --- INTERFACE ---
col_a, col_b = st.columns([3, 1])
with col_a:
    st.markdown('<div class="info-box">ℹ️ Novos preços entram em vigor na Segunda-feira às 00:00 WET</div>', unsafe_allow_html=True)
with col_b:
    st.metric("Próxima Atualização", get_countdown())

prices = get_joram_prices()

if prices:
    cols = st.columns(3)
    fuels_data = [
        ('Unleaded 95', 'Gasolina 95'),
        ('Road Diesel', 'Gasóleo Normal'),
        ('Marked Diesel', 'Gasóleo Marcado')
    ]
    
    for i, (key, label) in enumerate(fuels_data):
        with cols[i]:
            st.markdown(f'<div class="metric-card">', unsafe_allow_html=True)
            st.subheader(label)
            price = prices.get(key, 0)
            st.metric("Preço Atual", f"€{price:.3f}/L")
            st.caption("Despacho n.º 109/2026 • IVA incluído")
            st.markdown('</div>', unsafe_allow_html=True)
else:
    st.warning("⏳ A aguardar publicação oficial no JORAM...", icon="⚠️")

st.divider()

# --- SIMULADOR (AGORA FUNCIONA SEMPRE) ---
st.subheader("Simulador de Abastecimento")
col_sim1, col_sim2 = st.columns([1, 2])

with col_sim1:
    # Definir labels aqui para evitar NameError
    sim_labels = ["Gasolina 95", "Gasóleo Normal", "Gasóleo Marcado"]
    selected_fuel = st.selectbox("Combustível", sim_labels)
    tank_vol = st.slider("Volume do Depósito (Litros)", 10, 100, 45)

with col_sim2:
    map_fuel = {'Gasolina 95': 'Unleaded 95', 'Gasóleo Normal': 'Road Diesel', 'Gasóleo Marcado': 'Marked Diesel'}
    current_p = prices.get(map_fuel.get(selected_fuel, ''), 0) if prices else 0
    
    if current_p > 0:
        total = current_p * tank_vol
        st.success(f"Custo Estimado: **€{total:.2f}**", icon="✅")
        st.caption("Comparar com a semana anterior para decidir se abasteces hoje ou esperas.")
    else:
        st.info("Insere o volume do depósito para ver a estimativa assim que os preços forem carregados.", icon="ℹ️")

st.caption("Dados obtidos via scraping automático do Jornal Oficial da RAM.")
