import streamlit as st
import requests
from bs4 import BeautifulSoup
import pdfplumber
import io
import re
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Configuração da Página (Modo Escuro)
st.set_page_config(page_title="Madeira Fuel Tracker", layout="wide", page_icon="⛽")
st.markdown("""
    <style>
        .main {background-color: #0e1117; color: white;}
        .metric-card {background-color: #161b22; padding: 20px; border-radius: 10px; border: 1px solid #30363d;}
        .stMetric label {color: #8b949e !important;}
        .stMetric div {color: #58a6ff !important; font-size: 2rem !important;}
        h1, h2, h3 {color: #ffffff !important;}
    </style>
""", unsafe_allow_html=True)

st.title("Madeira Fuel Tracker")
st.caption("Preços Regulados pelo JORAM • Região Autónoma da Madeira")

# --- LÓGICA DE EXTRAÇÃO CORRIGIDA ---
def get_joram_prices():
    url_base = "https://joram.madeira.gov.pt/joram/2serie/"
    try:
        resp = requests.get(url_base, timeout=15)
        soup = BeautifulSoup(resp.content, 'html.parser')
        
        # Procura o suplemento mais recente
        links = [a for a in soup.find_all('a', href=True) if 'Supl' in a.text and '.pdf' in a['href']]
        if not links: return None
        
        pdf_url = f"https://joram.madeira.gov.pt{links[0]['href']}"
        r_pdf = requests.get(pdf_url, timeout=15)
        
        # Usando pdfplumber para extração robusta
        with pdfplumber.open(io.BytesIO(r_pdf.content)) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""
                
        prices = {}
        # Regex ajustado para o formato do Despacho Conjunto
        p95 = re.search(r'Gasolina super sem chumbo IO 95.*?(\d+,\d+)\s€', text)
        gasoleo = re.search(r'Gasóleo rodoviário.*?(\d+,\d+)\s€', text)
        marcado = re.search(r'Gasóleo colorido e marcado.*?(\d+,\d+)\s€', text)
        
        if p95: prices['Unleaded 95'] = float(p95.group(1).replace(',', '.'))
        if gasoleo: prices['Road Diesel'] = float(gasoleo.group(1).replace(',', '.'))
        if marcado: prices['Marked Diesel'] = float(marcado.group(1).replace(',', '.'))
            
        return prices if prices else None
    except Exception as e:
        st.error(f"Falha na extração: {e}")
        return None

# --- CONTAGEM DECRESCENTE ATÉ SEGUNDA-FEIRA ---
def get_countdown():
    today = datetime.now()
    next_monday = today + timedelta(days=(7 - today.weekday()) % 7)
    if today.weekday() == 0 and today.hour < 24: 
        next_monday = today 
    delta = next_monday - today
    return f"{delta.days:02d} Dias | {delta.seconds//3600:02d} Hrs | {(delta.seconds%3600)//60:02d} Min"

# --- INTERFACE PRINCIPAL ---
col_a, col_b = st.columns([3, 1])
with col_a:
    st.info("🔄 Novos preços entram em vigor na Segunda-feira às 00:00 WET", icon="ℹ️")
with col_b:
    st.metric("Próxima Atualização", get_countdown())

prices = get_joram_prices()

if prices:
    cols = st.columns(3)
    fuels = ['Unleaded 95', 'Road Diesel', 'Marked Diesel']
    labels = ['Gasolina 95', 'Gasóleo Normal', 'Gasóleo Marcado']
    
    for i, fuel in enumerate(fuels):
        with cols[i]:
            st.markdown(f'<div class="metric-card">', unsafe_allow_html=True)
            st.subheader(labels[i])
            price = prices.get(fuel, 0)
            st.metric("Preço Atual", f"€{price:.3f}/L")
            st.caption("Publicado Sexta-feira • IVA incluído")
            st.markdown('</div>', unsafe_allow_html=True)
else:
    st.warning("⏳ A aguardar publicação oficial no JORAM...", icon="⚠️")

# --- SIMULADOR E GRÁFICO ---
st.divider()
col_sim, col_chart = st.columns([1, 2])

with col_sim:
    st.subheader("Simulador de Abastecimento")
    selected_fuel = st.selectbox("Combustível", labels)
    tank_vol = st.slider("Volume do Depósito (Litros)", 10, 100, 45)
    
    # Mapeamento simples para o simulador (usando apenas 95 e Gasóleo normal por enquanto)
    map_fuel = {'Gasolina 95': 'Unleaded 95', 'Gasóleo Normal': 'Road Diesel'}
    current_p = prices.get(map_fuel.get(selected_fuel, ''), 0) if prices else 0
    
    if current_p > 0:
        total = current_p * tank_vol
        st.success(f"Custo Estimado: **€{total:.2f}**")
        st.caption("Comparar com a semana anterior para decidir se abasteces hoje ou esperas.")

with col_chart:
    st.subheader("Tendência de Preços (12 Semanas)")
    # Nota: Para teres o gráfico real, precisas de guardar o histórico num CSV como vimos antes.
    # Aqui deixo um placeholder visual até teres dados reais guardados.
    st.line_chart(pd.DataFrame({
        'Data': pd.date_range(end=datetime.now(), periods=12, freq='W-FRI'),
        'Gasolina 95': [1.80, 1.79, 1.78, 1.77, 1.78, 1.79, 1.80, 1.79, 1.78, 1.77, 1.76, prices.get('Unleaded 95', 1.769) if prices else 1.769],
        'Gasóleo': [1.95, 1.94, 1.93, 1.92, 1.93, 1.94, 1.95, 1.94, 1.93, 1.92, 1.91, prices.get('Road Diesel', 1.919) if prices else 1.919]
    }).set_index('Data'))

st.caption("Dados obtidos via scraping automático do Jornal Oficial da RAM.")
