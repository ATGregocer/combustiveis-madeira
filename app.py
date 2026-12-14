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

joram = get_joram_prices()
market = get_market_prices()
cd = get_countdown()

# --- INTERFACE COM TRADUÇÃO E DOWNLOAD APK ---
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
        .btn-lang:hover {{ background-color: #334155; color: white; }}
        .btn-download {{ background-color: #10b981; color: white; }}
        .btn-download:hover {{ background-color: #059669; }}
        .badge-dispatch {{ background-color: #2563eb; color: white; padding: 8px 16px; border-radius: 6px; font-weight: 600; font-size: 0.9rem; }}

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
                <div class="tab active" data-key="Unleaded 95" data-price="{joram['Unleaded 95']}" data-i18n-tab="g95_short">Gasolina 95</div>
                <div class="tab" data-key="Road Diesel" data-price="{joram['Road Diesel']}" data-i18n-tab="diesel_short">Gasóleo</div>
                <div class="tab" data-key="Marked Diesel" data-price="{joram['Marked Diesel']}" data-i18n-tab="marked_short">Colorido</div>
                <div class="tab" data-key="Unleaded 95 Add" data-price="{market['Unleaded 95 Add']}" data-i18n-tab="add95_short">95 Aditivada</div>
                <div class="tab" data-key="Unleaded 98" data-price="{market['Unleaded 98']}" data-i18n-tab="g98_short">Gasolina 98</div>
                <div class="tab" data-key="Diesel Add" data-price="{market['Diesel Add']}" data-i18n-tab="add_diesel_short">Diesel Aditivado</div>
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

    <script>
        const translations = {{
            pt: {{
                title: "Combustíveis Madeira", subtitle: "Preços Máximos Oficiais JORAM • Região Autónoma da Madeira",
                download: "Instalar App", awaiting_tag: "● A AGUARDAR JORAM DE SEXTA",
                new_prices_msg: "Novos preços entram em vigor segunda-feira às 00:00",
                week_info: "Semana atual: 14 dez – 20 dez • Próxima semana começa 21 dez 2026",
                days: "DIAS", hours: "HORAS", mins: "MIN", secs: "SEG",
                joram_title: "Preços Teto Regionais (Obrigatórios)", market_title: "Preços de Mercado (Nacional)",
                g95: "Gasolina IO95", g95_sub: "IO95 • Gasolina sem chumbo", diesel: "Gasóleo Rodoviário",
                diesel_sub: "B7 • Gasóleo simples", marked: "Gasóleo Colorido", marked_sub: "Agrícola / Marítimo",
                awaiting_badge: "⏳ A AGUARDAR SEXTA", current_week: "Semana Atual", next_week: "A partir de segunda",
                pub_fri: "Publicado sexta", vat_inc: "IVA incluído (Madeira)", national_avg: "Média Nacional DGEG",
                add95: "Gasolina 95 Aditivada", g98: "Gasolina 98", add_diesel: "Gasóleo Aditivado",
                calc_title: "Calculadora de Poupança", calc_desc: "Compare o custo de atestar antes da meia-noite de domingo vs. segunda-feira.",
                liters_label: "Litros a abastecer", cost_today: "Custo hoje (atual)", cost_next: "Custo segunda (novo)",
                chart_title: "Evolução 12 Semanas na Madeira (€/L)", chart_msg: "Gráfico disponível após 2 semanas de histórico automático",
                tabs: ["Gasolina 95", "Gasóleo", "Colorido", "95 Aditivada", "Gasolina 98", "Diesel Aditivado"]
            }},
            en: {{
                title: "Madeira Fuel Tracker", subtitle: "Official JORAM Regulated Prices • Autonomous Region of Madeira",
                download: "Download App", awaiting_tag: "● AWAITING FRIDAY'S JORAM",
                new_prices_msg: "New prices take effect Monday at 00:00 WET",
                week_info: "Current week: Dec 14 – 20 • Next week starts Dec 21, 2026",
                days: "DAYS", hours: "HRS", mins: "MIN", secs: "SEC",
                joram_title: "Regional Capped Prices (Mandatory)", market_title: "Market Prices (National)",
                g95: "Unleaded IO95", g95_sub: "IO95 • Unleaded Petrol", diesel: "Road Diesel",
                diesel_sub: "B7 • Standard Diesel", marked: "Marked Diesel", marked_sub: "Agricultural / Marine",
                awaiting_badge: "⏳ AWAITING FRIDAY", current_week: "Current Week", next_week: "From Monday",
                pub_fri: "Published Friday", vat_inc: "VAT incl. (Madeira)", national_avg: "National Average DGEG",
                add95: "Unleaded 95 Additive", g98: "Unleaded 98", add_diesel: "Diesel Additive",
                calc_title: "Fill-Up Savings Calculator", calc_desc: "Compare filling up before Sunday midnight vs. waiting until Monday.",
                liters_label: "Tank Volume", cost_today: "Cost Today (Current)", cost_next: "Cost Monday (Next)",
                chart_title: "12-Week Madeira Price Trend (€/L)", chart_msg: "Chart available after 2 weeks of automatic history",
                tabs: ["Unleaded 95", "Diesel", "Marked", "95 Additive", "Unleaded 98", "Diesel Additive"]
            }}
        }};

        let currentLang = 'pt';
        function toggleLang() {{
            currentLang = currentLang === 'pt' ? 'en' : 'pt';
            document.getElementById('lang-btn').innerText = currentLang === 'pt' ? '🇬🇧 EN' : '🇵🇹 PT';
            document.documentElement.lang = currentLang;
            
            // Update static texts
            document.querySelectorAll('[data-i18n]').forEach(el => {{
                const key = el.getAttribute('data-i18n');
                if (translations[currentLang][key]) el.innerText = translations[currentLang][key];
            }});
            
            // Update tabs
            const tabEls = document.querySelectorAll('.tab');
            tabEls.forEach((tab, index) => {{
                if (translations[currentLang].tabs[index]) tab.innerText = translations[currentLang].tabs[index];
            }});
        }}

        // Calculator Logic
        const slider = document.getElementById('vol-slider');
        const display = document.getElementById('vol-display');
        const costDisplay = document.getElementById('cost-today');
        const fuelTypeDisplay = document.getElementById('sim-fuel-type');
        const tabs = document.querySelectorAll('.tab');
        let currentPrice = {joram['Unleaded 95']};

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
                const isNational = tab.dataset.key.includes('Add') || tab.dataset.key === 'Unleaded 98';
                fuelTypeDisplay.innerText = isNational ? (currentLang==='pt'?'NACIONAL':'NATIONAL') : (currentLang==='pt'?'MADEIRA':'MADEIRA');
                updateCost();
            }});
        }});
    </script>
</body>
</html>
"""

st.components.v1.html(html_content, height=1300, scrolling=False)
