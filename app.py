import streamlit as st
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io
import re
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# Configuração da Página
st.set_page_config(page_title="Combustíveis Madeira - Auto", layout="wide")

# --- FUNÇÕES DE EXTRAÇÃO ---

def get_joram_data():
    """Busca o último suplemento do JORAM e extrai os dados."""
    url_base = "https://joram.madeira.gov.pt/joram/2serie/"
    try:
        response = requests.get(url_base, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Lógica para encontrar o PDF mais recente com 'Supl'
        links = [a for a in soup.find_all('a', href=True) if 'Supl' in a.text and '.pdf' in a['href']]
        if not links:
            return None
            
        # Pega no primeiro link (assumindo que o site lista por ordem decrescente de data)
        pdf_url = f"https://joram.madeira.gov.pt{links[0]['href']}"
        
        # Download e Leitura do PDF
        r_pdf = requests.get(pdf_url, timeout=15)
        pdf_file = io.BytesIO(r_pdf.content)
        reader = PyPDF2.PdfReader(pdf_file)
        
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
            
        # Extração específica baseada no Despacho Conjunto
        p95 = re.search(r'Gasolina super sem chumbo IO 95.*?(\d+,\d+)\s€', text)
        gasoleo = re.search(r'Gasóleo rodoviário.*?(\d+,\d+)\s€', text)
        
        data_hoje = datetime.now().strftime('%Y-%m-%d')
        
        prices = {'Data': data_hoje}
        if p95: 
            prices['Gasolina 95'] = float(p95.group(1).replace(',', '.'))
        if gasoleo: 
            prices['Gasóleo'] = float(gasoleo.group(1).replace(',', '.'))
        
        return prices if len(prices) > 1 else None
        
    except Exception as e:
        st.error(f"Erro na conexão com JORAM: {e}")
        return None

def get_dgeg_mock():
    """Simula preços aditivados (enquanto não implementamos a API real da DGEG)."""
    return {
        'Gasolina 98': 1.850,
        'Gasolina 95 Aditivada': 1.820,
        'Gasóleo Aditivado': 1.950
    }

# --- GESTÃO DE DADOS ---

def load_history():
    if os.path.exists('historico.csv'):
        df = pd.read_csv('historico.csv')
        df['Data'] = pd.to_datetime(df['Data'])
        return df
    return pd.DataFrame(columns=['Data', 'Gasolina 95', 'Gasóleo'])

def update_history(new_data):
    df = load_history()
    # Evita duplicados no mesmo dia
    if not df.empty and df['Data'].dt.strftime('%Y-%m-%d').str.contains(new_data['Data']).any():
        return df
        
    new_row = pd.DataFrame([new_data])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv('historico.csv', index=False)
    return df

# --- INTERFACE ---

st.title("Preços Automáticos - Madeira")
st.markdown("⛽ Atualiza todas as sextas-feiras com o JORAM.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Preços Teto (JORAM)")
    joram_data = get_joram_data()
    
    if joram_data:
        df_hist = update_history(joram_data)
        st.metric("Gasolina 95", f"{joram_data.get('Gasolina 95', 0):.3f} €")
        st.metric("Gasóleo", f"{joram_data.get('Gasóleo', 0):.3f} €")
    else:
        st.warning("A aguardar publicação oficial no JORAM...")
        df_hist = load_history()

with col2:
    st.subheader("Simulador de Depósito")
    fuel = st.selectbox("Combustível", ["Gasolina 95", "Gasóleo"])
    liters = st.number_input("Litros do depósito", value=45)
    
    current_price = 0
    if joram_data and fuel in joram_data:
        current_price = joram_data[fuel]
    
    if current_price > 0:
        total = current_price * liters
        st.info(f"Total a pagar: **{total:.2f} €**")
        
        # Análise de Tendência
        if len(df_hist) > 1:
            last_week = df_hist.iloc[-2][fuel]
            diff = current_price - last_week
            if diff < 0:
                st.success("📉 Preço desceu face à semana passada. Bom momento para abastecer!")
            elif diff > 0:
                st.error("📈 Preço subiu. Se puderes, espera pela próxima atualização.")
            else:
                st.write("➡️ Preço estável.")

st.header("Evolução Histórica")
if not df_hist.empty:
    fig = px.line(df_hist, x='Data', y=['Gasolina 95', 'Gasóleo'], markers=True)
    st.plotly_chart(fig)
