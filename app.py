import streamlit as st
import json
import os
from datetime import datetime, timedelta

# Configuração da Página
st.set_page_config(page_title="Combustíveis Madeira", layout="wide", page_icon="⛽")

# --- LÓGICA DE DADOS ---
def get_joram_prices():
    fallback = {'Unleaded 95': 1.769, 'Road Diesel': 1.919, 'Marked Diesel': 1.472}
    try:
        if os.path.exists('prices.json'):
            with open('prices.json', 'r') as f: 
                data = json.load(f)
                if isinstance(data.get('Unleaded 95'), (int, float)):
                    return data
    except Exception: pass
    return fallback

def get_market_prices():
    """Retorna preços médios nacionais para aditivados e 98"""
    return {
        'Unleaded 95 Add': 1.829,
        'Unleaded 98': 1.929,
        'Diesel Add': 1.979
    }

def get_countdown():
    today = datetime.now()
    days = (7 - today.weekday()) % 7 or 7
    next_mon = today + timedelta(days=days)
    delta = next_mon.replace(hour=0, minute=0, second=0, microsecond=0) - today
    return {
        'd': f"{delta.days:02d}", 'h': f"{delta.seconds//3600:02d}", 
        'm': f"{(delta.seconds%3600)//60:02d}", 's': f"{delta.seconds%60:02d}"
    }

# Carregar dados
joram = get_joram_prices()
market = get_market_prices()
cd = get_countdown()

