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
        .tab {{ background-color: #0f172a; border: 1px solid #334155; color: #94a3b8; padding: 8px 14px; border-radius: 6px; font-size
