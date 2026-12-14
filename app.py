import streamlit as st
import json
import os
from datetime import datetime, timedelta

# Configuração da Página
st.set_page_config(page_title="Combustíveis Madeira", layout="wide", page_icon="⛽")

# CSS EXATO para replicar a interface da foto
st.markdown("""
    <style>
        /* Base Dark Theme */
        .main {background-color: #0b1120; color: #e2e8f0; font-family: 'Inter', system-ui, sans-serif;}
        [data-testid="stAppViewContainer"] {background-color: #0b1120;}
        
        /* Header Style */
        .app-header {
            display: flex; justify-content: space-between; align-items: center;
            padding: 20px 30px; background-color: #0f172a; border-bottom: 1px solid #1e293b;
            margin: -10px -10px 20px -10px;
        }
        .header-title h1 {margin: 0; font-size: 1.5rem; color: white; font-weight: 700;}
        .header-title p {margin: 4px 0 0; color: #94a3b8; font-size: 0.85rem;}
        .dispatch-badge {
            background-color: #2563eb; color: white; padding: 8px 16px; 
            border-radius: 6px; font-weight: 600; font-size: 0.9rem; display: flex; align-items: center; gap: 8px;
        }

        /* Countdown Boxes */
        .countdown-container {display: flex; gap: 10px; justify-content: flex-end;}
        .cd-box {
            background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;
            padding: 10px 15px; text-align: center; min-width: 60px;
        }
        .cd-num {color: #38bdf8; font-size: 1.5rem; font-weight: 700; line-height: 1;}
        .cd-label {color: #64748b; font-size: 0.65rem; text-transform: uppercase; margin-top: 4px;}

        /* Status Banner */
        .status-banner {
            background-color: #1e293b; border-left: 4px solid #eab308; 
            padding: 15px 20px; border-radius: 8px; margin-bottom: 25px;
        }
        .status-tag {
            background-color: #422006; color: #fbbf24; padding: 4px 10px; 
            border-radius: 4px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;
            display: inline-block; margin-bottom: 8px;
        }

        /* Price Cards Grid */
        .price-grid {display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 30px;}
        .fuel-card {
            background-color: #1e293b; border: 1px solid #334155; border-radius: 12px;
            padding: 24px; position: relative; overflow: hidden;
        }
        .card-header {display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px;}
        .fuel-name {font-size: 1.2rem; font-weight: 700; color: white;}
        .fuel-sub {font-size: 0.75rem; color: #94a3b8; margin-top: 4px;}
        .awaiting-badge {
            background-color: #334155; color: #cbd5e1; padding: 4px 8px; 
            border-radius: 4px; font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
        }
        
        .price-comparison {display: flex; align-items: center; gap: 15px; margin-top: 10px;}
        .price-col {flex: 1;}
        .price-label {font-size: 0.7rem; color: #64748b; text-transform: uppercase; margin-bottom: 4px;}
        .current-price {font-size: 2rem; font-weight: 800; color: white;}
        .unit {font-size: 1rem; color: #94a3b8; font-weight: 500;}
        .next-week {color: #475569; font-size: 1.5rem; font-weight: 700;}
        
        .card-footer {
            margin-top: 20px; padding-top: 15px; border-top: 1px solid #334155;
            display: flex; justify-content: space-between; font-size: 0.75rem; color: #64748b;
        }

        /* Calculator & Chart Section */
        .bottom-grid {display: grid; grid-template-columns: 1fr 1fr; gap: 20px;}
        .panel {background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px;}
        
        /* Custom Tabs for Calculator */
        .calc-tabs {display: flex; gap: 10px; margin-bottom: 20px;}
        .tab-btn {
            background-color: #0f172a; border: 1px solid #334155; color: #94a3b8;
            padding: 8px 16px; border-radius: 6px; cursor: pointer; font-size: 0.85rem; font-weight: 600;
        }
        .tab-btn.active {background-color: #2563eb; color: white; border-color: #2563eb;}

        /* Result Box */
        .result-box {
            background-color: #0f172a; border-radius: 8px; padding: 20px; margin-top: 20px;
            display: flex; justify-content: space-between; align-items: center;
        }
        .res-label {font-size: 0.8rem; color: #94a3b8;}
        .res-value {font-size: 1.5rem; font-weight: 700; color: white;}

        /* Hide Streamlit Elements */
        #MainMenu {visibility: hidden;} footer {visibility: hidden;} 
        header {visibility: hidden;}
        .stSelectbox, .stSlider {display: none !important;} /* Esconde inputs nativos feios */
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

def get_countdown():
    today = datetime.now()
    days = (7 - today.weekday()) % 7 or 7
    next_mon = today + timedelta(days=days)
    delta = next_mon.replace(hour=0, minute=0, second=0, microsecond=0) - today
    return {
        'd': f"{delta.days:02d}", 
        'h': f"{delta.seconds//3600:02d}", 
        'm': f"{(delta.seconds%3600)//60:02d}", 
        's': f"{delta.seconds%60:02d}"
    }

# --- INTERFACE EXATA DA FOTO ---
prices = get_joram_prices()
cd = get_countdown()

# Header
st.markdown(f"""
    <div class="app-header">
        <div class="header-title">
            <h1>Combustíveis Madeira</h1>
            <p>Preços Máximos Oficiais JORAM • Região Autónoma da Madeira</p>
        </div>
        <div class="dispatch-badge">📄 Despacho 109/2026</div>
    </div>
""", unsafe_allow_html=True)

# Status & Countdown
st.markdown(f"""
    <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom: 20px;">
        <div class="status-banner" style="flex:1; margin-right: 20px;">
            <span class="status-tag">● A AGUARDAR JORAM DE SEXTA</span>
            <h3 style="margin: 8px 0 4px; color:white;">Novos preços entram em vigor segunda-feira às 00:00</h3>
            <p style="margin:0; color:#94a3b8; font-size:0.85rem;">Semana atual: 14 dez – 20 dez • Próxima semana começa 21 dez 2026</p>
        </div>
        <div class="countdown-container">
            <div class="cd-box"><div class="cd-num">{cd['d']}</div><div class="cd-label">DIAS</div></div>
            <div class="cd-box"><div class="cd-num">{cd['h']}</div><div class="cd-label">HORAS</div></div>
            <div class="cd-box"><div class="cd-num">{cd['m']}</div><div class="cd-label">MIN</div></div>
            <div class="cd-box"><div class="cd-num">{cd['s']}</div><div class="cd-label">SEG</div></div>
        </div>
    </div>
""", unsafe_allow_html=True)

# Price Cards
st.markdown(f"""
    <div class="price-grid">
        <!-- Gasolina 95 -->
        <div class="fuel-card">
            <div class="card-header">
                <div><div class="fuel-name">Gasolina IO95</div><div class="fuel-sub">IO95 • Gasolina sem chumbo</div></div>
                <div class="awaiting-badge">⏳ A AGUARDAR SEXTA</div>
            </div>
            <div class="price-comparison">
                <div class="price-col">
                    <div class="price-label">Semana Atual</div>
                    <div class="current-price">€{prices['Unleaded 95']:.3f}<span class="unit">/L</span></div>
                </div>
                <div style="color:#475569; font-size:1.5rem;">→</div>
                <div class="price-col">
                    <div class="price-label">A partir de segunda</div>
                    <div class="next-week">—</div>
                </div>
            </div>
            <div class="card-footer"><span>Publicado sexta</span><span>IVA incluído (Madeira)</span></div>
        </div>

        <!-- Gasóleo Rodoviário -->
        <div class="fuel-card">
            <div class="card-header">
                <div><div class="fuel-name">Gasóleo Rodoviário</div><div class="fuel-sub">B7 • Gasóleo simples</div></div>
                <div class="awaiting-badge">⏳ A AGUARDAR SEXTA</div>
            </div>
            <div class="price-comparison">
                <div class="price-col">
                    <div class="price-label">Semana Atual</div>
                    <div class="current-price">€{prices['Road Diesel']:.3f}<span class="unit">/L</span></div>
                </div>
                <div style="color:#475569; font-size:1.5rem;">→</div>
                <div class="price-col">
                    <div class="price-label">A partir de segunda</div>
                    <div class="next-week">—</div>
                </div>
            </div>
            <div class="card-footer"><span>Publicado sexta</span><span>IVA incluído (Madeira)</span></div>
        </div>

        <!-- Gasóleo Colorido -->
        <div class="fuel-card">
            <div class="card-header">
                <div><div class="fuel-name">Gasóleo Colorido</div><div class="fuel-sub">Agrícola / Marítimo</div></div>
                <div class="awaiting-badge">⏳ A AGUARDAR SEXTA</div>
            </div>
            <div class="price-comparison">
                <div class="price-col">
                    <div class="price-label">Semana Atual</div>
                    <div class="current-price">€{prices['Marked Diesel']:.3f}<span class="unit">/L</span></div>
                </div>
                <div style="color:#475569; font-size:1.5rem;">→</div>
                <div class="price-col">
                    <div class="price-label">A partir de segunda</div>
                    <div class="next-week">—</div>
                </div>
            </div>
            <div class="card-footer"><span>Publicado sexta</span><span>IVA incluído (Madeira)</span></div>
        </div>
    </div>
""", unsafe_allow_html=True)

# Bottom Section: Calculator & Chart
st.markdown('<div class="bottom-grid">', unsafe_allow_html=True)

# Calculator Panel
with st.container():
    st.markdown("""
        <div class="panel">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:15px;">
                <h3 style="margin:0; color:white;">Calculadora de Poupança</h3>
                <span style="color:#38bdf8; font-weight:700;">IO95</span>
            </div>
            <p style="color:#94a3b8; font-size:0.85rem; margin-bottom:20px;">Compare o custo de atestar antes da meia-noite de domingo vs. segunda-feira.</p>
            
            <div class="calc-tabs">
                <div class="tab-btn active">Gasolina 95</div>
                <div class="tab-btn">Gasóleo</div>
                <div class="tab-btn">Colorido</div>
            </div>
            
            <div style="margin-bottom:20px;">
                <div style="display:flex; justify-content:space-between; color:#94a3b8; font-size:0.85rem; margin-bottom:8px;">
                    <span>Litros a abastecer</span>
                    <span id="vol-display" style="color:#38bdf8; font-weight:700;">45 L</span>
                </div>
            </div>
    """, unsafe_allow_html=True)
    
    # Input invisível mas funcional
    vol = st.slider("Volume", 10, 100, 45, key="calc_vol")
    
    current_cost = prices['Unleaded 95'] * vol
    
    st.markdown(f"""
            <div class="result-box">
                <div>
                    <div class="res-label">Custo hoje (atual)</div>
                    <div class="res-value">€{current_cost:.2f}</div>
                </div>
                <div style="text-align:right;">
                    <div class="res-label">Custo segunda (novo)</div>
                    <div class="res-value" style="color:#475569;">—</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

# Chart Panel (Visual Placeholder until real history exists)
st.markdown("""
        <div class="panel">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
                <h3 style="margin:0; color:white;">Evolução 12 Semanas na Madeira (€/L)</h3>
                <span style="color:#64748b; font-size:0.8rem;">28 set – 14 dez 2026</span>
            </div>
            <div style="height: 250px; display:flex; align-items:center; justify-content:center; color:#475569; border: 1px dashed #334155; border-radius:8px;">
                Gráfico de evolução será gerado automaticamente após 2 semanas de dados históricos.
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)

# Script para atualizar o volume no HTML em tempo real
st.components.v1.html(f"""
    <script>
        const slider = document.querySelector('input[type="range"]');
        const display = document.getElementById('vol-display');
        if(slider && display) {{
            slider.addEventListener('input', (e) => {{
                display.innerText = e.target.value + ' L';
            }});
        }}
    </script>
""", height=0)