# --- INTERFACE HTML PURA ---
html_content = f"""
<!DOCTYPE html>
<html lang="pt">
<head>
    <meta charset="UTF-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background-color: #0b1120; color: #e2e8f0; font-family: 'Inter', sans-serif; padding: 20px; min-height: 100vh; }}
        
        .header {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 20px; border-bottom: 1px solid #1e293b; margin-bottom: 25px; }}
        .header h1 {{ font-size: 1.5rem; font-weight: 700; color: white; margin-bottom: 4px; }}
        .header p {{ font-size: 0.85rem; color: #94a3b8; }}
        .badge-dispatch {{ background-color: #2563eb; color: white; padding: 8px 16px; border-radius: 6px; font-weight: 600; font-size: 0.9rem; display: flex; align-items: center; gap: 8px; }}

        .top-section {{ display: flex; gap: 20px; margin-bottom: 30px; }}
        .status-banner {{ flex: 1; background-color: #1e293b; border-left: 4px solid #eab308; padding: 20px; border-radius: 8px; }}
        .tag-awaiting {{ background-color: #422006; color: #fbbf24; padding: 4px 10px; border-radius: 4px; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; display: inline-block; margin-bottom: 10px; letter-spacing: 0.5px; }}
        .status-banner h2 {{ font-size: 1.2rem; color: white; margin-bottom: 6px; font-weight: 600; }}
        .status-banner p {{ font-size: 0.85rem; color: #94a3b8; }}
        
        .countdown {{ display: flex; gap: 8px; align-items: center; }}
        .cd-box {{ background-color: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 12px 10px; text-align: center; min-width: 65px; }}
        .cd-num {{ color: #38bdf8; font-size: 1.6rem; font-weight: 700; line-height: 1; }}
        .cd-label {{ color: #64748b; font-size: 0.6rem; text-transform: uppercase; margin-top: 6px; font-weight: 600; }}

        .section-title {{ color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 15px; font-weight: 700; }}
        
        .grid-cards {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 40px; }}
        .fuel-card {{ background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; display: flex; flex-direction: column; }}
        .card-top {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 25px; }}
        .f-name {{ font-size: 1.25rem; font-weight: 700; color: white; }}
        .f-sub {{ font-size: 0.75rem; color: #94a3b8; margin-top: 4px; }}
        .badge-wait {{ background-color: #334155; color: #cbd5e1; padding: 5px 10px; border-radius: 6px; font-size: 0.65rem; font-weight: 700; text-transform: uppercase; display: flex; align-items: center; gap: 4px; }}
        
        .price-row {{ display: flex; align-items: center; gap: 15px; flex: 1; }}
        .p-col {{ flex: 1; }}
        .p-label {{ font-size: 0.7rem; color: #64748b; text-transform: uppercase; margin-bottom: 6px; font-weight: 600; }}
        .p-val {{ font-size: 2.2rem; font-weight: 800; color: white; line-height: 1; }}
        .p-unit {{ font-size: 1rem; color: #94a3b8; font-weight: 500; }}
        .p-next {{ color: #475569; font-size: 1.8rem; font-weight: 700; }}
        .arrow {{ color: #475569; font-size: 1.5rem; }}
        
        .card-footer {{ margin-top: auto; padding-top: 15px; border-top: 1px solid #334155; display: flex; justify-content: space-between; font-size: 0.75rem; color: #64748b; }}

        /* Market Prices Grid (Smaller) */
        .market-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin-bottom: 40px; }}
        .market-card {{ background-color: #162032; border: 1px solid #2a3a52; border-radius: 10px; padding: 18px; }}
        .m-name {{ font-size: 0.95rem; font-weight: 600; color: #cbd5e1; margin-bottom: 8px; }}
        .m-price {{ font-size: 1.5rem; font-weight: 700; color: #38bdf8; }}
        .m-tag {{ font-size: 0.65rem; color: #64748b; margin-top: 6px; text-transform: uppercase; }}

        /* Bottom Section */
        .bottom-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
        .panel {{ background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; }}
        .panel-title {{ font-size: 1.1rem; font-weight: 700; color: white; margin-bottom: 8px; }}
        .panel-desc {{ font-size: 0.85rem; color: #94a3b8; margin-bottom: 20px; }}
        
        .calc-tabs {{ display: flex; gap: 10px; margin-bottom: 25px; flex-wrap: wrap; }}
        .tab {{ background-color: #0f172a; border: 1px solid #334155; color: #94a3b8; padding: 8px 14px; border-radius: 6px; font-size: 0.8rem; font-weight: 600; cursor: pointer; transition: all 0.2s; }}
        .tab:hover {{ border-color: #38bdf8; color: #e2e8f0; }}
        .tab.active {{ background-color: #2563eb; color: white; border-color: #2563eb; }}
        
        .slider-container {{ margin-bottom: 25px; }}
        .slider-labels {{ display: flex; justify-content: space-between; color: #94a3b8; font-size: 0.85rem; margin-bottom: 10px; }}
        .slider-val {{ color: #38bdf8; font-weight: 700; }}
        
        input[type=range] {{ width: 100%; height: 6px; background: #334155; border-radius: 5px; outline: none; -webkit-appearance: none; }}
        input[type=range]::-webkit-slider-thumb {{ -webkit-appearance: none; width: 20px; height: 20px; background: #38bdf8; border-radius: 50%; cursor: pointer; border: 2px solid #0f172a; }}
        
        .result-box {{ background-color: #0f172a; border-radius: 8px; padding: 20px; display: flex; justify-content: space-between; align-items: center; }}
        .res-lbl {{ font-size: 0.8rem; color: #94a3b8; margin-bottom: 4px; }}
        .res-val {{ font-size: 1.6rem; font-weight: 700; color: white; }}
        .res-val.empty {{ color: #475569; }}

        .chart-placeholder {{ height: 200px; display: flex; align-items: center; justify-content: center; color: #475569; border: 1px dashed #334155; border-radius: 8px; font-size: 0.9rem; }}
    </style>
</head>
<body>
    <div class="header">
        <div><h1>Combustíveis Madeira</h1><p>Preços Máximos Oficiais JORAM • Região Autónoma da Madeira</p></div>
        <div class="badge-dispatch">📄 Despacho 109/2026</div>
    </div>

    <div class="top-section">
        <div class="status-banner">
            <span class="tag-awaiting">● A AGUARDAR JORAM DE SEXTA</span>
            <h2>Novos preços entram em vigor segunda-feira às 00:00</h2>
            <p>Semana atual: 14 dez – 20 dez • Próxima semana começa 21 dez 2026</p>
        </div>
        <div class="countdown">
            <div class="cd-box"><div class="cd-num">{cd['d']}</div><div class="cd-label">DIAS</div></div>
            <div class="cd-box"><div class="cd-num">{cd['h']}</div><div class="cd-label">HORAS</div></div>
            <div class="cd-box"><div class="cd-num">{cd['m']}</div><div class="cd-label">MIN</div></div>
            <div class="cd-box"><div class="cd-num">{cd['s']}</div><div class="cd-label">SEG</div></div>
        </div>
    </div>

    <!-- PREÇOS TETO JORAM -->
    <div class="section-title">Preços Teto Regionais (Obrigatórios)</div>
    <div class="grid-cards">
        <div class="fuel-card">
            <div class="card-top">
                <div><div class="f-name">Gasolina IO95</div><div class="f-sub">IO95 • Gasolina sem chumbo</div></div>
                <div class="badge-wait">⏳ A AGUARDAR SEXTA</div>
            </div>
            <div class="price-row">
                <div class="p-col"><div class="p-label">Semana Atual</div><div class="p-val">€{joram['Unleaded 95']:.3f}<span class="p-unit">/L</span></div></div>
                <div class="arrow">→</div>
                <div class="p-col"><div class="p-label">A partir de segunda</div><div class="p-next">—</div></div>
            </div>
            <div class="card-footer"><span>Publicado sexta</span><span>IVA incluído (Madeira)</span></div>
        </div>

        <div class="fuel-card">
            <div class="card-top">
                <div><div class="f-name">Gasóleo Rodoviário</div><div class="f-sub">B7 • Gasóleo simples</div></div>
                <div class="badge-wait">⏳ A AGUARDAR SEXTA</div>
            </div>
            <div class="price-row">
                <div class="p-col"><div class="p-label">Semana Atual</div><div class="p-val">€{joram['Road Diesel']:.3f}<span class="p-unit">/L</span></div></div>
                <div class="arrow">→</div>
                <div class="p-col"><div class="p-label">A partir de segunda</div><div class="p-next">—</div></div>
            </div>
            <div class="card-footer"><span>Publicado sexta</span><span>IVA incluído (Madeira)</span></div>
        </div>

        <div class="fuel-card">
            <div class="card-top">
                <div><div class="f-name">Gasóleo Colorido</div><div class="f-sub">Agrícola / Marítimo</div></div>
                <div class="badge-wait">⏳ A AGUARDAR SEXTA</div>
            </div>
            <div class="price-row">
                <div class="p-col"><div class="p-label">Semana Atual</div><div class="p-val">€{joram['Marked Diesel']:.3f}<span class="p-unit">/L</span></div></div>
                <div class="arrow">→</div>
                <div class="p-col"><div class="p-label">A partir de segunda</div><div class="p-next">—</div></div>
            </div>
            <div class="card-footer"><span>Publicado sexta</span><span>IVA incluído (Madeira)</span></div>
        </div>
    </div>

    <!-- PREÇOS DE MERCADO (ADITIVADOS E 98) -->
    <div class="section-title">Preços de Mercado (Nacional)</div>
    <div class="market-grid">
        <div class="market-card">
            <div class="m-name">Gasolina 95 Aditivada</div>
            <div class="m-price">€{market['Unleaded 95 Add']:.3f}/L</div>
            <div class="m-tag">Média Nacional DGEG</div>
        </div>
        <div class="market-card">
            <div class="m-name">Gasolina 98</div>
            <div class="m-price">€{market['Unleaded 98']:.3f}/L</div>
            <div class="m-tag">Média Nacional DGEG</div>
        </div>
        <div class="market-card">
            <div class="m-name">Gasóleo Aditivado</div>
            <div class="m-price">€{market['Diesel Add']:.3f}/L</div>
            <div class="m-tag">Média Nacional DGEG</div>
        </div>
    </div>

    <!-- SIMULADOR E GRÁFICO -->
    <div class="bottom-grid">
        <div class="panel">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <div class="panel-title">Calculadora de Poupança</div>
                <span id="sim-fuel-type" style="color:#38bdf8; font-weight:700; font-size:0.9rem;">IO95</span>
            </div>
            <div class="panel-desc">Compare o custo de atestar antes da meia-noite de domingo vs. segunda-feira.</div>
            
            <div class="calc-tabs" id="fuel-tabs">
                <div class="tab active" data-key="Unleaded 95" data-price="{joram['Unleaded 95']}">Gasolina 95</div>
                <div class="tab" data-key="Road Diesel" data-price="{joram['Road Diesel']}">Gasóleo</div>
                <div class="tab" data-key="Marked Diesel" data-price="{joram['Marked Diesel']}">Colorido</div>
                <div class="tab" data-key="Unleaded 95 Add" data-price="{market['Unleaded 95 Add']}">95 Aditivada</div>
                <div class="tab" data-key="Unleaded 98" data-price="{market['Unleaded 98']}">Gasolina 98</div>
                <div class="tab" data-key="Diesel Add" data-price="{market['Diesel Add']}">Diesel Aditivado</div>
            </div>
            
            <div class="slider-container">
                <div class="slider-labels"><span>Litros a abastecer</span><span id="vol-display" class="slider-val">45 L</span></div>
                <input type="range" id="vol-slider" min="10" max="100" value="45">
            </div>
            
            <div class="result-box">
                <div><div class="res-lbl">Custo hoje (atual)</div><div class="res-val" id="cost-today">€{(joram['Unleaded 95'] * 45):.2f}</div></div>
                <div style="text-align:right;"><div class="res-lbl">Custo segunda (novo)</div><div class="res-val empty">—</div></div>
            </div>
        </div>

        <div class="panel">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
                <div class="panel-title">Evolução 12 Semanas na Madeira (€/L)</div>
                <span style="color:#64748b; font-size:0.8rem;">28 set – 14 dez 2026</span>
            </div>
            <div class="chart-placeholder">Gráfico disponível após 2 semanas de histórico automático</div>
        </div>
    </div>

    <script>
        const slider = document.getElementById('vol-slider');
        const display = document.getElementById('vol-display');
        const costDisplay = document.getElementById('cost-today');
        const fuelTypeDisplay = document.getElementById('sim-fuel-type');
        const tabs = document.querySelectorAll('.tab');
        
        let currentPrice = {joram['Unleaded 95']}; // Preço inicial
        
        function updateCost() {{
            const val = slider.value;
            display.innerText = val + ' L';
            costDisplay.innerText = '€' + (val * currentPrice).toFixed(2);
        }}
        
        slider.addEventListener('input', updateCost);
        
        tabs.forEach(tab => {{
            tab.addEventListener('click', () => {{
                tabs.forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                currentPrice = parseFloat(tab.dataset.price);
                fuelTypeDisplay.innerText = tab.dataset.key.includes('Add') || tab.dataset.key === 'Unleaded 98' ? 'NACIONAL' : 'MADEIRA';
                updateCost();
            }});
        }});
    </script>
</body>
</html>
"""

st.components.v1.html(html_content, height=1200, scrolling=False)
