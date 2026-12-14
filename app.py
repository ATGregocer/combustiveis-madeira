import streamlit as st
import json
import os
from datetime import datetime, timedelta

st.set_page_config(page_title="Combustíveis Madeira", layout="wide", page_icon="⛽")

# --- LÓGICA DE DADOS ---
def get_joram_prices():
    fallback = {'Unleaded 95': 1.769, 'Road Diesel': 1.919, 'Marked Diesel': 1.472}
    try:
        if os.path.exists('prices.json'):
            with open('prices.json', 'r') as f: 
                data = json.load(f)
                if isinstance(data.get('Unleaded 95'), (int, float)): return data
    except Exception: pass
    return fallback

def get_market_prices():
    return {'Unleaded 95 Add': 1.829, 'Unleaded 98': 1.929, 'Diesel Add': 1.979}

def get_countdown():
    today = datetime.now()
    days = (7 - today.weekday()) % 7 or 7
    next_mon = today + timedelta(days=days)
    delta = next_mon.replace(hour=0, minute=0, second=0, microsecond=0) - today
    return {'d': f"{delta.days:02d}", 'h': f"{delta.seconds//3600:02d}", 
            'm': f"{(delta.seconds%3600)//60:02d}", 's': f"{delta.seconds%60:02d}"}

# Dados estáticos para demonstração (em produção, substituir por chamada à API Combustiveis.pt)
# Nota: A API real requer fetch via JS ou proxy Python devido a CORS no Streamlit Cloud
MOCK_STATIONS = [
    {"brand": "GALP", "name": "Galp Funchal Centro", "lat": 32.6496, "lng": -16.9078, 
     "fuels": {"95": 1.769, "98": 1.929, "D": 1.919}},
    {"brand": "BP", "name": "BP Ribeira Brava", "lat": 32.6652, "lng": -17.0456, 
     "fuels": {"95": 1.775, "98": 1.935, "D": 1.925}},
    {"brand": "REPSOL", "name": "Repsol Machico", "lat": 32.7145, "lng": -16.7423, 
     "fuels": {"95": 1.769, "98": 1.929, "D": 1.919}},
    {"brand": "GALP", "name": "Galp Porto Santo", "lat": 33.0633, "lng": -16.3489, 
     "fuels": {"95": 1.810, "98": 1.980, "D": 1.960}}
]

joram = get_joram_prices()
market = get_market_prices()
cd = get_countdown()

