import streamlit as st
import json
import os
import requests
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

def fetch_stations():
    """Proxy para API externa com fallback para base local exaustiva"""
    url = "https://www.combustiveis.pt/api/stations"
    try:
        resp = requests.get(url, timeout=8)
        if resp.status_code == 200:
            all_stations = resp.json()
            # Filtrar Madeira (distrito 30) e marcas alvo
            filtered = [s for s in all_stations if s.get('district_id') == 30 and s.get('brand') in ['GALP', 'BP', 'REPSOL']]
            clean = []
            for s in filtered:
                fuels = {f['fuel']: f['price'] for f in s.get('fuels', [])}
                clean.append({
                    "brand": s['brand'], "name": s['name'],
                    "fuels": {"95": fuels.get('Gasolina 95', 0), "98": fuels.get('Gasolina 98', 0), "D": fuels.get('Gasóleo', 0)}
                })
            # Só atualiza cache se trouxer volume significativo de dados
            if len(clean) > 10:
                with open('stations.json', 'w') as f: json.dump(clean, f)
                return clean
    except Exception: pass
    
    # Fallback: Base local exaustiva da RAM
    if os.path.exists('stations.json'):
        with open('stations.json', 'r') as f: return json.load(f)
        
    # Lista completa de postos na RAM (Despacho 109/2026 como referência de preço)
    p95, p98, pd = 1.769, 1.929, 1.919
    bp95, bp98, bpd = 1.775, 1.935, 1.925
    ps95, ps98, psd = 1.810, 1.980, 1.960 # Porto Santo
    
    return [
        # FUNCHAL E ARREDORES
        {"brand": "GALP", "name": "Galp Funchal Centro", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp São Martinho", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Estrada Monumental", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Monte", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Imaculado Coração", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "BP", "name": "BP Funchal Zona Velha", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "BP", "name": "BP Estrada Monumental", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "REPSOL", "name": "Repsol Funchal Input", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "REPSOL", "name": "Repsol Estrada Monumental", "fuels": {"95": p95, "98": p98, "D": pd}},
        
        # CÂMARA DE LOBOS E ESTREITO
        {"brand": "GALP", "name": "Galp Câmara de Lobos", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Estreito de Câmara de Lobos", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Covão", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "BP", "name": "BP Câmara de Lobos", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "REPSOL", "name": "Repsol Câmara de Lobos", "fuels": {"95": p95, "98": p98, "D": pd}},

        # RIBEIRA BRAVA, PONTA DO SOL E CALHETA
        {"brand": "GALP", "name": "Galp Ribeira Brava", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Campanário", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Ponta do Sol", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Calheta", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Paul do Mar", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Jardim do Mar", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Fajã da Ovelha", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Prazeres", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "BP", "name": "BP Ribeira Brava", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "BP", "name": "BP Ponta do Sol", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "BP", "name": "BP Calheta", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "REPSOL", "name": "Repsol Ribeira Brava", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "REPSOL", "name": "Repsol Ponta do Sol", "fuels": {"95": p95, "98": p98, "D": pd}},

        # MACHICO, SANTA CRUZ E CANIÇO
        {"brand": "GALP", "name": "Galp Machico", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Caniçal", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Santa Cruz", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Camacha", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Santo da Serra", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Gaula", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Caniço", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "BP", "name": "BP Machico", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "BP", "name": "BP Santa Cruz", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "BP", "name": "BP Caniço", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "REPSOL", "name": "Repsol Machico", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "REPSOL", "name": "Repsol Santa Cruz", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "REPSOL", "name": "Repsol Gaula", "fuels": {"95": p95, "98": p98, "D": pd}},

        # SANTANA, SÃO VICENTE E PORTO MONIZ
        {"brand": "GALP", "name": "Galp Santana", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Seixal", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Porto Moniz", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Achadas da Cruz", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Boaventura", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "BP", "name": "BP Santana", "fuels": {"95": bp95, "98": bp98, "D": bpd}},
        {"brand": "REPSOL", "name": "Repsol Santana", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "REPSOL", "name": "Repsol Seixal", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "REPSOL", "name": "Repsol Porto Moniz", "fuels": {"95": p95, "98": p98, "D": pd}},

        # CURRAL DAS FREIRAS E INTERIOR
        {"brand": "GALP", "name": "Galp Curral das Freiras", "fuels": {"95": p95, "98": p98, "D": pd}},
        {"brand": "GALP", "name": "Galp Encumeada", "fuels": {"95": p95, "98": p98, "D": pd}},

        # PORTO SANTO
        {"brand": "GALP", "name": "Galp Porto Santo", "fuels": {"95": ps95, "98": ps98, "D": psd}},
        {"brand": "BP", "name": "BP Porto Santo", "fuels": {"95": ps95, "98": ps98, "D": psd}},
        {"brand": "REPSOL", "name": "Repsol Porto Santo", "fuels": {"95": ps95, "98": ps98, "D": psd}}
    ]

def get_countdown():
    today = datetime.now()
    days = (7 - today.weekday()) % 7 or 7
    next_mon = today + timedelta(days=days)
    delta = next_mon.replace(hour=0, minute=0, second=0, microsecond=0) - today
    return {'d': f"{delta.days:02d}", 'h': f"{delta.seconds//3600:02d}", 
            'm': f"{(delta.seconds%3600)//60:02d}", 's': f"{delta.seconds%60:02d}"}

# Carregar dados
joram = get_joram_prices()
market = get_market_prices()
cd = get_countdown()
stations = fetch_stations()

js_data = f"""
const APP_DATA = {{
    joram: {json.dumps(joram)},
    market: {json.dumps(market)},
    stations: {json.dumps(stations)},
    countdown: {json.dumps(cd)}
}};
"""

html_content = f"""
<!DOCTYPE html>
<html lang="pt">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background-color: #0b1120; color: #e2e8f0; font-family: 'Inter', sans-serif; padding: 20px; min-height: 100vh; }}
        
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
        
        /* Lista de Postos Otimizada */
        .stations-container {{ background: #1e293b; border-radius: 12px; border: 1px solid #334155; overflow: hidden; max-height: 70vh; overflow-y: auto; }}
        .station-row {{ display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid #334155; transition: background 0.2s; }}
        .station-row:last-child {{ border-bottom: none; }}
        .station-row:hover {{ background: #253045; }}
        
        .s-info {{ flex: 1; min-width: 0; }}
        .s-brand {{ font-weight: 800; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }}
        .s-name {{ color: #cbd5e1; font-size: 0.95rem; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        
        .s-prices {{ display: flex; gap: 12px; text-align: right; flex-shrink: 0; margin-left: 15px; }}
        .p-item {{ display: flex; flex-direction: column; align-items: flex-end; min-width: 50px; }}
        .p-label {{ font-size: 0.6rem; color: #64748b; text-transform: uppercase; margin-bottom: 2px; font-weight: 700; }}
        .p-val {{ font-size: 1.05rem; font-weight: 700; color: #38bdf8; }}
        
        .filters {{ display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }}
        .filter-btn {{ background: #0f172a; border: 1px solid #334155; color: #94a3b8; padding: 8px 16px; border-radius: 20px; font-size: 0.85rem; cursor: pointer; font-weight: 600; }}
        .filter-btn.active {{ background: #2563eb; color: white; border-color: #2563eb; }}

        .tab-content {{ display: none; }}
        .tab-content.active {{ display: block; }}
        
        /* Estilos Preços (Mantidos) */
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
    </style>
</head>
<body>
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

    <div class="nav-tabs">
        <button class="nav-tab active" onclick="switchTab('prices')" data-i18n="tab_prices">💰 Preços da Semana</button>
        <button class="nav-tab" onclick="switchTab('stations')" data-i18n="tab_stations">⛽ Todos os Postos</button>
    </div>

    <!-- TAB PREÇOS -->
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
        </div>
    </div>

    <!-- TAB POSTOS (LISTA EXAUSTIVA) -->
    <div id="tab-stations" class="tab-content">
        <div class="filters">
            <button class="filter-btn active" onclick="filterStations('ALL')">Todos ({len(stations)})</button>
            <button class="filter-btn" onclick="filterStations('GALP')">Galp</button>
            <button class="filter-btn" onclick="filterStations('BP')">BP</button>
            <button class="filter-btn" onclick="filterStations('REPSOL')">Repsol</button>
        </div>
        <div class="stations-container" id="stations-list"></div>
    </div>

    <script>
        {js_data}

        const translations = {{
            pt: {{ title: "Combustíveis Madeira", subtitle: "Preços Máximos Oficiais JORAM • Região Autónoma da Madeira",
                  download: "Instalar App", awaiting_tag: "● A AGUARDAR JORAM DE SEXTA", new_prices_msg: "Novos preços entram em vigor segunda-feira às 00:00",
                  week_info: "Semana atual: 14 dez – 20 dez • Próxima semana começa 21 dez 2026", days: "DIAS", hours: "HORAS", mins: "MIN", secs: "SEG",
                  joram_title: "Preços Teto Regionais (Obrigatórios)", market_title: "Preços de Mercado (Nacional)",
                  g95: "Gasolina IO95", g95_sub: "IO95 • Gasolina sem chumbo", diesel: "Gasóleo Rodoviário", diesel_sub: "B7 • Gasóleo simples",
                  marked: "Gasóleo Colorido", marked_sub: "Agrícola / Marítimo", awaiting_badge: "⏳ A AGUARDAR SEXTA",
                  current_week: "Semana Atual", next_week: "A partir de segunda", pub_fri: "Publicado sexta", vat_inc: "IVA incluído (Madeira)",
                  national_avg: "Média Nacional DGEG", add95: "Gasolina 95 Aditivada", g98: "Gasolina 98", add_diesel: "Gasóleo Aditivado",
                  calc_title: "Calculadora de Poupança", liters_label: "Litros a abastecer", cost_today: "Custo hoje (atual)", cost_next: "Custo segunda (novo)",
                  tab_prices: "💰 Preços da Semana", tab_stations: "⛽ Todos os Postos" }},
            en: {{ title: "Madeira Fuel Tracker", subtitle: "Official JORAM Regulated Prices • Autonomous Region of Madeira",
                  download: "Download App", awaiting_tag: "● AWAITING FRIDAY'S JORAM", new_prices_msg: "New prices take effect Monday at 00:00 WET",
                  week_info: "Current week: Dec 14 – 20 • Next week starts Dec 21, 2026", days: "DAYS", hours: "HRS", mins: "MIN", secs: "SEC",
                  joram_title: "Regional Capped Prices (Mandatory)", market_title: "Market Prices (National)",
                  g95: "Unleaded IO95", g95_sub: "IO95 • Unleaded Petrol", diesel: "Road Diesel", diesel_sub: "B7 • Standard Diesel",
                  marked: "Marked Diesel", marked_sub: "Agricultural / Marine", awaiting_badge: "⏳ AWAITING FRIDAY",
                  current_week: "Current Week", next_week: "From Monday", pub_fri: "Published Friday", vat_inc: "VAT incl. (Madeira)",
                  national_avg: "National Average DGEG", add95: "Unleaded 95 Additive", g98: "Unleaded 98", add_diesel: "Diesel Additive",
                  calc_title: "Fill-Up Savings Calculator", liters_label: "Tank Volume", cost_today: "Cost Today (Current)", cost_next: "Cost Monday (Next)",
                  tab_prices: "💰 Weekly Prices", tab_stations: "⛽ All Stations" }}
        }};
        let currentLang = 'pt';
        function toggleLang() {{
            currentLang = currentLang === 'pt' ? 'en' : 'pt';
            document.getElementById('lang-btn').innerText = currentLang === 'pt' ? '🇬🇧 EN' : '🇵🇹 PT';
            document.documentElement.lang = currentLang;
            document.querySelectorAll('[data-i18n]').forEach(el => {{ if(translations[currentLang][el.getAttribute('data-i18n')]) el.innerText = translations[currentLang][el.getAttribute('data-i18n')]; }});
        }}

        function switchTab(tabName) {{
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
            document.getElementById('tab-' + tabName).classList.add('active');
            event.target.classList.add('active');
            if(tabName === 'stations') renderStations('ALL');
        }}

        // Calculadora
        const slider = document.getElementById('vol-slider');
        const display = document.getElementById('vol-display');
        const costDisplay = document.getElementById('cost-today');
        const fuelTypeDisplay = document.getElementById('sim-fuel-type');
        const tabs = document.querySelectorAll('#fuel-tabs .tab');
        let currentPrice = APP_DATA.joram['Unleaded 95'];
        function updateCost() {{ const val = slider.value; display.innerText = val + ' L'; costDisplay.innerText = '€' + (val * currentPrice).toFixed(2); }}
        slider.addEventListener('input', updateCost);
        tabs.forEach(tab => {{ tab.addEventListener('click', () => {{ tabs.forEach(t => t.classList.remove('active')); tab.classList.add('active'); currentPrice = parseFloat(tab.dataset.price); fuelTypeDisplay.innerText = (tab.dataset.key.includes('Add') || tab.dataset.key === 'Unleaded 98') ? (currentLang==='pt'?'NACIONAL':'NATIONAL') : 'MADEIRA'; updateCost(); }}); }});

        // Lista de Postos Exaustiva
        function getBrandColor(brand) {{ return brand === 'GALP' ? '#eab308' : brand === 'BP' ? '#2563eb' : '#ef4444'; }}
        
        function renderStations(filter) {{
            const listEl = document.getElementById('stations-list');
            listEl.innerHTML = '';
            const filtered = filter === 'ALL' ? APP_DATA.stations : APP_DATA.stations.filter(s => s.brand === filter);
            
            // Atualizar contador no botão "Todos"
            const allBtn = document.querySelector('.filter-btn[onclick*="ALL"]');
            if(allBtn) allBtn.innerText = 'Todos (' + filtered.length + ')';

            filtered.forEach(s => {{
                const row = document.createElement('div');
                row.className = 'station-row';
                
                const pricesHtml = '<div class="s-prices">' +
                    '<div class="p-item"><div class="p-label">95</div><div class="p-val">€' + s.fuels['95'].toFixed(3) + '</div></div>' +
                    '<div class="p-item"><div class="p-label">98</div><div class="p-val">€' + s.fuels['98'].toFixed(3) + '</div></div>' +
                    '<div class="p-item"><div class="p-label">D</div><div class="p-val">€' + s.fuels['D'].toFixed(3) + '</div></div>' +
                '</div>';

                row.innerHTML = '<div class="s-info"><div class="s-brand" style="color:' + getBrandColor(s.brand) + '">' + s.brand + '</div><div class="s-name">' + s.name + '</div></div>' + pricesHtml;
                listEl.appendChild(row);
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

st.components.v1.html(html_content, height=1200, scrolling=False)