# --- INTERFACE COM MAPA LEAFLET ---
html_content = f"""
<!DOCTYPE html>
<html lang="pt">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background-color: #0b1120; color: #e2e8f0; font-family: 'Inter', sans-serif; padding: 20px; min-height: 100vh; }}
        
        /* Header & Tabs */
        .header {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 20px; border-bottom: 1px solid #1e293b; margin-bottom: 25px; flex-wrap: wrap; gap: 15px; }}
        .header-left h1 {{ font-size: 1.5rem; font-weight: 700; color: white; margin-bottom: 4px; }}
        .header-left p {{ font-size: 0.85rem; color: #94a3b8; }}
        .header-actions {{ display: flex; gap: 10px; align-items: center; }}
        .btn {{ padding: 8px 16px; border-radius: 6px; font-weight: 600; font-size: 0.85rem; cursor: pointer; border: none; transition: all 0.2s; display: flex; align-items: center; gap: 6px; }}
        .btn-lang {{ background-color: #1e293b; color: #cbd5e1; border: 1px solid #334155; }}
        .btn-download {{ background-color: #10b981; color: white; }}
        .badge-dispatch {{ background-color: #2563eb; color: white; padding: 8px 16px; border-radius: 6px; font-weight: 600; font-size: 0.9rem; }}

        .nav-tabs {{ display: flex; gap: 10px; margin-bottom: 25px; border-bottom: 1px solid #1e293b; padding-bottom: 10px; }}
        .nav-tab {{ background: transparent; border: none; color: #64748b; font-size: 0.95rem; font-weight: 600; padding: 8px 16px; cursor: pointer; border-radius: 6px; }}
        .nav-tab.active {{ background-color: #1e293b; color: #38bdf8; }}
        .nav-tab:hover:not(.active) {{ color: #cbd5e1; }}

        /* Map Container */
        #map-container {{ height: 500px; width: 100%; border-radius: 12px; overflow: hidden; border: 1px solid #334155; margin-bottom: 20px; }}
        .station-list {{ max-height: 300px; overflow-y: auto; background: #1e293b; border-radius: 8px; padding: 10px; }}
        .station-item {{ padding: 12px; border-bottom: 1px solid #334155; display: flex; justify-content: space-between; align-items: center; }}
        .station-item:last-child {{ border-bottom: none; }}
        .s-brand {{ font-weight: 700; font-size: 0.85rem; }}
        .s-name {{ color: #94a3b8; font-size: 0.8rem; }}
        .s-price {{ font-weight: 700; color: #38bdf8; }}
        
        /* Filters */
        .filters {{ display: flex; gap: 10px; margin-bottom: 15px; flex-wrap: wrap; }}
        .filter-btn {{ background: #0f172a; border: 1px solid #334155; color: #94a3b8; padding: 6px 12px; border-radius: 20px; font-size: 0.8rem; cursor: pointer; }}
        .filter-btn.active {{ background: #2563eb; color: white; border-color: #2563eb; }}

        /* Hide sections when inactive */
        .tab-content {{ display: none; }}
        .tab-content.active {{ display: block; }}
        
        /* Reuse previous styles for Prices tab */
        .top-section {{ display: flex; gap: 20px; margin-bottom: 30px; flex-wrap: wrap; }}
        .status-banner {{ flex: 1; background-color: #1e293b; border-left: 4px solid #eab308; padding: 20px; border-radius: 8px; min-width: 280px; }}
        .tag-awaiting {{ background-color: #422006; color: #fbbf24; padding: 4px 10px; border-radius: 4px; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; display: inline-block; margin-bottom: 10px; }}
        .status-banner h2 {{ font-size: 1.2rem; color: white; margin-bottom: 6px; font-weight: 600; }}
        .status-banner p {{ font-size: 0.85rem; color: #94a3b8; }}
        .countdown {{ display: flex; gap: 8px; align-items: center; }}
        .cd-box {{ background-color: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 12px 10px; text-align: center; min-width: 65px; }}
        .cd-num {{ color: #38bdf8; font-size: 1.6rem; font-weight: 700; line-height: 1; }}
        .cd-label {{ color: #64748b; font-size: 0.6rem; text-transform: uppercase; margin-top: 6px; font-weight: 600; }}
        .section-title {{ color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 15px; font-weight: 700; }}
        .grid-cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 40px; }}
        .fuel-card {{ background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; display: flex; flex-direction: column; }}
        .card-top {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 25px; }}
        .f-name {{ font-size: 1.25rem; font-weight: 700; color: white; }}
        .f-sub {{ font-size: 0.75rem; color: #94a3b8; margin-top: 4px; }}
        .badge-wait {{ background-color: #334155; color: #cbd5e1; padding: 5px 10px; border-radius: 6px; font-size: 0.65rem; font-weight: 700; text-transform: uppercase; }}
        .price-row {{ display: flex; align-items: center; gap: 15px; flex: 1; }}
        .p-col {{ flex: 1; }}
        .p-label {{ font-size: 0.7rem; color: #64748b; text-transform: uppercase; margin-bottom: 6px; font-weight: 600; }}
        .p-val {{ font-size: 2.2rem; font-weight: 800; color: white; line-height: 1; }}
        .p-unit {{ font-size: 1rem; color: #94a3b8; font-weight: 500; }}
        .p-next {{ color: #475569; font-size: 1.8rem; font-weight: 700; }}
        .arrow {{ color: #475569; font-size: 1.5rem; }}
        .card-footer {{ margin-top: auto; padding-top: 15px; border-top: 1px solid #334155; display: flex; justify-content: space-between; font-size: 0.75rem; color: #64748b; }}
        .market-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; margin-bottom: 40px; }}
        .market-card {{ background-color: #162032; border: 1px solid #2a3a52; border-radius: 10px; padding: 18px; }}
        .m-name {{ font-size: 0.95rem; font-weight: 600; color: #cbd5e1; margin-bottom: 8px; }}
        .m-price {{ font-size: 1.5rem; font-weight: 700; color: #38bdf8; }}
        .m-tag {{ font-size: 0.65rem; color: #64748b; margin-top: 6px; text-transform: uppercase; }}
        .bottom-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; }}
        .panel {{ background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; }}
        .panel-title {{ font-size: 1.1rem; font-weight: 700; color: white; margin-bottom: 8px; }}
        .panel-desc {{ font-size: 0.85rem; color: #94a3b8; margin-bottom: 20px; }}
        .calc-tabs {{ display: flex; gap: 10px; margin-bottom: 25px; flex-wrap: wrap; }}
        .tab {{ background-color: #0f172a; border: 1px solid #334155; color: #94a3b8; padding: 8px 14px; border-radius: 6px; font-size: 0.8rem; font-weight: 600; cursor: pointer; }}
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
    <!-- HEADER -->
    <div class="header">
        <div class="header-left">
            <h1 data-i18n="title">Combustíveis Madeira</h1>
            <p data-i18n="subtitle">Preços Máximos Oficiais JORAM • Região Autónoma da Madeira</p>
        </div>
        <div class="header-actions">
            <button class="btn btn-lang" onclick="toggleLang()" id="lang-btn">🇬🇧 EN</button>
            <a href="MadeiraFuel.apk" download class="btn btn-download">⬇️ <span data-i18n="download">Instalar App</span></a>
            <div class="badge-dispatch">📄 Despacho 109/2026</div>
        </div>
    </div>

    <!-- NAVIGATION TABS -->
    <div class="nav-tabs">
        <button class="nav-tab active" onclick="switchTab('prices')" data-i18n="tab_prices">💰 Preços da Semana</button>
        <button class="nav-tab" onclick="switchTab('map')" data-i18n="tab_map">🗺️ Todos os Postos</button>
    </div>

    <!-- TAB 1: PREÇOS (Conteúdo anterior mantido) -->
    <div id="tab-prices" class="tab-content active">
        <div class="top-section">
            <div class="status-banner">
                <span class="tag-awaiting" data-i18n="awaiting_tag">● A AGUARDAR JORAM DE SEXTA</span>
                <h2 data-i18n="new_prices_msg">Novos preços entram em vigor segunda-feira às 00:00</h2>
                <p data-i18n="week_info">Semana atual: 14 dez – 20 dez • Próxima semana começa 21 dez 2026</p>
            </div>
            <div class="countdown">
                <div class="cd-box"><div class="cd-num">{cd['d']}</div><div class="cd-label" data-i18n="days">DIAS</div></div>
                <div class="cd-box"><div class="cd-num">{cd['h']}</div><div class="cd-label" data-i18n="hours">HORAS</div></div>
                <div class="cd-box"><div class="cd-num">{cd['m']}</div><div class="cd-label" data-i18n="mins">MIN</div></div>
                <div class="cd-box"><div class="cd-num">{cd['s']}</div><div class="cd-label" data-i18n="secs">SEG</div></div>
            </div>
        </div>

        <div class="section-title" data-i18n="joram_title">Preços Teto Regionais (Obrigatórios)</div>
        <div class="grid-cards">
            <div class="fuel-card">
                <div class="card-top"><div><div class="f-name" data-i18n="g95">Gasolina IO95</div><div class="f-sub" data-i18n="g95_sub">IO95 • Gasolina sem chumbo</div></div><div class="badge-wait" data-i18n="awaiting_badge">⏳ A AGUARDAR SEXTA</div></div>
                <div class="price-row"><div class="p-col"><div class="p-label" data-i18n="current_week">Semana Atual</div><div class="p-val">€{joram['Unleaded 95']:.3f}<span class="p-unit">/L</span></div></div><div class="arrow">→</div><div class="p-col"><div class="p-label" data-i18n="next_week">A partir de segunda</div><div class="p-next">—</div></div></div>
                <div class="card-footer"><span data-i18n="pub_fri">Publicado sexta</span><span data-i18n="vat_inc">IVA incluído (Madeira)</span></div>
            </div>
            <div class="fuel-card">
                <div class="card-top"><div><div class="f-name" data-i18n="diesel">Gasóleo Rodoviário</div><div class="f-sub" data-i18n="diesel_sub">B7 • Gasóleo simples</div></div><div class="badge-wait" data-i18n="awaiting_badge">⏳ A AGUARDAR SEXTA</div></div>
                <div class="price-row"><div class="p-col"><div class="p-label" data-i18n="current_week">Semana Atual</div><div class="p-val">€{joram['Road Diesel']:.3f}<span class="p-unit">/L</span></div></div><div class="arrow">→</div><div class="p-col"><div class="p-label" data-i18n="next_week">A partir de segunda</div><div class="p-next">—</div></div></div>
                <div class="card-footer"><span data-i18n="pub_fri">Publicado sexta</span><span data-i18n="vat_inc">IVA incluído (Madeira)</span></div>
            </div>
            <div class="fuel-card">
                <div class="card-top"><div><div class="f-name" data-i18n="marked">Gasóleo Colorido</div><div class="f-sub" data-i18n="marked_sub">Agrícola / Marítimo</div></div><div class="badge-wait" data-i18n="awaiting_badge">⏳ A AGUARDAR SEXTA</div></div>
                <div class="price-row"><div class="p-col"><div class="p-label" data-i18n="current_week">Semana Atual</div><div class="p-val">€{joram['Marked Diesel']:.3f}<span class="p-unit">/L</span></div></div><div class="arrow">→</div><div class="p-col"><div class="p-label" data-i18n="next_week">A partir de segunda</div><div class="p-next">—</div></div></div>
                <div class="card-footer"><span data-i18n="pub_fri">Publicado sexta</span><span data-i18n="vat_inc">IVA incluído (Madeira)</span></div>
            </div>
        </div>

        <div class="section-title" data-i18n="market_title">Preços de Mercado (Nacional)</div>
        <div class="market-grid">
            <div class="market-card"><div class="m-name" data-i18n="add95">Gasolina 95 Aditivada</div><div class="m-price">€{market['Unleaded 95 Add']:.3f}/L</div><div class="m-tag" data-i18n="national_avg">Média Nacional DGEG</div></div>
            <div class="market-card"><div class="m-name" data-i18n="g98">Gasolina 98</div><div class="m-price">€{market['Unleaded 98']:.3f}/L</div><div class="m-tag" data-i18n="national_avg">Média Nacional DGEG</div></div>
            <div class="market-card"><div class="m-name" data-i18n="add_diesel">Gasóleo Aditivado</div><div class="m-price">€{market['Diesel Add']:.3f}/L</div><div class="m-tag" data-i18n="national_avg">Média Nacional DGEG</div></div>
        </div>

        <div class="bottom-grid">
            <div class="panel">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <div class="panel-title" data-i18n="calc_title">Calculadora de Poupança</div>
                    <span id="sim-fuel-type" style="color:#38bdf8; font-weight:700; font-size:0.9rem;">MADEIRA</span>
                </div>
                <div class="panel-desc" data-i18n="calc_desc">Compare o custo de atestar antes da meia-noite de domingo vs. segunda-feira.</div>
                <div class="calc-tabs" id="fuel-tabs">
                    <div class="tab active" data-key="Unleaded 95" data-price="{joram['Unleaded 95']}">Gasolina 95</div>
                    <div class="tab" data-key="Road Diesel" data-price="{joram['Road Diesel']}">Gasóleo</div>
                    <div class="tab" data-key="Marked Diesel" data-price="{joram['Marked Diesel']}">Colorido</div>
                    <div class="tab" data-key="Unleaded 95 Add" data-price="{market['Unleaded 95 Add']}">95 Aditivada</div>
                    <div class="tab" data-key="Unleaded 98" data-price="{market['Unleaded 98']}">Gasolina 98</div>
                    <div class="tab" data-key="Diesel Add" data-price="{market['Diesel Add']}">Diesel Aditivado</div>
                </div>
                <div class="slider-container">
                    <div class="slider-labels"><span data-i18n="liters_label">Litros a abastecer</span><span id="vol-display" class="slider-val">45 L</span></div>
                    <input type="range" id="vol-slider" min="10" max="100" value="45">
                </div>
                <div class="result-box">
                    <div><div class="res-lbl" data-i18n="cost_today">Custo hoje (atual)</div><div class="res-val" id="cost-today">€{(joram['Unleaded 95'] * 45):.2f}</div></div>
                    <div style="text-align:right;"><div class="res-lbl" data-i18n="cost_next">Custo segunda (novo)</div><div class="res-val empty">—</div></div>
                </div>
            </div>
            <div class="panel">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
                    <div class="panel-title" data-i18n="chart_title">Evolução 12 Semanas na Madeira (€/L)</div>
                    <span style="color:#64748b; font-size:0.8rem;">28 set – 14 dez 2026</span>
                </div>
                <div class="chart-placeholder" data-i18n="chart_msg">Gráfico disponível após 2 semanas de histórico automático</div>
            </div>
        </div>
    </div>

    <!-- TAB 2: MAPA E POSTOS -->
    <div id="tab-map" class="tab-content">
        <div class="filters">
            <button class="filter-btn active" onclick="filterStations('ALL')">Todos</button>
            <button class="filter-btn" onclick="filterStations('GALP')">Galp</button>
            <button class="filter-btn" onclick="filterStations('BP')">BP</button>
            <button class="filter-btn" onclick="filterStations('REPSOL')">Repsol</button>
        </div>
        <div id="map-container"></div>
        <div class="station-list" id="station-list"></div>
    </div>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script>
        // --- TRADUÇÃO ---
        const translations = {{
            pt: {{ title: "Combustíveis Madeira", subtitle: "Preços Máximos Oficiais JORAM • Região Autónoma da Madeira",
                  download: "Instalar App", awaiting_tag: "● A AGUARDAR JORAM DE SEXTA", new_prices_msg: "Novos preços entram em vigor segunda-feira às 00:00",
                  week_info: "Semana atual: 14 dez – 20 dez • Próxima semana começa 21 dez 2026", days: "DIAS", hours: "HORAS", mins: "MIN", secs: "SEG",
                  joram_title: "Preços Teto Regionais (Obrigatórios)", market_title: "Preços de Mercado (Nacional)",
                  g95: "Gasolina IO95", g95_sub: "IO95 • Gasolina sem chumbo", diesel: "Gasóleo Rodoviário", diesel_sub: "B7 • Gasóleo simples",
                  marked: "Gasóleo Colorido", marked_sub: "Agrícola / Marítimo", awaiting_badge: "⏳ A AGUARDAR SEXTA",
                  current_week: "Semana Atual", next_week: "A partir de segunda", pub_fri: "Publicado sexta", vat_inc: "IVA incluído (Madeira)",
                  national_avg: "Média Nacional DGEG", add95: "Gasolina 95 Aditivada", g98: "Gasolina 98", add_diesel: "Gasóleo Aditivado",
                  calc_title: "Calculadora de Poupança", calc_desc: "Compare o custo de atestar antes da meia-noite de domingo vs. segunda-feira.",
                  liters_label: "Litros a abastecer", cost_today: "Custo hoje (atual)", cost_next: "Custo segunda (novo)",
                  chart_title: "Evolução 12 Semanas na Madeira (€/L)", chart_msg: "Gráfico disponível após 2 semanas de histórico automático",
                  tab_prices: "💰 Preços da Semana", tab_map: "🗺️ Todos os Postos" }},
            en: {{ title: "Madeira Fuel Tracker", subtitle: "Official JORAM Regulated Prices • Autonomous Region of Madeira",
                  download: "Download App", awaiting_tag: "● AWAITING FRIDAY'S JORAM", new_prices_msg: "New prices take effect Monday at 00:00 WET",
                  week_info: "Current week: Dec 14 – 20 • Next week starts Dec 21, 2026", days: "DAYS", hours: "HRS", mins: "MIN", secs: "SEC",
                  joram_title: "Regional Capped Prices (Mandatory)", market_title: "Market Prices (National)",
                  g95: "Unleaded IO95", g95_sub: "IO95 • Unleaded Petrol", diesel: "Road Diesel", diesel_sub: "B7 • Standard Diesel",
                  marked: "Marked Diesel", marked_sub: "Agricultural / Marine", awaiting_badge: "⏳ AWAITING FRIDAY",
                  current_week: "Current Week", next_week: "From Monday", pub_fri: "Published Friday", vat_inc: "VAT incl. (Madeira)",
                  national_avg: "National Average DGEG", add95: "Unleaded 95 Additive", g98: "Unleaded 98", add_diesel: "Diesel Additive",
                  calc_title: "Fill-Up Savings Calculator", calc_desc: "Compare filling up before Sunday midnight vs. waiting until Monday.",
                  liters_label: "Tank Volume", cost_today: "Cost Today (Current)", cost_next: "Cost Monday (Next)",
                  chart_title: "12-Week Madeira Price Trend (€/L)", chart_msg: "Chart available after 2 weeks of automatic history",
                  tab_prices: "💰 Weekly Prices", tab_map: "🗺️ All Stations" }}
        }};
        let currentLang = 'pt';
        function toggleLang() {{
            currentLang = currentLang === 'pt' ? 'en' : 'pt';
            document.getElementById('lang-btn').innerText = currentLang === 'pt' ? '🇬🇧 EN' : '🇵🇹 PT';
            document.documentElement.lang = currentLang;
            document.querySelectorAll('[data-i18n]').forEach(el => {{ if(translations[currentLang][el.getAttribute('data-i18n')]) el.innerText = translations[currentLang][el.getAttribute('data-i18n')]; }});
        }}

        // --- NAVEGAÇÃO ENTRE SEPARADORES ---
        function switchTab(tabName) {{
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
            document.getElementById('tab-' + tabName).classList.add('active');
            event.target.classList.add('active');
            if(tabName === 'map' && !window.mapInitialized) initMap();
        }}

        // --- CALCULADORA ---
        const slider = document.getElementById('vol-slider');
        const display = document.getElementById('vol-display');
        const costDisplay = document.getElementById('cost-today');
        const fuelTypeDisplay = document.getElementById('sim-fuel-type');
        const tabs = document.querySelectorAll('#fuel-tabs .tab');
        let currentPrice = {joram['Unleaded 95']};
        function updateCost() {{ const val = slider.value; display.innerText = val + ' L'; costDisplay.innerText = '€' + (val * currentPrice).toFixed(2); }}
        slider.addEventListener('input', updateCost);
        tabs.forEach(tab => {{ tab.addEventListener('click', () => {{ tabs.forEach(t => t.classList.remove('active')); tab.classList.add('active'); currentPrice = parseFloat(tab.dataset.price); fuelTypeDisplay.innerText = (tab.dataset.key.includes('Add') || tab.dataset.key === 'Unleaded 98') ? (currentLang==='pt'?'NACIONAL':'NATIONAL') : 'MADEIRA'; updateCost(); }}); }});

        // --- MAPA LEAFLET ---
        const stationsData = {json.dumps(MOCK_STATIONS)};
        let map, markersLayer;
        window.mapInitialized = false;

        function initMap() {{
            if(window.mapInitialized) return;
            map = L.map('map-container').setView([32.7, -16.9], 10);
            L.tileLayer('https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{ attribution: '&copy; OpenStreetMap &copy; CARTO' }}).addTo(map);
            markersLayer = L.layerGroup().addTo(map);
            renderStations('ALL');
            window.mapInitialized = true;
        }}

        function getBrandColor(brand) {{ return brand === 'GALP' ? '#eab308' : brand === 'BP' ? '#2563eb' : '#ef4444'; }}
        
        function renderStations(filter) {{
            markersLayer.clearLayers();
            const listEl = document.getElementById('station-list');
            listEl.innerHTML = '';
            
            const filtered = filter === 'ALL' ? stationsData : stationsData.filter(s => s.brand === filter);
            
            filtered.forEach(s => {{
                // Marker no mapa
                const marker = L.marker([s.lat, s.lng], {{ icon: L.divIcon({{ className: 'custom-marker', html: `<div style="background:${getBrandColor(s.brand)};width:12px;height:12px;border-radius:50%;border:2px solid white;"></div>`, iconSize: [12,12] }}) }});
                marker.bindPopup(`<b>${s.name}</b><br>${s.brand}<br>95: €${s.fuels['95']} | D: €${s.fuels['D']}`);
                markersLayer.addLayer(marker);
                
                // Item na lista
                const item = document.createElement('div');
                item.className = 'station-item';
                item.innerHTML = `<div><div class="s-brand" style="color:${getBrandColor(s.brand)}">${s.brand}</div><div class="s-name">${s.name}</div></div><div class="s-price">95: €${s.fuels['95']}</div>`;
                item.onclick = () => {{ map.setView([s.lat, s.lng], 14); marker.openPopup(); }};
                listEl.appendChild(item);
            }});
        }}

        function filterStations(brand) {{
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            event.target.classList.add('active');
            renderStations(brand);
        }}
    </script>
</body>
</html>
"""

st.components.v1.html(html_content, height=1400, scrolling=False)
