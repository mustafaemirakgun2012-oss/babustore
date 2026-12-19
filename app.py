from flask import Flask, request, jsonify, abort, session, redirect, send_file, make_response
import sqlite3, time, os, random, string, json, re, base64
import urllib.request, urllib.parse, urllib.error
import hashlib

app = Flask(__name__)
SECRET = "AZRAİLLUAKEY"
GAME   = "PUBG"

def token_for(key, serial):
    raw = f"{GAME}-{key}-{serial}-{SECRET}"
    return hashlib.md5(raw.encode()).hexdigest()

app.secret_key = os.urandom(24)
BASE_DIR = os.path.expanduser('~/mysite/')
DB_PATH = "/data/keys.db"
os.makedirs("/data", exist_ok=True)
CONFIG_PATH = os.path.join(BASE_DIR, 'config.json')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
os.makedirs(STATIC_DIR, exist_ok=True)

DEFAULT_CONFIG = {
    "server_url":"https://pubgkeyloginxsystem.pythonanywhere.com/connect",
    "admin_user":"Emirbaba", "admin_pass":"121212",
    "user_user":"Khaled", "user_pass":"123123",
    "admin_key_pass":"Emir2012o", "user_key_pass":"K3131",
    "user_path":"khaledÖzelPanel31", "admin_path":"Azrailbaba_panel31",
    "extra_users":[], "panic_mode":False,
    "latest_version": "4.2.0"
}

# ================= ESER SİTESİ AYARLARI =================
ESER_SITE_URL = "https://eserkeysite.pythonanywhere.com"

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
    response.headers['Access-Control-Max-Age'] = '86400'
    return response

@app.route('/', methods=['OPTIONS'])
@app.route('/connect', methods=['OPTIONS'])
@app.route('/api/loader/check', methods=['OPTIONS'])
@app.route('/api/download-file', methods=['OPTIONS'])
@app.route('/api/version', methods=['OPTIONS'])
@app.route('/feedback', methods=['OPTIONS'])
def handle_options(): return make_response('', 200)

I18N = {
    "tr": {
        "dash": "Panel", "mykeys": "Keylerim", "devices": "Cihazlar", "theme": "Tema",
        "settings": "Ayarlar", "logout": "Çıkış Yap", "logs": "Loglar",
    },
    "en": {
        "dash": "Panel", "mykeys": "My Keys", "devices": "Devices", "theme": "Theme",
        "settings": "Settings", "logout": "Logout", "logs": "Logs",
    }
}
I18N_JSON = json.dumps(I18N)

BASE_CSS = """
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, user-scalable=yes">
<meta name="theme-color" content="#05070d">
<link rel="icon" type="image/png" href="/favicon.ico">
<link rel="apple-touch-icon" href="/favicon.ico">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Orbitron:wght@700;900&display=swap" rel="stylesheet">
<style>
    :root{
        --accent-1:#ffffff; --accent-2:#a1a1aa;
        --accent-glow:rgba(255,255,255,.5); --accent-glow-2:rgba(161,161,170,.3);
        --bg:#030305; --txt:#f4f4f5; --muted:#71717a;
        --line:rgba(255,255,255,.08); --line-hi:rgba(255,255,255,.4);
        --ok:#10b981; --bad:#f43f5e; --warn:#f59e0b;
        --card-bg: rgba(15, 15, 20, 0.65);
        --glass-border: rgba(255, 255, 255, 0.06);
    }
    *{margin:0;padding:0;box-sizing:border-box;font-family:'Inter',system-ui,-apple-system,sans-serif;-webkit-tap-highlight-color:transparent}
    html,body{color:var(--txt);background:var(--bg);width:100%;min-height:100%}
    body{
        min-height:100vh;overflow-x:hidden;
        background-image:
            radial-gradient(ellipse 60% 50% at 15% 10%, var(--accent-glow-2) 0%, transparent 50%),
            radial-gradient(ellipse 60% 50% at 85% 90%, var(--accent-glow) 0%, transparent 50%),
            radial-gradient(ellipse 40% 30% at 50% 50%, var(--accent-glow-2) 0%, transparent 60%);
        background-attachment:fixed;
        -webkit-font-smoothing:antialiased;
        animation: bgBreath 8s ease-in-out infinite alternate;
    }
    @keyframes bgBreath {
        0% { background-size: 100% 100%; }
        100% { background-size: 110% 110%; }
    }
    .bg-grid {
        position: fixed; inset: 0; pointer-events: none; z-index: 0;
        background-image:
            linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 1px);
        background-size: 60px 60px;
        mask-image: radial-gradient(ellipse 70% 70% at 50% 50%, #000 20%, transparent 85%);
        -webkit-mask-image: radial-gradient(ellipse 70% 70% at 50% 50%, #000 20%, transparent 85%);
        animation: gridPan 30s linear infinite;
    }
    @keyframes gridPan { 0% { background-position: 0 0; } 100% { background-position: 60px 60px; } }
    @keyframes textShine { 0% { background-position: 0% center; } 100% { background-position: 200% center; } }
    @keyframes btnShine { 0% { background-position: 0% center; } 100% { background-position: 200% center; } }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 15px var(--accent-glow), inset 0 0 15px var(--accent-glow-2); }
        50% { box-shadow: 0 0 35px var(--accent-glow), 0 0 60px var(--accent-glow), inset 0 0 25px var(--accent-glow-2); }
    }
    @keyframes orbRotate { 100% { transform: rotate(360deg); } }
    @keyframes floatIn { from { opacity:0; transform:translateY(30px) scale(0.95); } to { opacity:1; transform:translateY(0) scale(1); } }
    @keyframes shimmer {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }

    a{color:var(--accent-1);text-decoration:none}
    button{font-family:inherit;cursor:pointer}
    input,select{font-family:inherit;-webkit-appearance:none;appearance:none}

    ::-webkit-scrollbar{width:8px;height:8px}
    ::-webkit-scrollbar-track{background:transparent}
    ::-webkit-scrollbar-thumb{background:linear-gradient(180deg, var(--accent-1), var(--accent-2));border-radius:8px;box-shadow: 0 0 10px var(--accent-glow)}
    ::-webkit-scrollbar-thumb:hover{background:var(--accent-1)}

    .panel-layout{display:flex;min-height:100vh;width:100%;position:relative;z-index:1}

    /* --- SIDEBAR --- */
    .sidebar{
        width:270px;flex-shrink:0;
        background: linear-gradient(180deg, rgba(8,8,12,0.92) 0%, rgba(3,3,5,0.95) 100%);
        backdrop-filter: blur(30px); -webkit-backdrop-filter: blur(30px);
        border-right:1px solid var(--glass-border);
        display:flex;flex-direction:column;
        padding:22px 14px;
        position:sticky;top:0;height:100vh;z-index:20;
        transition:transform .4s cubic-bezier(.4,0,.2,1);
        box-shadow: 8px 0 40px rgba(0,0,0,0.9), inset -1px 0 0 var(--accent-glow-2);
    }
    .brand{display:flex;align-items:center;gap:12px;margin-bottom:36px;padding:0 10px}
    .brand-icon{
        width:48px;height:48px;border-radius:15px;
        display:flex;align-items:center;justify-content:center;
        font-weight:900;font-size:22px;color:#000;
        background:linear-gradient(135deg, var(--accent-1), var(--accent-2), var(--accent-1));
        background-size:200% auto;
        animation: btnShine 4s linear infinite;
        box-shadow: 0 0 30px var(--accent-glow), 0 0 60px var(--accent-glow-2), inset 0 2px 8px rgba(255,255,255,0.6);
        transition: all 0.4s;
    }
    .brand-icon:hover { transform: scale(1.1) rotate(8deg); box-shadow: 0 0 50px var(--accent-glow), 0 0 80px var(--accent-glow); }
    .brand-name{
        font-family:'Orbitron',sans-serif;font-size:18px;font-weight:900;letter-spacing:2.5px;
        background:linear-gradient(90deg, #fff, var(--accent-1), var(--accent-2), #fff, var(--accent-1));
        background-size:300% auto; -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        animation: textShine 4s linear infinite;
        filter: drop-shadow(0 0 8px var(--accent-glow));
    }
    .brand-sub{font-size:10px;letter-spacing:3px;color:var(--muted);margin-top:2px;font-weight:700}

    .nav-item{
        display:flex;align-items:center;gap:14px;
        padding:14px 18px;border-radius:14px;
        color:var(--muted);font-size:14px;font-weight:600;
        cursor:pointer;margin-bottom:8px;
        border:1px solid transparent;
        transition:all .3s cubic-bezier(.25,.8,.25,1);
        position:relative;overflow:hidden;
    }
    .nav-item::before {
        content: ''; position: absolute; inset: 0;
        background: radial-gradient(circle at var(--x, 50%) var(--y, 50%), var(--accent-glow-2) 0%, transparent 50%);
        opacity: 0; transition: opacity 0.3s;
    }
    .nav-item:hover::before { opacity: 1; }
    .nav-item:hover { background:rgba(255,255,255,.04); color:#fff; transform:translateX(8px); border-color: var(--accent-glow-2); }
    .nav-item.active {
        background: linear-gradient(90deg, var(--accent-glow-2), transparent);
        color:#fff; border-color: var(--accent-glow);
        box-shadow: inset 0 0 20px var(--accent-glow-2), 0 0 20px var(--accent-glow-2);
    }
    .nav-item.active::before {
        content:''; position:absolute; left:0; top:20%; bottom:20%; width:4px;
        background: linear-gradient(180deg, var(--accent-1), var(--accent-2));
        border-radius: 0 4px 4px 0;
        box-shadow: 0 0 20px var(--accent-1), 0 0 40px var(--accent-glow);
        animation: pulseGlow 2s infinite;
    }
    .nav-badge{
        margin-left:auto;font-size:9px;font-weight:900;letter-spacing:1px;
        padding:4px 10px;border-radius:6px;
        background:linear-gradient(135deg, var(--accent-1), var(--accent-2));
        color:#000; box-shadow:0 0 15px var(--accent-glow);
    }

    /* --- MAIN CONTENT --- */
    .main-content{flex:1;padding:34px 40px;min-height:100vh;position:relative;z-index:5;overflow-y:auto;min-width:0}

    .header { margin-bottom:32px; padding-bottom:22px; border-bottom:1px solid var(--glass-border); position:relative; }
    .header::after {
        content:''; position:absolute; bottom:-1px; left:0; width:120px; height:2px;
        background: linear-gradient(90deg, var(--accent-1), transparent);
        box-shadow: 0 0 15px var(--accent-1);
    }
    .header h1{
        font-family:'Orbitron',sans-serif;font-size:28px;font-weight:900;letter-spacing:1.5px;
        background:linear-gradient(90deg, #fff, var(--accent-1), #fff);
        background-size:200% auto; -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        animation: textShine 5s linear infinite;
        filter: drop-shadow(0 0 15px var(--accent-glow-2));
    }
    .header p{color:var(--muted);font-size:13px;margin-top:6px}

    /* --- DASHBOARD CARDS --- */
    .dash-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:28px}
    .dash-card{
        background: var(--card-bg);
        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        border-radius: 20px; padding: 22px;
        position: relative; overflow: hidden;
        display: flex; flex-direction: column; justify-content: space-between;
        min-height: 150px;
        transition: all 0.45s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .dash-card::before {
        content: ''; position: absolute; inset: 0;
        background: linear-gradient(135deg, transparent 40%, var(--accent-glow-2) 50%, transparent 60%);
        opacity: 0; transition: opacity 0.4s;
        pointer-events: none;
    }
    .dash-card:hover::before { opacity: 1; }
    .dash-card:hover {
        transform: translateY(-8px) scale(1.03);
        border-color: var(--accent-1);
        box-shadow:
            0 25px 60px rgba(0,0,0,0.9),
            0 0 40px var(--accent-glow),
            inset 0 0 30px var(--accent-glow-2);
        background: rgba(25, 25, 35, 0.9);
    }
    .dash-card::after {
        content:''; position:absolute; top:0; left:0; right:0; height:3px;
        background: transparent; transition: 0.3s;
    }
    .dash-card.active::after { background: linear-gradient(90deg, transparent, #10b981, transparent); box-shadow: 0 0 25px #10b981; }
    .dash-card.banned::after { background: linear-gradient(90deg, transparent, #f43f5e, transparent); box-shadow: 0 0 25px #f43f5e; }
    .dash-card.expired::after { background: linear-gradient(90deg, transparent, #f59e0b, transparent); box-shadow: 0 0 25px #f59e0b; }
    .dash-card.total::after, .dash-card.device::after, .dash-card.usage::after, .dash-card.log::after {
        background: linear-gradient(90deg, transparent, var(--accent-1), transparent); box-shadow: 0 0 25px var(--accent-1);
    }

    .dash-card .dc-top{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px}
    .dash-card .dc-icon{
        width:46px;height:46px;border-radius:13px;display:flex;align-items:center;justify-content:center;
        font-size:23px; background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.12);
        box-shadow: inset 0 0 15px rgba(255,255,255,.08), 0 0 15px rgba(0,0,0,0.5);
        transition: 0.3s;
    }
    .dash-card:hover .dc-icon {
        transform: scale(1.1) rotate(-5deg);
        box-shadow: inset 0 0 25px var(--accent-glow-2), 0 0 25px var(--accent-glow-2);
    }
    .dash-card .dc-badge{padding:5px 10px;border-radius:6px;font-size:10px;font-weight:800;letter-spacing:1px;text-transform:uppercase}
    .dash-card .dc-badge.active{background:rgba(16,185,129,.15);color:#10b981;border:1px solid rgba(16,185,129,.3);box-shadow: 0 0 10px rgba(16,185,129,0.3)}
    .dash-card .dc-badge.banned{background:rgba(244,63,94,.15);color:#f43f5e;border:1px solid rgba(244,63,94,.3);box-shadow: 0 0 10px rgba(244,63,94,0.3)}
    .dash-card .dc-badge.expired{background:rgba(245,158,11,.15);color:#f59e0b;border:1px solid rgba(245,158,11,.3);box-shadow: 0 0 10px rgba(245,158,11,0.3)}
    .dash-card .dc-badge.total, .dash-card .dc-badge.device, .dash-card .dc-badge.usage, .dash-card .dc-badge.log{background:rgba(255,255,255,.1);color:#fff;border:1px solid rgba(255,255,255,.2);box-shadow: 0 0 10px var(--accent-glow-2)}

    .dash-card .dc-val{
        font-family:'Orbitron',sans-serif;font-size:36px;font-weight:900;color:#fff;
        line-height:1;margin-bottom:8px;
        text-shadow: 0 0 20px var(--accent-glow-2), 0 0 40px var(--accent-glow-2);
    }
    .dash-card .dc-lbl{color:var(--muted);font-size:11px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;}

    /* --- PANELS & FORMS --- */
    .panel {
        background: var(--card-bg); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border); border-radius: 22px;
        padding: 26px; margin-bottom: 24px;
        position: relative;
    }
    .panel::before {
        content:''; position:absolute; top:0; left:5%; right:5%; height:1px;
        background: linear-gradient(90deg, transparent, var(--accent-glow), transparent);
    }
    .gen-panel {
        background: linear-gradient(160deg, rgba(20,20,25,0.85), rgba(10,10,15,0.95));
        backdrop-filter: blur(20px); border: 1px solid var(--glass-border);
        border-radius: 22px; padding: 26px;
        box-shadow: 0 15px 40px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.05);
        position: relative; overflow: hidden;
    }
    .gen-panel::before {
        content:''; position:absolute; top:0; left:0; right:0; height:2px;
        background: linear-gradient(90deg, transparent, var(--accent-1), transparent);
        box-shadow: 0 0 15px var(--accent-1);
    }
    .gen-header { display:flex; align-items:center; gap:14px; margin-bottom:24px; border-bottom:1px solid var(--glass-border); padding-bottom:16px; }
    .gen-icon {
        width:50px; height:50px; border-radius:15px;
        display:flex; align-items:center; justify-content:center;
        font-size:24px;
        background: linear-gradient(135deg, var(--accent-glow-2), rgba(255,255,255,.03));
        border:1px solid var(--glass-border);
        box-shadow: 0 0 20px var(--accent-glow-2);
        animation: pulseGlow 3s infinite;
    }
    .gen-title h3 { font-size:18px; font-weight:800; color:#fff; letter-spacing:0.5px; }
    .gen-title p { font-size:12px; color:var(--muted); margin-top:3px; }

    .form-row-3 { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:16px; margin-bottom:24px; }
    .input-wrapper label { font-size:11px; color:var(--accent-1); font-weight:800; margin-bottom:8px; display:block; letter-spacing:1.5px; text-shadow: 0 0 10px var(--accent-glow); }
    .input-wrapper input {
        width:100%; background:rgba(0,0,0,0.7); border:1px solid var(--glass-border);
        border-radius:12px; padding:16px; color:#fff; font-size:15px; transition:all .3s;
        box-shadow: inset 0 2px 8px rgba(0,0,0,0.7);
        font-weight: 600;
    }
    .input-wrapper input:focus {
        border-color:var(--accent-1); outline:none;
        box-shadow: 0 0 0 4px var(--accent-glow-2), inset 0 2px 8px rgba(0,0,0,0.7), 0 0 25px var(--accent-glow-2);
        background:rgba(0,0,0,0.9);
    }

    .btn-generate {
        background: linear-gradient(135deg, var(--accent-1), var(--accent-2), var(--accent-1));
        background-size: 200% auto;
        animation: btnShine 4s linear infinite;
        color:#000; border:none; border-radius:14px; padding:18px;
        font-size:15px; font-weight:900; letter-spacing:2px; width:100%;
        display:flex; align-items:center; justify-content:center; gap:10px;
        transition:all .3s;
        box-shadow: 0 8px 25px var(--accent-glow-2), inset 0 1px 0 rgba(255,255,255,0.5);
        text-transform: uppercase;
        position: relative; overflow: hidden;
    }
    .btn-generate:hover {
        transform:translateY(-3px) scale(1.01);
        box-shadow: 0 15px 40px var(--accent-glow), inset 0 1px 0 rgba(255,255,255,0.6);
        filter: brightness(1.15);
    }
    .btn-generate:active { transform:translateY(0) scale(0.99); }
    .btn-generate-private {
        background: linear-gradient(135deg, #fbbf24, #f59e0b, #fbbf24);
        background-size: 200% auto;
        animation: btnShine 4s linear infinite;
        box-shadow: 0 8px 25px rgba(245,158,11,0.5);
    }

    /* --- DELETE ALL BUTTON --- */
    .btn-delete-all {
        background: linear-gradient(135deg, #fb7185, #f43f5e, #dc2626);
        background-size: 200% auto;
        color: #fff;
        border: 1px solid rgba(244,63,94,0.5);
        border-radius: 14px;
        padding: 16px 24px;
        font-size: 14px;
        font-weight: 900;
        letter-spacing: 2px;
        text-transform: uppercase;
        width: 100%;
        display: flex; align-items: center; justify-content: center; gap: 12px;
        margin-bottom: 20px;
        cursor: pointer;
        transition: all 0.3s;
        box-shadow: 0 8px 25px rgba(244,63,94,0.4), inset 0 1px 0 rgba(255,255,255,0.2);
        animation: deletePulse 2s infinite;
    }
    @keyframes deletePulse {
        0%, 100% { box-shadow: 0 8px 25px rgba(244,63,94,0.4), inset 0 1px 0 rgba(255,255,255,0.2); }
        50% { box-shadow: 0 8px 40px rgba(244,63,94,0.7), 0 0 60px rgba(244,63,94,0.4), inset 0 1px 0 rgba(255,255,255,0.3); }
    }
    .btn-delete-all:hover {
        transform: translateY(-3px);
        background-position: right center;
        box-shadow: 0 15px 50px rgba(244,63,94,0.6), 0 0 80px rgba(244,63,94,0.4);
    }
    .btn-delete-all:active { transform: translateY(0); }

    /* --- TABLES --- */
    .table-container { overflow-x:auto; border-radius:18px; border:1px solid var(--glass-border); background:rgba(8,8,12,0.8); margin-top:10px; box-shadow: 0 10px 30px rgba(0,0,0,0.5) }
    table { width:100%; border-collapse:collapse; font-size:13px; text-align:left; min-width:600px; }
    th {
        background:linear-gradient(180deg, rgba(0,0,0,0.9), rgba(20,20,25,0.9));
        color:var(--accent-1); font-weight:800; padding:16px; font-size:10px;
        text-transform:uppercase; letter-spacing:1.5px;
        border-bottom:1px solid var(--accent-glow-2);
        text-shadow: 0 0 10px var(--accent-glow-2);
    }
    td { padding:16px; border-bottom:1px solid var(--glass-border); color:#d4d4d8; vertical-align:middle; }
    tr:last-child td { border-bottom:none; }
    tr { transition: background 0.2s; }
    tr:hover td { background: linear-gradient(90deg, var(--accent-glow-2), transparent); }

    .key-code {
        display:inline-block; font-family:'SF Mono',monospace;
        color:var(--accent-1); padding:6px 14px;
        background: linear-gradient(135deg, rgba(0,0,0,0.6), rgba(255,255,255,0.03));
        border:1px solid var(--accent-glow-2);
        border-radius:8px; font-weight:800; white-space:nowrap; font-size:12px;
        box-shadow: inset 0 0 15px rgba(0,0,0,0.5), 0 0 10px var(--accent-glow-2);
        text-shadow: 0 0 10px var(--accent-glow);
        letter-spacing: 0.5px;
    }

    .tag { display:inline-block; padding:5px 14px; border-radius:6px; font-size:10px; font-weight:900; text-transform:uppercase; letter-spacing:0.8px; }
    .tag-ok { background:rgba(16,185,129,.15); color:#34d399; border:1px solid rgba(16,185,129,.3); box-shadow: 0 0 12px rgba(16,185,129,0.3); }
    .tag-w { background:rgba(245,158,11,.15); color:#fbbf24; border:1px solid rgba(245,158,11,.3); box-shadow: 0 0 12px rgba(245,158,11,0.3); }
    .tag-no { background:rgba(244,63,94,.15); color:#fb7185; border:1px solid rgba(244,63,94,.3); box-shadow: 0 0 12px rgba(244,63,94,0.3); }

    .key-actions { display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
    .btn-reset {
        background:rgba(245,158,11,.1); color:#fbbf24;
        border:1px solid rgba(245,158,11,.3); border-radius:8px;
        padding:8px 14px; font-size:11px; font-weight:800; transition:all .2s;
    }
    .btn-reset:hover { background:rgba(245,158,11,.25); transform:translateY(-2px); box-shadow: 0 5px 15px rgba(245,158,11,0.3); }
    .btn-danger {
        background:rgba(244,63,94,.1); color:#fb7185;
        border:1px solid rgba(244,63,94,.3); border-radius:8px;
        padding:8px 14px; font-size:11px; font-weight:800; transition:all .2s;
    }
    .btn-danger:hover { background:rgba(244,63,94,.25); transform:translateY(-2px); box-shadow: 0 5px 15px rgba(244,63,94,0.3); }

    /* --- THEME SWITCHER --- */
    .theme-grid { display:flex; flex-wrap:wrap; gap:20px; margin-top:10px; }
    .theme-section-title { font-size:12px; letter-spacing:3px; color:var(--accent-1); text-transform:uppercase; margin:22px 0 14px; font-weight:900; display:flex; align-items:center; gap:10px; text-shadow: 0 0 10px var(--accent-glow); }
    .theme-section-title::after { content:''; flex:1; height:1px; background: linear-gradient(90deg, var(--accent-glow-2), transparent); }

    .theme-orb {
        width: 72px; height: 72px; border-radius: 50%;
        cursor: pointer; position: relative; transition: 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        border: 2px solid rgba(255,255,255,0.15);
        display: flex; align-items: center; justify-content: center;
    }
    .theme-orb::before {
        content: ''; position: absolute; inset: -4px; border-radius: 50%;
        background: inherit; opacity: 0.5; filter: blur(15px);
        z-index: -1; transition: 0.3s;
    }
    .theme-orb:hover {
        transform: scale(1.2) translateY(-3px);
        border-color: #fff;
    }
    .theme-orb:hover::before { opacity: 1; filter: blur(20px); inset: -8px; }
    .theme-orb.active {
        border-color: #fff;
        animation: orbActivePulse 2s infinite;
        transform: scale(1.1);
    }
    .theme-orb.active::after {
        content: '✓'; position: absolute; top: -8px; right: -8px;
        width: 24px; height: 24px; border-radius: 50%;
        background: #fff; color: #000; font-size: 14px; font-weight: 900;
        display: flex; align-items: center; justify-content: center;
        box-shadow: 0 0 20px #fff;
    }
    @keyframes orbActivePulse {
        0%, 100% { box-shadow: 0 0 20px currentColor, inset 0 0 20px rgba(255,255,255,0.2); }
        50% { box-shadow: 0 0 40px currentColor, 0 0 60px currentColor, inset 0 0 30px rgba(255,255,255,0.4); }
    }

    /* --- DİL DEĞİŞTİRİCİ --- */
    .lang-switch{display:flex;gap:8px;padding:12px 14px;margin-top:auto; border-top:1px solid var(--glass-border)}
    .lang-switch button{
        flex:1;background:rgba(255,255,255,.05);border:1px solid var(--glass-border);
        color:#fff;border-radius:10px;padding:10px;font-size:12px;font-weight:900;
        cursor:pointer;letter-spacing:1.5px; transition:all 0.3s;
    }
    .lang-switch button:hover{background:rgba(255,255,255,.15); border-color: var(--accent-glow-2)}
    .lang-switch button.active{
        background:linear-gradient(135deg, var(--accent-1), var(--accent-2));
        border-color:var(--accent-1);color:#000;
        box-shadow:0 0 20px var(--accent-glow);
    }

    /* --- LOGIN PAGE --- */
    .login-wrapper { display:flex; justify-content:center; align-items:center; min-height:100vh; padding:20px; position:relative; overflow:hidden; }
    .login-box {
        width:100%; max-width:440px; background:rgba(15,15,20,0.85);
        backdrop-filter:blur(35px); -webkit-backdrop-filter:blur(35px);
        border:1px solid var(--glass-border); border-radius:28px; padding:52px 40px;
        text-align:center; position:relative;
        box-shadow: 0 40px 100px rgba(0,0,0,0.95), inset 0 0 60px rgba(255,255,255,0.03), 0 0 80px var(--accent-glow-2);
        animation: floatIn 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .login-box::before {
        content:''; position:absolute; top:0; left:10%; right:10%; height:2px;
        background: linear-gradient(90deg, transparent, var(--accent-1), transparent);
        box-shadow: 0 0 20px var(--accent-1);
    }

    .login-logo-circle {
        width:80px; height:80px; border-radius:22px;
        background:linear-gradient(135deg, var(--accent-1), var(--accent-2), var(--accent-1));
        background-size: 200% auto;
        animation: btnShine 4s linear infinite;
        display:flex; align-items:center; justify-content:center;
        margin:0 auto 24px; font-size:36px; color:#000; font-weight:900;
        box-shadow: 0 0 40px var(--accent-glow), 0 0 80px var(--accent-glow-2);
    }
    .login-title {
        font-family:'Orbitron',sans-serif; font-size:32px; font-weight:900; color:#fff;
        margin-bottom:6px; letter-spacing:3px;
        background: linear-gradient(90deg, #fff, var(--accent-1), #fff);
        background-size: 200% auto; -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        animation: textShine 4s linear infinite;
        filter: drop-shadow(0 0 20px var(--accent-glow-2));
    }
    .login-sub { color:var(--muted); font-size:11px; letter-spacing:6px; margin-bottom:32px; text-transform:uppercase; font-weight:800; }

    .btn-login {
        width:100%;
        background:linear-gradient(135deg, var(--accent-1), var(--accent-2), var(--accent-1));
        background-size: 200% auto;
        animation: btnShine 4s linear infinite;
        color:#000; font-weight:900; border:none; border-radius:14px; padding:18px;
        font-size:15px; letter-spacing:2px; transition:all .3s;
        box-shadow: 0 8px 30px var(--accent-glow-2), inset 0 1px 0 rgba(255,255,255,0.5);
        text-transform:uppercase; margin-top:10px;
    }
    .btn-login:hover {
        transform:translateY(-3px);
        box-shadow:0 15px 40px var(--accent-glow), inset 0 1px 0 rgba(255,255,255,0.6);
        filter:brightness(1.15);
    }

    /* --- AUTH MODAL --- */
    .auth-modal-overlay {
        position: fixed; inset: 0; z-index: 9999;
        background: rgba(0, 0, 0, 0.9); backdrop-filter: blur(12px);
        display: none; justify-content: center; align-items: center;
        opacity: 0; transition: opacity 0.3s;
    }
    .auth-modal-overlay.active { display: flex; opacity: 1; }

    .auth-modal-box {
        background: linear-gradient(160deg, rgba(20,20,25,0.98), rgba(10,10,15,0.99));
        border: 1px solid var(--accent-glow); border-radius: 28px;
        padding: 44px 40px; width: 100%; max-width: 400px;
        text-align: center;
        box-shadow: 0 30px 80px rgba(0,0,0,0.9), 0 0 60px var(--accent-glow-2), inset 0 1px 0 rgba(255,255,255,0.1);
        transform: translateY(20px) scale(0.95); transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
    }
    .auth-modal-box::before {
        content:''; position:absolute; top:0; left:15%; right:15%; height:2px;
        background: linear-gradient(90deg, transparent, var(--accent-1), transparent);
        box-shadow: 0 0 20px var(--accent-1);
    }
    .auth-modal-overlay.active .auth-modal-box { transform: translateY(0) scale(1); }

    .auth-icon {
        width: 68px; height: 68px; border-radius: 50%; margin: 0 auto 22px;
        background: linear-gradient(135deg, var(--accent-glow-2), rgba(255,255,255,.03));
        border: 2px solid var(--accent-1);
        display: flex; align-items: center; justify-content: center;
        font-size: 28px;
        box-shadow: 0 0 30px var(--accent-glow), inset 0 0 20px var(--accent-glow-2);
        animation: pulseGlow 2s infinite;
    }
    .auth-title { font-family: 'Orbitron', sans-serif; font-size: 20px; font-weight: 900; color: #fff; margin-bottom: 10px; letter-spacing: 1px; }
    .auth-desc { font-size: 13px; color: var(--muted); margin-bottom: 26px; line-height: 1.5; }
    .auth-input {
        width: 100%; background: rgba(0,0,0,0.7); border: 1px solid var(--glass-border);
        border-radius: 12px; padding: 18px; color: #fff; font-size: 18px; text-align: center;
        letter-spacing: 6px; margin-bottom: 26px; transition: all 0.3s; font-weight: 700;
    }
    .auth-input:focus {
        border-color: var(--accent-1); outline: none;
        box-shadow: 0 0 25px var(--accent-glow-2);
    }

    .auth-btns { display: flex; gap: 12px; }
    .auth-btn { flex: 1; padding: 16px; border-radius: 12px; font-size: 13px; font-weight: 900; letter-spacing: 1.5px; text-transform: uppercase; transition: all 0.25s; border: none; }
    .auth-btn-cancel { background: rgba(255,255,255,.05); color: var(--muted); border: 1px solid var(--glass-border); }
    .auth-btn-cancel:hover { background: rgba(255,255,255,.15); color: #fff; }
    .auth-btn-verify {
        background: linear-gradient(135deg, var(--accent-1), var(--accent-2), var(--accent-1));
        background-size: 200% auto;
        animation: btnShine 3s linear infinite;
        color: #000;
        box-shadow: 0 6px 20px var(--accent-glow-2);
    }
    .auth-btn-verify:hover { transform: translateY(-2px); box-shadow: 0 10px 30px var(--accent-glow); filter: brightness(1.1); }

    .auth-error { color: #fb7185; font-size: 12px; font-weight: 800; margin-top: 18px; display: none; text-shadow: 0 0 10px rgba(251,113,133,0.5); }

    /* --- MOBILE FIXES --- */
    .mobile-header, .mobile-overlay { display: none; }
    @media (max-width: 900px) {
        .mobile-header {
            display: flex; position: fixed; top: 0; left: 0; right: 0; height: 64px;
            background: rgba(10, 10, 15, 0.95); backdrop-filter: blur(25px);
            z-index: 1000; align-items: center; padding: 0 16px; gap: 14px;
            border-bottom: 1px solid var(--glass-border);
            box-shadow: 0 4px 20px rgba(0,0,0,0.7);
        }
        .hamburger { width: 44px; height: 44px; display: flex; flex-direction: column; justify-content: center; gap: 5px; background: rgba(255,255,255,.05); border: 1px solid var(--glass-border); border-radius: 10px; padding: 0 12px; cursor: pointer; }
        .hamburger span { height: 2px; background: #fff; border-radius: 2px; }
        .mobile-brand { font-family: 'Orbitron', sans-serif; font-size: 16px; font-weight: 900; letter-spacing: 2px; color: var(--accent-1); flex: 1; text-align: center; padding-right: 44px; text-shadow: 0 0 15px var(--accent-glow); }

        .mobile-overlay { display: block; position: fixed; inset: 0; background: rgba(0, 0, 0, 0.85); backdrop-filter: blur(8px); z-index: 999; opacity: 0; pointer-events: none; transition: 0.3s; }
        .mobile-overlay.active { opacity: 1; pointer-events: auto; }

        .sidebar { position: fixed; top: 0; left: 0; width: 280px; height: 100vh; z-index: 1001; transform: translateX(-105%); border-right: 1px solid var(--glass-border); border-radius: 0 22px 22px 0; }
        .sidebar.open { transform: translateX(0); }

        .main-content { padding: 84px 16px 30px !important; }
        .dash-grid { grid-template-columns: repeat(2, 1fr) !important; gap: 12px !important; }
        .dash-card { padding: 16px; min-height: 125px; }
        .dash-card .dc-val { font-size: 26px; }
        .form-row-3 { grid-template-columns: 1fr !important; }
        .gen-panel { padding: 20px; }
        .theme-orb { width: 60px; height: 60px; }
    }
</style>
<script>
var I18N = """ + I18N_JSON + """;
(function(){
    try{
        var saved = localStorage.getItem('theme_accent');
        if(saved){
            var t = JSON.parse(saved);
            document.documentElement.style.setProperty('--accent-1', t.a1);
            document.documentElement.style.setProperty('--accent-2', t.a2);
            document.documentElement.style.setProperty('--accent-glow', t.g1);
            document.documentElement.style.setProperty('--accent-glow-2', t.g2);
            document.documentElement.style.setProperty('--line-hi', t.g1);
        }
    }catch(e){}
    window.setTheme = function(name, a1, a2, g1, g2){
        try{
            document.documentElement.style.setProperty('--accent-1', a1);
            document.documentElement.style.setProperty('--accent-2', a2);
            document.documentElement.style.setProperty('--accent-glow', g1);
            document.documentElement.style.setProperty('--accent-glow-2', g2);
            document.documentElement.style.setProperty('--line-hi', g1);
            localStorage.setItem('theme_accent', JSON.stringify({name:name, a1:a1, a2:a2, g1:g1, g2:g2}));
            document.querySelectorAll('.theme-orb').forEach(function(s){s.classList.remove('active')});
            var cur = document.querySelector('.theme-orb[data-theme="'+name+'"]');
            if(cur) cur.classList.add('active');
        }catch(e){}
    };
    window.toggleSidebar = function(){
        try{
            var sb = document.getElementById('sidebar');
            var ov = document.getElementById('mobileOverlay');
            if(sb) sb.classList.toggle('open');
            if(ov) ov.classList.toggle('active');
        }catch(e){}
    };
    window.applyLang = function(){
        try{
            var lang = localStorage.getItem('lang') || 'tr';
            document.querySelectorAll('[data-i18n]').forEach(function(el){
                var key = el.getAttribute('data-i18n');
                if(I18N[lang] && I18N[lang][key]){ el.innerText = I18N[lang][key]; }
            });
            document.querySelectorAll('.lang-switch button').forEach(function(b){ b.classList.remove('active') });
            var cur = document.querySelector('.lang-switch button[data-lang="'+lang+'"]');
            if(cur) cur.classList.add('active');
        }catch(e){}
    };
    window.setLang = function(lang){
        try{
            localStorage.setItem('lang', lang);
            window.applyLang();
            if(typeof window.loadDashboard === 'function') window.loadDashboard();
            if(typeof window.loadKeys === 'function') window.loadKeys();
        }catch(e){}
    };
    document.addEventListener('click', function(e){
        try{
            if(window.innerWidth <= 900 && e.target.closest('.nav-item[data-tab]')){
                var sb = document.getElementById('sidebar');
                var ov = document.getElementById('mobileOverlay');
                if(sb && sb.classList.contains('open')){
                    sb.classList.remove('open');
                    if(ov) ov.classList.remove('active');
                }
            }
        }catch(e){}
    });
    document.addEventListener("DOMContentLoaded", function(){ try{ window.applyLang(); }catch(e){} });
})();
</script>
"""

AUTH_MODAL_HTML = """
<div class="auth-modal-overlay" id="authModal">
    <div class="auth-modal-box">
        <div class="auth-icon">🔒</div>
        <div class="auth-title">Kimlik Doğrulama</div>
        <div class="auth-desc" id="authDesc">Bu işlemi gerçekleştirmek için şifrenizi girin.</div>
        <input type="password" id="authPasswordInput" class="auth-input" placeholder="••••••••" autocomplete="off">
        <div class="auth-btns">
            <button class="auth-btn auth-btn-cancel" onclick="closeAuthModal()">İptal</button>
            <button class="auth-btn auth-btn-verify" onclick="submitAuthModal()">Doğrula</button>
        </div>
        <div class="auth-error" id="authError"></div>
    </div>
</div>
<script>
var _authCallback = null;
function showAuthModal(desc, callback) {
    _authCallback = callback;
    document.getElementById('authDesc').innerText = desc;
    document.getElementById('authPasswordInput').value = '';
    var err = document.getElementById('authError');
    err.innerText = "";
    err.style.display = 'none';
    document.getElementById('authModal').classList.add('active');
    setTimeout(() => document.getElementById('authPasswordInput').focus(), 100);
}
function closeAuthModal() {
    document.getElementById('authModal').classList.remove('active');
    document.getElementById('authPasswordInput').value = '';
    document.getElementById('authError').style.display = 'none';
    _authCallback = null;
}
function submitAuthModal() {
    var pass = document.getElementById('authPasswordInput').value;
    var err = document.getElementById('authError');
    if (!pass) {
        err.innerText = "Lütfen şifre girin.";
        err.style.color = "#fb7185";
        err.style.display = 'block';
        return;
    }
    err.innerText = "Doğrulanıyor...";
    err.style.color = "#fff";
    err.style.display = 'block';
    if (_authCallback) _authCallback(pass);
}
document.getElementById('authPasswordInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') submitAuthModal();
});
</script>
"""

THEME_TAB_HTML = """
<div class="panel">
    <h3 style="color:#fff;font-size:18px;font-weight:900;margin-bottom:22px;letter-spacing:1px;">🎨 TEMA RENGİ SEÇ</h3>

    <div class="theme-section-title">PLATİNUM SERİSİ</div>
    <div class="theme-grid">
        <div class="theme-orb" data-theme="black" style="background:linear-gradient(135deg, #e5e5e5, #000); color:#fff;" onclick="setTheme('black','#ffffff','#a1a1aa','rgba(255,255,255,.6)','rgba(161,161,170,.4)')" title="Platinum Siyah"></div>
        <div class="theme-orb" data-theme="white" style="background:linear-gradient(135deg, #fff, #d4d4d8); color:#000;" onclick="setTheme('white','#fafafa','#d4d4d8','rgba(250,250,250,.6)','rgba(212,212,216,.4)')" title="Platinum Beyaz"></div>
        <div class="theme-orb" data-theme="gray" style="background:linear-gradient(135deg, #d4d4d8, #3f3f46); color:#a1a1aa;" onclick="setTheme('gray','#e4e4e7','#71717a','rgba(228,228,231,.6)','rgba(113,113,122,.4)')" title="Platinum Gri"></div>
    </div>

    <div class="theme-section-title">VIP ELITE SERİSİ</div>
    <div class="theme-grid">
        <div class="theme-orb vip" data-theme="vip_gold" style="background:linear-gradient(135deg, #ffd700, #b8860b, #ffd700); color:#ffd700;" onclick="setTheme('vip_gold','#ffd700','#b8860b','rgba(255,215,0,.7)','rgba(184,134,11,.5)')" title="VIP Gold"></div>
        <div class="theme-orb vip" data-theme="vip_void" style="background:linear-gradient(135deg, #a78bfa, #7c3aed, #0f172a); color:#a78bfa;" onclick="setTheme('vip_void','#a78bfa','#7c3aed','rgba(167,139,250,.7)','rgba(124,58,237,.5)')" title="Void Purple"></div>
        <div class="theme-orb vip" data-theme="vip_cyber" style="background:linear-gradient(135deg, #facc15, #38bdf8, #facc15); color:#facc15;" onclick="setTheme('vip_cyber','#facc15','#38bdf8','rgba(250,204,21,.7)','rgba(56,189,248,.5)')" title="Cyber Yellow"></div>
        <div class="theme-orb vip" data-theme="vip_blood" style="background:linear-gradient(135deg, #ff1e1e, #7a0000, #ff1e1e); color:#ff1e1e;" onclick="setTheme('vip_blood','#ff3333','#7a0000','rgba(255,51,51,.7)','rgba(122,0,0,.5)')" title="Blood Red"></div>
        <div class="theme-orb vip" data-theme="vip_toxic" style="background:linear-gradient(135deg, #a3ff12, #003b00, #a3ff12); color:#a3ff12;" onclick="setTheme('vip_toxic','#a3ff12','#003b00','rgba(163,255,18,.6)','rgba(0,59,0,.6)')" title="Toxic Green"></div>
        <div class="theme-orb vip" data-theme="vip_ice" style="background:linear-gradient(135deg, #00e5ff, #0066ff, #00e5ff); color:#00e5ff;" onclick="setTheme('vip_ice','#00e5ff','#0066ff','rgba(0,229,255,.7)','rgba(0,102,255,.5)')" title="Ice Blue"></div>
        <div class="theme-orb vip" data-theme="vip_rose" style="background:linear-gradient(135deg, #ff69b4, #ff1493, #ff69b4); color:#ff69b4;" onclick="setTheme('vip_rose','#ff69b4','#ff1493','rgba(255,105,180,.7)','rgba(255,20,147,.5)')" title="Rose Pink"></div>
    </div>
</div>
<script>
(function(){
    try{
        var saved = localStorage.getItem('theme_accent');
        if(saved){
            var t = JSON.parse(saved);
            var cur = document.querySelector('.theme-orb[data-theme="'+t.name+'"]');
            if(cur) cur.classList.add('active');
        } else {
            var def = document.querySelector('.theme-orb[data-theme="black"]');
            if(def) def.classList.add('active');
        }
    }catch(e){}
})();
</script>
"""

LOGIN_HTML = BASE_CSS + """
<div class="bg-grid"></div>
<div class="login-wrapper">
    <div class="login-box">
        <div class="login-logo-circle">A</div>
        <div class="login-title">AZRAİL</div>
        <div class="login-sub">PREMIUM SUITE</div>
        <div class="login-inputs" style="margin-top:20px;">
            <div class="input-wrapper"><label>USERNAME</label><input type="text" id="userInput" placeholder="Enter username" autocomplete="off" style="text-align:center;"></div>
            <div class="input-wrapper"><label>PASSWORD</label><input type="password" id="keyInput" placeholder="••••••••" style="text-align:center;"></div>
        </div>
        <button class="btn-login" onclick="login()">🔓 VERIFY &amp; UNLOCK</button>
        <div class="login-error" id="loginError" style="display:none; color:#fb7185; margin-top:18px; font-size:13px; font-weight:800; text-shadow:0 0 10px rgba(251,113,133,0.5);"></div>
        <div style="margin-top:30px; font-size:10px; color:#64748b; letter-spacing:2px;">SECURED BY AZRAİL</div>
    </div>
</div>
<script>
function login(){
    var user=document.getElementById('userInput').value.trim();
    var key=document.getElementById('keyInput').value;
    var errBox=document.getElementById('loginError');
    errBox.style.display = 'none';
    if(!user||key.length<3){ errBox.innerText = "Lütfen tüm alanları doldurun."; errBox.style.display = 'block'; return; }
    var fd=new FormData();fd.append('username',user);fd.append('user_key',key);fd.append('serial','WEB-ADMIN');
    fetch('/connect',{method:'POST',body:fd}).then(r=>r.json()).then(d=>{
        if(d.status===true&&d.role==='admin'){
            errBox.style.display = 'none';
            document.querySelector('.btn-login').innerText = "✔ ACCESS GRANTED";
            document.querySelector('.btn-login').style.background = "#10b981";
            setTimeout(()=>location.href=d.redirect_url,800)
        }else{
            errBox.innerText = d.reason || 'KULLANICI VEYA ŞİFRE HATALI';
            errBox.style.display = 'block';
        }
    }).catch(()=>{errBox.innerText = "Sunucuya bağlanılamadı."; errBox.style.display = 'block';});
}
</script>
"""

KHALED_LOGIN_HTML = BASE_CSS + """
<div class="bg-grid"></div>
<div class="login-wrapper">
    <div class="login-box" style="border-color:rgba(251,191,36,0.4); box-shadow:0 30px 100px rgba(0,0,0,0.9), inset 0 0 60px rgba(251,191,36,0.08), 0 0 80px rgba(245,158,11,0.2);">
        <div class="login-logo-circle" style="background:linear-gradient(135deg,#fbbf24,#f59e0b,#fbbf24); background-size:200% auto; animation:btnShine 4s linear infinite; box-shadow: 0 0 50px rgba(245,158,11,0.8);">K</div>
        <div class="login-title" style="background:linear-gradient(90deg, #fff, #fbbf24, #fff); background-size:200% auto; -webkit-background-clip:text; -webkit-text-fill-color:transparent; animation:textShine 4s linear infinite; text-shadow: 0 0 30px rgba(251,191,36,0.5);">KHALED</div>
        <div class="login-sub" style="color:#fbbf24;">RESELLER PRO</div>
        <div class="login-inputs" style="margin-top:20px;">
            <div class="input-wrapper"><label style="color:#fbbf24;">USERNAME</label><input type="text" id="userInput" placeholder="Enter username" autocomplete="off" style="text-align:center; border-color:rgba(251,191,36,0.3);"></div>
            <div class="input-wrapper"><label style="color:#fbbf24;">PASSWORD</label><input type="password" id="keyInput" placeholder="••••••••" style="text-align:center; border-color:rgba(251,191,36,0.3);"></div>
        </div>
        <button class="btn-login" onclick="khaledLogin()" style="background:linear-gradient(135deg,#fbbf24,#f59e0b,#fbbf24); background-size:200% auto; animation:btnShine 4s linear infinite; box-shadow:0 8px 30px rgba(245,158,11,0.6);">🔓 VERIFY &amp; UNLOCK</button>
        <div class="login-error" id="loginError" style="display:none; color:#fb7185; margin-top:18px; font-size:13px; font-weight:800;"></div>
        <div style="margin-top:30px; font-size:10px; color:#64748b; letter-spacing:2px;">SECURED BY AZRAİL</div>
    </div>
</div>
<script>
function khaledLogin(){
    var user=document.getElementById('userInput').value.trim();
    var key=document.getElementById('keyInput').value;
    var errBox=document.getElementById('loginError');
    errBox.style.display = 'none';
    if(!user||key.length<3){ errBox.innerText = "Lütfen tüm alanları doldurun."; errBox.style.display = 'block'; return; }
    var fd=new FormData();fd.append('username',user);fd.append('password',key);
    fetch('/khaled_login',{method:'POST',body:fd}).then(r=>r.json()).then(d=>{
        if(d.status){
            errBox.style.display = 'none';
            document.querySelector('.btn-login').innerText = "✔ ACCESS GRANTED";
            document.querySelector('.btn-login').style.background = "#10b981";
            setTimeout(()=>location.reload(),800)
        }else{
            errBox.innerText = d.reason || 'KULLANICI VEYA ŞİFRE HATALI';
            errBox.style.display = 'block';
        }
    }).catch(()=>{errBox.innerText = "Sunucuya bağlanılamadı."; errBox.style.display = 'block';});
}
</script>
"""

USER_HTML = BASE_CSS + AUTH_MODAL_HTML + """
<div class="bg-grid"></div>
<div class="mobile-overlay" id="mobileOverlay" onclick="toggleSidebar()"></div>
<div class="mobile-header">
    <div class="hamburger" onclick="toggleSidebar()"><span></span><span></span><span></span></div>
    <div class="mobile-brand">KHALED</div>
</div>
<div class="panel-layout">
    <div class="sidebar" id="sidebar">
        <div class="brand"><div class="brand-icon">K</div><div><div class="brand-name">KHALED</div><div class="brand-sub">RESELLER PRO</div></div></div>
        <a class="nav-item active" data-tab="dashboard"><span>▤</span> <span data-i18n="dash">Dashboard</span></a>
        <a class="nav-item" data-tab="mykeys"><span>⚿</span> <span data-i18n="mykeys">Keylerim</span></a>
        <a class="nav-item" data-tab="devices"><span>📱</span> <span data-i18n="devices">Cihazlar</span></a>
        <a class="nav-item" data-tab="theme"><span>🎨</span> <span data-i18n="theme">Tema</span></a>
        <div class="lang-switch">
            <button data-lang="tr" onclick="setLang('tr')">TR</button>
            <button data-lang="en" onclick="setLang('en')">EN</button>
        </div>
        <a class="nav-item" href="/khaled_logout" style="margin-top:auto; color:#fb7185; border:1px solid rgba(244,63,94,0.3);"><span>⏻</span> <span data-i18n="logout">Çıkış Yap</span></a>
    </div>
    <div class="main-content">
        <div class="header">
            <div>
                <h1>Khaled Dashboard</h1>
                <p>Sisteminizi ve keylerinizi buradan yönetin.</p>
            </div>
        </div>

        <div id="tab-dashboard">
            <div class="dash-grid">
                <div class="dash-card active"><div class="dc-top"><div class="dc-icon" style="color:#10b981">✓</div><div class="dc-badge active">Aktif</div></div><div class="dc-val" id="dash-active">0</div><div class="dc-lbl">Aktif Key</div></div>
                <div class="dash-card banned"><div class="dc-top"><div class="dc-icon" style="color:#f43f5e">✕</div><div class="dc-badge banned">Banlı</div></div><div class="dc-val" id="dash-banned">0</div><div class="dc-lbl">Banlı Key</div></div>
                <div class="dash-card expired"><div class="dc-top"><div class="dc-icon" style="color:#f59e0b">⏱</div><div class="dc-badge expired">Bekliyor</div></div><div class="dc-val" id="dash-expired">0</div><div class="dc-lbl">Süresi Dolan</div></div>
                <div class="dash-card total"><div class="dc-top"><div class="dc-icon">🔑</div><div class="dc-badge total">Toplam</div></div><div class="dc-val" id="dash-total">0</div><div class="dc-lbl">Toplam Key</div></div>
                <div class="dash-card device"><div class="dc-top"><div class="dc-icon">📱</div><div class="dc-badge device">Cihaz</div></div><div class="dc-val" id="dash-devices">0</div><div class="dc-lbl">Toplam Cihaz</div></div>
                <div class="dash-card usage"><div class="dc-top"><div class="dc-icon">🔄</div><div class="dc-badge usage">Kullanım</div></div><div class="dc-val" id="dash-usage">0</div><div class="dc-lbl">Toplam Kullanım</div></div>
            </div>

            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(360px, 1fr)); gap:24px; margin-top:32px;">
                <div class="gen-panel random">
                    <div class="gen-header"><div class="gen-icon">⚡</div><div class="gen-title"><h3>Rastgele Key</h3><p>Sisteme özel rastgele key üretir.</p></div></div>
                    <div class="form-row-3">
                        <div class="input-wrapper"><label>Gün</label><input id="keyDays" type="number" value="30"></div>
                        <div class="input-wrapper"><label>Saat</label><input id="keyHours" type="number" value="0"></div>
                        <div class="input-wrapper"><label>Adet</label><input id="keyCount" type="number" value="1"></div>
                    </div>
                    <div class="form-row-3"><div class="input-wrapper"><label>Cihaz Sınırı</label><input id="keyLimit" type="number" value="1"></div></div>
                    <button class="btn-generate" onclick="generateKeys()">⚡ HEMEN ÜRET</button>
                </div>
                <div class="gen-panel private">
                    <div class="gen-header"><div class="gen-icon">👑</div><div class="gen-title"><h3>Özel Key</h3><p>Kendi belirlediğin kod ile VIP key oluştur.</p></div></div>
                    <div class="form-row-3"><div class="input-wrapper"><label>Özel Kod</label><input id="customKey" placeholder="VIP-2026-XXXX"></div></div>
                    <div class="form-row-3">
                        <div class="input-wrapper"><label>Gün</label><input id="customDays" type="number" value="365"></div>
                        <div class="input-wrapper"><label>Cihaz</label><input id="customLimit" type="number" value="1"></div>
                    </div>
                    <button class="btn-generate btn-generate-private" onclick="generateCustomKey()">👑 ÖZEL ÜRET</button>
                </div>
            </div>
        </div>

        <div id="tab-mykeys" style="display:none">
            <div class="panel">
                <h3 style="margin-bottom:20px;">Key Listesi</h3>
                <button class="btn-delete-all" onclick="deleteAllKeys()">🗑️ TÜM KEYLERİMİ SİL</button>
                <div id="keysList"></div>
            </div>
        </div>

        <div id="tab-devices" style="display:none">
            <div class="panel">
                <h3>Cihaz Geçmişi</h3>
                <div style="margin-bottom:20px; display:flex; gap:10px; flex-wrap:wrap; align-items:center">
                    <select id="deviceKeySelect" class="gen-select" style="flex:1; min-width:240px; padding:16px; background:rgba(0,0,0,0.6); border:1px solid var(--glass-border); border-radius:12px; color:#fff; outline:none;"><option value="">— Key Seçin —</option></select>
                    <button class="btn-generate" style="width:auto; padding:16px 24px;" onclick="loadDevicesForSelectedKey()">Yükle</button>
                </div>
                <div id="keyDeviceDetail"></div>
            </div>
        </div>

        <div id="tab-theme" style="display:none">""" + THEME_TAB_HTML + """</div>
    </div>
</div>
<script>
document.querySelectorAll('.nav-item[data-tab]').forEach(el=>{
    el.addEventListener('click',function(){
        document.querySelectorAll('.nav-item').forEach(n=>n.classList.remove('active'));
        this.classList.add('active');
        let tab=this.dataset.tab;
        document.querySelectorAll('[id^="tab-"]').forEach(t=>t.style.display='none');
        document.getElementById('tab-'+tab).style.display='block';
        if(tab==='mykeys') loadKeys();
        else if(tab==='dashboard') loadDashboard();
        else if(tab==='devices') populateDeviceDropdown();
    });
});

function loadDashboard(){
    fetch('/api/get_my_keys').then(r=>r.json()).then(keys=>{
        let a=0,e=0,b=0,now=Math.floor(Date.now()/1000);
        keys.forEach(k=>{ if(k.banned) b++; else if(k.expires<now) e++; else a++; });
        document.getElementById('dash-active').innerText=a;
        document.getElementById('dash-banned').innerText=b;
        document.getElementById('dash-expired').innerText=e;
        document.getElementById('dash-total').innerText=keys.length;
        let totalUsage = keys.reduce((sum, k) => sum + (k.usage_count||0), 0);
        document.getElementById('dash-usage').innerText=totalUsage;
        fetch('/api/get_devices').then(r=>r.json()).then(devs=>{
            let mykeys = keys.map(k=>k.key);
            let myDevs = devs.filter(d=>mykeys.includes(d.key));
            document.getElementById('dash-devices').innerText=myDevs.length;
        });
    });
}

function loadKeys(){
    fetch('/api/get_my_keys').then(r=>r.json()).then(keys=>{
        if(!keys.length){document.getElementById('keysList').innerHTML='<div style="text-align:center;padding:40px;color:#71717a;font-size:14px;">Henüz key üretmediniz.</div>'; return;}
        let h='<div class="table-container"><table><tr><th>Key</th><th>HWID</th><th>Oyuncu</th><th>Kalan Süre</th><th>Cihaz</th><th>Durum</th><th>İşlem</th></tr>';
        keys.forEach(k=>{
            let st=k.banned?'<span class="tag tag-no">Banlı</span>':(k.expires<Date.now()/1000?'<span class="tag tag-w">Doldu</span>':'<span class="tag tag-ok">Aktif</span>');
            let pi='—';
            if(k.player_name !== '-' && k.player_name !== ''){
                pi = '<div style="display:flex; flex-direction:column; gap:2px;"><b style="color:#fff; font-size:13px;">' + k.player_name + '</b><span style="color:#71717a; font-size:11px; font-family:monospace;">ID: ' + (k.player_uid || '-') + '</span></div>';
            }
            let hwid_list = k.hwid ? k.hwid.split(',') : [];
            let hwid_html = hwid_list.length ? hwid_list.map(h => '<div style="font-family:monospace;font-size:10px;margin-bottom:2px;color:#a1a1aa;">'+h+'</div>').join('') : '—';
            h+=`<tr><td><span class="key-code">${k.key}</span></td><td>${hwid_html}</td><td>${pi}</td><td>${k.days}g ${k.hours}s ${k.minutes}dk</td><td><b style="color:var(--accent-1)">${k.max_devices}</b></td><td>${st}</td><td><div class="key-actions"><button class="btn-reset" onclick="resetHwid('${k.key}')">Sıfırla</button><button class="btn-danger" onclick="doAction('${k.key}','delete')">Sil</button>${k.banned ? `<button class="btn-reset" style="color:#10b981; border-color:rgba(16,185,129,0.3);" onclick="doAction('${k.key}','unban')">Aç</button>` : `<button class="btn-reset" style="color:#f43f5e; border-color:rgba(244,63,94,0.3);" onclick="doAction('${k.key}','ban')">Ban</button>`}</div></td></tr>`;
        });
        h+='</table></div>';
        document.getElementById('keysList').innerHTML=h;
    });
}

function generateKeys(){
    showAuthModal("Key üretmek için Khaled Lisans Şifrenizi girin:", function(pass){
        let d={days:document.getElementById('keyDays').value,hours:document.getElementById('keyHours').value,count:document.getElementById('keyCount').value,max_devices:document.getElementById('keyLimit').value, auth_pass: pass};
        fetch('/api/generate_my_key',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); alert('Key(ler) başarıyla üretildi!'); loadDashboard(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function generateCustomKey(){
    let c=document.getElementById('customKey').value.toUpperCase().trim();
    if(c.length<4) return alert('En az 4 karakter.');
    showAuthModal("Özel key üretmek için Khaled Lisans Şifrenizi girin:", function(pass){
        let d={custom_key:c,days:document.getElementById('customDays').value,hours:0,count:1,max_devices:document.getElementById('customLimit').value, auth_pass: pass};
        fetch('/api/generate_my_key',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); document.getElementById('customKey').value=''; alert('Özel key başarıyla üretildi!'); loadDashboard(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function doAction(k, a){
    if(a==='delete' && !confirm('Bu keyi kalıcı olarak silmek istediğinize emin misiniz?')) return;
    if(a==='ban' && !confirm('Bu keyi banlamak istediğinize emin misiniz?')) return;
    showAuthModal("İşlemi onaylamak için Khaled Lisans Şifrenizi girin:", function(pass){
        fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:k,action:a,auth_pass:pass})}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); loadKeys(); loadDashboard(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function deleteAllKeys(){
    if(!confirm('⚠️ DİKKAT! TÜM KEYLERİNİZ kalıcı olarak silinecek. Bu işlem GERİ ALINAMAZ!\\n\\nDevam etmek istiyor musunuz?')) return;
    if(!confirm('🚨 SON UYARI 🚨\\n\\nTüm keyleriniz silinecek ve kurtarılamayacak.\\n\\nGERÇEKTEN Emin misiniz?')) return;
    showAuthModal("Tüm keyleri silmek için Khaled Lisans Şifrenizi girin:", function(pass){
        fetch('/api/delete_all_keys',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({auth_pass:pass, scope:'user'})}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); alert('✅ ' + (x.message||'Tüm keyleriniz silindi!')); loadKeys(); loadDashboard(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function resetHwid(k){
    if(!confirm('Bu keyin HWID bilgilerini sıfırlamak istediğinize emin misiniz?'))return;
    showAuthModal("HWID sıfırlamak için Khaled Lisans Şifrenizi girin:", function(pass){
        fetch('/api/reset_hwid',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:k,auth_pass:pass})}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); loadKeys(); loadDashboard(); alert('HWID sıfırlandı!'); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function populateDeviceDropdown(){
    fetch('/api/get_my_keys').then(r=>r.json()).then(keys=>{
        let sel=document.getElementById('deviceKeySelect');
        if(!sel) return;
        sel.innerHTML='<option value="">— Key Seçin —</option>';
        keys.forEach(k=>{
            let opt=document.createElement('option');
            opt.value=k.key;
            opt.textContent=k.key+' — '+(k.player_name !== '-' ? k.player_name : 'atanmamış')+' / '+(k.usage_count || 0)+' giriş';
            sel.appendChild(opt);
        });
    });
}

function loadDevicesForSelectedKey(){
    let key=document.getElementById('deviceKeySelect').value;
    if(!key){ document.getElementById('keyDeviceDetail').innerHTML='<div style="text-align:center;padding:30px;color:#71717a">Lütfen bir key seçin.</div>'; return; }
    let detail=document.getElementById('keyDeviceDetail');
    detail.innerHTML='<div style="text-align:center;padding:30px;color:#71717a">Yükleniyor...</div>';
    fetch('/api/get_key_devices/'+encodeURIComponent(key)).then(r=>r.json()).then(d=>{
        if(!d.status){ detail.innerHTML='<div style="text-align:center;padding:30px;color:#f43f5e">'+(d.msg||'Hata')+'</div>'; return; }
        let statusTag = d.banned ? '<span class="tag tag-no">Banlı</span>' : '<span class="tag tag-ok">Aktif</span>';
        let html = '<div class="dash-grid" style="margin-bottom:20px">';
        html += '<div class="dash-card total"><div class="dc-top"><div class="dc-icon">🔑</div></div><div class="dc-val" style="font-size:18px;word-break:break-all">'+d.key+'</div><div class="dc-lbl">Key</div></div>';
        html += '<div class="dash-card usage"><div class="dc-top"><div class="dc-icon">🔄</div></div><div class="dc-val">'+(d.usage_count||0)+'</div><div class="dc-lbl">Toplam Giriş</div></div>';
        html += '<div class="dash-card device"><div class="dc-top"><div class="dc-icon">📱</div></div><div class="dc-val">'+(d.devices?d.devices.length:0)+' / '+d.max_devices+'</div><div class="dc-lbl">Cihaz</div></div>';
        html += '<div class="dash-card active"><div class="dc-top"><div class="dc-icon">✓</div></div><div class="dc-val">'+statusTag+'</div><div class="dc-lbl">Durum</div></div>';
        html += '</div>';
        if(!d.devices || d.devices.length === 0){
            html += '<div style="text-align:center;padding:30px;color:#71717a">Bu key ile henüz hiçbir cihaz giriş yapmamış.</div>';
        } else {
            html += '<div class="table-container"><table><tr><th>HWID</th><th>Oyuncu</th><th>ID</th><th>İlk</th><th>Son</th><th>Giriş</th></tr>';
            d.devices.forEach(dv=>{
                html += '<tr><td style="font-family:monospace;font-size:11px;color:#e5e7eb">'+dv.hwid+'</td><td><b style="color:#fff">'+dv.player_name+'</b></td><td style="color:#71717a;font-family:monospace">'+dv.player_uid+'</td><td style="font-size:11px;color:#a1a1aa">'+(dv.first_seen?new Date(dv.first_seen*1000).toLocaleString('tr-TR'):'—')+'</td><td style="font-size:11px;color:#a1a1aa">'+(dv.last_used?new Date(dv.last_used*1000).toLocaleString('tr-TR'):'—')+'</td><td><b style="color:var(--accent-1)">'+dv.usage_count+'</b></td></tr>';
            });
            html += '</table></div>';
        }
        detail.innerHTML = html;
    }).catch(()=>{ detail.innerHTML='<div style="text-align:center;padding:30px;color:#f43f5e">Sunucu hatası</div>'; });
}

window.onload = function(){ if(window.applyLang) window.applyLang(); loadDashboard(); };
</script>
"""

ADMIN_HTML = BASE_CSS + AUTH_MODAL_HTML + """
<div class="bg-grid"></div>
<div class="mobile-overlay" id="mobileOverlay" onclick="toggleSidebar()"></div>
<div class="mobile-header">
    <div class="hamburger" onclick="toggleSidebar()"><span></span><span></span><span></span></div>
    <div class="mobile-brand">AZRAİL</div>
</div>
<div class="panel-layout">
    <div class="sidebar" id="sidebar">
        <div class="brand"><div class="brand-icon">A</div><div><div class="brand-name">AZRAİL</div><div class="brand-sub">ADMIN SUITE</div></div></div>
        <a class="nav-item active" data-tab="dashboard"><span>▤</span> <span data-i18n="dash">Dashboard</span> <span class="nav-badge">MASTER</span></a>
        <a class="nav-item" data-tab="keys"><span>⚿</span> <span data-i18n="mykeys">Keyler</span></a>
        <a class="nav-item" data-tab="devices"><span>📱</span> <span data-i18n="devices">Cihazlar</span></a>
        <a class="nav-item" data-tab="logs"><span>▦</span> <span data-i18n="logs">Loglar</span></a>
        <a class="nav-item" data-tab="theme"><span>🎨</span> <span data-i18n="theme">Tema</span></a>
        <a class="nav-item" data-tab="eser_site"><span>🌐</span> <span>Eser'in Sitesi</span></a>
        <a class="nav-item" data-tab="site_kontrol"><span>🛑</span> <span>Site Kontrol</span></a>
        <a class="nav-item" data-tab="settings"><span>⚙</span> <span data-i18n="settings">Ayarlar</span></a>
        <div class="lang-switch">
            <button data-lang="tr" onclick="setLang('tr')">TR</button>
            <button data-lang="en" onclick="setLang('en')">EN</button>
        </div>
        <a class="nav-item" href="/" style="margin-top:auto; color:#fb7185; border:1px solid rgba(244,63,94,0.3);"><span>⏻</span> <span data-i18n="logout">Çıkış Yap</span></a>
    </div>
    <div class="main-content">
        <div class="header">
            <div><h1>Azrail Admin</h1><p>Sistemin tam kontrolü senin elinde.</p></div>
        </div>

        <div id="tab-dashboard">
            <div class="dash-grid">
                <div class="dash-card active"><div class="dc-top"><div class="dc-icon" style="color:#10b981">✓</div><div class="dc-badge active">Aktif</div></div><div class="dc-val" id="dash-active">0</div><div class="dc-lbl">Aktif Key</div></div>
                <div class="dash-card banned"><div class="dc-top"><div class="dc-icon" style="color:#f43f5e">✕</div><div class="dc-badge banned">Banlı</div></div><div class="dc-val" id="dash-banned">0</div><div class="dc-lbl">Banlı Key</div></div>
                <div class="dash-card expired"><div class="dc-top"><div class="dc-icon" style="color:#f59e0b">⏱</div><div class="dc-badge expired">Bekliyor</div></div><div class="dc-val" id="dash-expired">0</div><div class="dc-lbl">Süresi Dolan</div></div>
                <div class="dash-card total"><div class="dc-top"><div class="dc-icon">🔑</div><div class="dc-badge total">Toplam</div></div><div class="dc-val" id="dash-total">0</div><div class="dc-lbl">Toplam Key</div></div>
                <div class="dash-card device"><div class="dc-top"><div class="dc-icon">📱</div><div class="dc-badge device">Cihaz</div></div><div class="dc-val" id="dash-devices">0</div><div class="dc-lbl">Toplam Cihaz</div></div>
                <div class="dash-card usage"><div class="dc-top"><div class="dc-icon">🔄</div><div class="dc-badge usage">Kullanım</div></div><div class="dc-val" id="dash-usage">0</div><div class="dc-lbl">Toplam Kullanım</div></div>
                <div class="dash-card log"><div class="dc-top"><div class="dc-icon">📄</div><div class="dc-badge log">Log</div></div><div class="dc-val" id="dash-logs">0</div><div class="dc-lbl">Toplam Log</div></div>
            </div>
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(360px, 1fr)); gap:24px; margin-top:32px;">
                <div class="gen-panel random">
                    <div class="gen-header"><div class="gen-icon">⚡</div><div class="gen-title"><h3>Rastgele Key</h3><p>Sisteme özel rastgele key üretir.</p></div></div>
                    <div class="form-row-3">
                        <div class="input-wrapper"><label>Gün</label><input id="keyDays" type="number" value="30"></div>
                        <div class="input-wrapper"><label>Saat</label><input id="keyHours" type="number" value="0"></div>
                        <div class="input-wrapper"><label>Adet</label><input id="keyCount" type="number" value="1"></div>
                    </div>
                    <div class="form-row-3"><div class="input-wrapper"><label>Cihaz Sınırı</label><input id="keyLimit" type="number" value="1"></div></div>
                    <button class="btn-generate" onclick="generateKeys()">⚡ HEMEN ÜRET</button>
                </div>
                <div class="gen-panel private">
                    <div class="gen-header"><div class="gen-icon">👑</div><div class="gen-title"><h3>Özel Key</h3><p>Kendi belirlediğin kod ile VIP key oluştur.</p></div></div>
                    <div class="form-row-3"><div class="input-wrapper"><label>Özel Kod</label><input id="customKey" placeholder="VIP-2026-XXXX"></div></div>
                    <div class="form-row-3">
                        <div class="input-wrapper"><label>Gün</label><input id="customDays" type="number" value="365"></div>
                        <div class="input-wrapper"><label>Cihaz</label><input id="customLimit" type="number" value="1"></div>
                    </div>
                    <button class="btn-generate btn-generate-private" onclick="generateCustomKey()">👑 ÖZEL ÜRET</button>
                </div>
            </div>
        </div>

        <div id="tab-keys" style="display:none">
            <div class="panel">
                <h3 style="margin-bottom:20px;">Tüm Keyler</h3>
                <button class="btn-delete-all" onclick="deleteAllKeys()">🗑️ TÜM KEYLERİ SİL</button>
                <div id="keysList"></div>
            </div>
        </div>

        <div id="tab-devices" style="display:none">
            <div class="panel">
                <h3>Cihaz Geçmişi</h3>
                <div style="margin-bottom:20px; display:flex; gap:10px; flex-wrap:wrap; align-items:center">
                    <select id="deviceKeySelect" class="gen-select" style="flex:1; min-width:240px; padding:16px; background:rgba(0,0,0,0.6); border:1px solid var(--glass-border); border-radius:12px; color:#fff; outline:none;"><option value="">— Key Seçin —</option></select>
                    <button class="btn-generate" style="width:auto; padding:16px 24px;" onclick="loadDevicesForSelectedKey()">Yükle</button>
                </div>
                <div id="keyDeviceDetail"></div>
            </div>
        </div>

        <div id="tab-logs" style="display:none"><div class="panel"><h3>Giriş Kayıtları</h3><div id="logsList"></div></div></div>
        <div id="tab-theme" style="display:none">""" + THEME_TAB_HTML + """</div>

        <div id="tab-eser_site" style="display:none">
            <div class="panel">
                <h3 style="color:#a855f7; margin-bottom:10px;">🌐 Eser'in Sitesi Yönetimi</h3>
                <p style="color:var(--muted); font-size:13px; margin-bottom:20px;">Eser'in sitesinde üretilen tüm keyler aşağıda listelenir. Buradan banlayabilir veya silebilirsiniz.</p>
                <button class="btn-generate" onclick="loadEserKeys()" style="margin-bottom:20px; width:auto; padding:12px 24px;">🔄 Yenile</button>
                <div id="eserKeysList"></div>
            </div>
        </div>

        <div id="tab-site_kontrol" style="display:none">
            <div class="panel" style="border-color:rgba(244,63,94,0.4); background:linear-gradient(180deg, rgba(244,63,94,0.08), transparent);">
                <h3 style="color:#fb7185; font-family:'Orbitron'; margin-bottom:10px;">🛑 ESER SİTESİ KONTROLÜ</h3>
                <p style="color:var(--muted); font-size:13px; margin-bottom:20px;">Eser'in sitesini anında kapatıp açabilirsiniz. Site kapalıyken kimse giriş yapamaz ve key doğrulaması çalışmaz.</p>
                <div style="display:flex; gap:12px; flex-wrap:wrap;">
                    <button onclick="toggleEserSite('on')" style="background:linear-gradient(135deg,#fb7185,#f43f5e); color:#fff; border:none; border-radius:12px; padding:16px 30px; font-size:14px; font-weight:900; letter-spacing:1.5px; cursor:pointer; box-shadow:0 8px 25px rgba(244,63,94,0.4); transition:0.3s;" onmouseover="this.style.transform='translateY(-3px)'" onmouseout="this.style.transform='translateY(0)'">⛔ SİTEYİ KAPAT</button>
                    <button onclick="toggleEserSite('off')" style="background:linear-gradient(135deg,#34d399,#10b981); color:#000; border:none; border-radius:12px; padding:16px 30px; font-size:14px; font-weight:900; letter-spacing:1.5px; cursor:pointer; box-shadow:0 8px 25px rgba(16,185,129,0.4); transition:0.3s;" onmouseover="this.style.transform='translateY(-3px)'" onmouseout="this.style.transform='translateY(0)'">✅ SİTEYİ AÇ</button>
                </div>
            </div>
        </div>

        <div id="tab-settings" style="display:none">
            <div class="panel" style="border-color:rgba(244,63,94,0.4); background:linear-gradient(180deg, rgba(244,63,94,0.08), transparent);">
                <h3 style="color:#fb7185;">🚨 Acil Durum Panik Butonu</h3>
                <p style="color:var(--muted);font-size:13px;margin-bottom:20px">Tüm keyler banlanır ve sistem kilitlenir.</p>
                <button class="btn-generate" style="background:linear-gradient(135deg,#fb7185,#f43f5e);color:#fff;" onclick="panicButton()">Sistemi Kilitle</button>
            </div>
            <div class="panel" style="border-color:rgba(16,185,129,0.4); background:linear-gradient(180deg, rgba(16,185,129,0.08), transparent);">
                <h3 style="color:#34d399;">✅ Sistemi Geri Yükle</h3>
                <p style="color:var(--muted);font-size:13px;margin-bottom:20px">Panik modunu kaldırır ve tüm keyleri geri açar.</p>
                <button class="btn-generate" style="background:linear-gradient(135deg,#34d399,#10b981);color:#000;" onclick="restoreButton()">Her Şeyi Geri Yükle</button>
            </div>
        </div>
    </div>
</div>
<script>
document.querySelectorAll('.nav-item[data-tab]').forEach(el=>{
    el.addEventListener('click',function(){
        document.querySelectorAll('.nav-item').forEach(n=>n.classList.remove('active'));
        this.classList.add('active');
        let tab=this.dataset.tab;
        document.querySelectorAll('[id^="tab-"]').forEach(t=>t.style.display='none');
        document.getElementById('tab-'+tab).style.display='block';
        if(tab==='dashboard'||tab==='keys') loadKeys();
        else if(tab==='devices') populateDeviceDropdown();
        else if(tab==='logs') loadLogs();
        else if(tab==='eser_site') loadEserKeys();
    });
});

function loadDashboard(){
    fetch('/api/get_keys?filter=all').then(r=>r.json()).then(keys=>{
        let a=0,e=0,b=0,now=Math.floor(Date.now()/1000);
        keys.forEach(k=>{ if(k.banned) b++; else if(k.expires<now) e++; else a++; });
        document.getElementById('dash-active').innerText=a;
        document.getElementById('dash-banned').innerText=b;
        document.getElementById('dash-expired').innerText=e;
        document.getElementById('dash-total').innerText=keys.length;
        let totalUsage = keys.reduce((sum, k) => sum + (k.usage_count||0), 0);
        document.getElementById('dash-usage').innerText=totalUsage;
    });
    fetch('/api/get_devices').then(r=>r.json()).then(devs=>{ document.getElementById('dash-devices').innerText=devs.length; });
    fetch('/api/get_logs').then(r=>r.json()).then(logs=>{ document.getElementById('dash-logs').innerText=logs.length; });
}

function loadKeys(){
    fetch('/api/get_keys?filter=all').then(r=>r.json()).then(keys=>{
        let h='<div class="table-container"><table><tr><th>Key</th><th>HWID</th><th>Oluşturan</th><th>Oyuncu</th><th>Kalan</th><th>Durum</th><th>İşlem</th></tr>';
        keys.forEach(k=>{
            let st=k.banned?'<span class="tag tag-no">Banlı</span>':(k.expires<Date.now()/1000?'<span class="tag tag-w">Doldu</span>':'<span class="tag tag-ok">Aktif</span>');
            let o=k.created_by!=='admin'?'<span class="tag" style="background:rgba(59,130,246,.15);color:#60a5fa;border:1px solid rgba(59,130,246,.3);box-shadow:0 0 10px rgba(59,130,246,0.3)">'+k.created_by+'</span>':'<span class="tag" style="background:var(--accent-glow-2);color:var(--accent-1);border:1px solid var(--accent-glow);box-shadow:0 0 10px var(--accent-glow-2)">Admin</span>';
            let pi='—';
            if(k.player_name !== '-' && k.player_name !== ''){
                pi = '<div style="display:flex; flex-direction:column; gap:2px;"><b style="color:#fff; font-size:13px;">' + k.player_name + '</b><span style="color:#71717a; font-size:11px; font-family:monospace;">ID: ' + (k.player_uid || '-') + '</span></div>';
            }
            let hwid_list = k.hwid ? k.hwid.split(',') : [];
            let hwid_html = hwid_list.length ? hwid_list.map(h => '<div style="font-family:monospace;font-size:10px;margin-bottom:2px;color:#a1a1aa;">'+h+'</div>').join('') : '—';
            h+=`<tr><td><span class="key-code">${k.key}</span></td><td>${hwid_html}</td><td>${o}</td><td>${pi}</td><td>${k.days} Gün ${k.hours} Saat ${k.minutes} Dk</td><td>${st}</td><td><div class="key-actions"><button class="btn-reset" onclick="resetHwid('${k.key}')">Sıfırla</button><button class="btn-danger" onclick="doAction('${k.key}','delete')">Sil</button>${k.banned ? `<button class="btn-reset" style="color:#10b981; border-color:rgba(16,185,129,0.3);" onclick="doAction('${k.key}','unban')">Aç</button>` : `<button class="btn-reset" style="color:#f43f5e; border-color:rgba(244,63,94,0.3);" onclick="doAction('${k.key}','ban')">Ban</button>`}</div></td></tr>`;
        });
        h+='</table></div>';
        document.getElementById('keysList').innerHTML=h;
        loadDashboard();
    });
}

function loadLogs(){
    fetch('/api/get_logs').then(r=>r.json()).then(logs=>{
        if(!logs.length){document.getElementById('logsList').innerHTML='<div style="text-align:center;padding:40px;color:#71717a;font-size:14px;">Henüz giriş kaydı yok.</div>'; return;}
        let h='<div class="table-container"><table><tr><th>Kullanıcı</th><th>Rol</th><th>IP</th><th>Son Giriş</th><th>Giriş</th></tr>';
        logs.forEach(l=>{
            let r=l.role==='admin'?'<span class="tag" style="background:var(--accent-glow-2);color:var(--accent-1);border:1px solid var(--accent-glow);box-shadow:0 0 10px var(--accent-glow-2)">Admin</span>':'<span class="tag" style="background:rgba(59,130,246,.15);color:#60a5fa;border:1px solid rgba(59,130,246,.3)">Kullanıcı</span>';
            h+=`<tr><td><b style="color:#fff">${l.username}</b></td><td>${r}</td><td style="font-family:monospace;font-size:12px;color:#a1a1aa;">${l.ip}</td><td style="font-size:12px;color:#71717a;">${new Date(l.login_time*1000).toLocaleString('tr-TR')}</td><td><b style="color:#34d399">${l.login_count}</b></td></tr>`
        });
        h+='</table></div>';
        document.getElementById('logsList').innerHTML=h;
    });
}

function generateKeys(){
    showAuthModal("Admin Lisans Şifrenizi girin:", function(pass){
        let d={days:document.getElementById('keyDays').value,hours:document.getElementById('keyHours').value,count:document.getElementById('keyCount').value,max_devices:document.getElementById('keyLimit').value, auth_pass: pass};
        fetch('/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); loadKeys(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function generateCustomKey(){
    let c=document.getElementById('customKey').value.toUpperCase().trim();
    if(c.length<4)return alert('En az 4 karakter.');
    showAuthModal("Admin Lisans Şifrenizi girin:", function(pass){
        let d={custom_key:c,days:document.getElementById('customDays').value,hours:0,count:1,max_devices:document.getElementById('customLimit').value, auth_pass: pass};
        fetch('/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); document.getElementById('customKey').value=''; loadKeys(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function doAction(k, a){
    if(a==='delete' && !confirm('Bu keyi kalıcı olarak silmek istediğinize emin misiniz?')) return;
    if(a==='ban' && !confirm('Bu keyi banlamak istediğinize emin misiniz?')) return;
    showAuthModal("İşlemi onaylamak için Admin Lisans Şifrenizi girin:", function(pass){
        fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:k,action:a,auth_pass:pass})}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); loadKeys(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function deleteAllKeys(){
    if(!confirm('⚠️ DİKKAT! TÜM KEYLER kalıcı olarak silinecek. Bu işlem GERİ ALINAMAZ!\\n\\nDevam etmek istiyor musunuz?')) return;
    if(!confirm('🚨 SON UYARI 🚨\\n\\nSistemdeki TÜM KEYLER silinecek ve kurtarılamayacak.\\n\\nGERÇEKTEN Emin misiniz?')) return;
    showAuthModal("Tüm keyleri silmek için Admin Lisans Şifrenizi girin:", function(pass){
        fetch('/api/delete_all_keys',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({auth_pass:pass, scope:'admin'})}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); alert('✅ ' + (x.message||'Tüm keyler silindi!')); loadKeys(); loadDashboard(); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function resetHwid(k){
    if(!confirm('Bu keyin HWID bilgilerini sıfırlamak istediğinize emin misiniz?'))return;
    showAuthModal("HWID sıfırlamak için Admin Lisans Şifrenizi girin:", function(pass){
        fetch('/api/reset_hwid',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:k,auth_pass:pass})}).then(r=>r.json()).then(x=>{
            if(x.status){ closeAuthModal(); loadKeys(); alert('HWID sıfırlandı!'); }
            else{ var err=document.getElementById('authError'); err.innerText=x.reason||'Hatalı Şifre!'; err.style.color="#fb7185"; err.style.display='block'; document.getElementById('authPasswordInput').value=''; }
        }).catch(()=>{
            var err = document.getElementById('authError');
            err.innerText = "Sunucu Hatası!";
            err.style.color = "#fb7185";
            err.style.display = 'block';
        });
    });
}

function populateDeviceDropdown(){
    fetch('/api/get_keys?filter=all').then(r=>r.json()).then(keys=>{
        let sel=document.getElementById('deviceKeySelect');
        if(!sel) return;
        sel.innerHTML='<option value="">— Key Seçin —</option>';
        keys.forEach(k=>{
            let opt=document.createElement('option');
            opt.value=k.key;
            opt.textContent=k.key+' — '+(k.player_name !== '-' ? k.player_name : 'atanmamış')+' / '+(k.usage_count || 0)+' giriş';
            sel.appendChild(opt);
        });
    });
}

function loadDevicesForSelectedKey(){
    let key=document.getElementById('deviceKeySelect').value;
    if(!key){ document.getElementById('keyDeviceDetail').innerHTML='<div style="text-align:center;padding:30px;color:#71717a">Lütfen bir key seçin.</div>'; return; }
    let detail=document.getElementById('keyDeviceDetail');
    detail.innerHTML='<div style="text-align:center;padding:30px;color:#71717a">Yükleniyor...</div>';
    fetch('/api/get_key_devices/'+encodeURIComponent(key)).then(r=>r.json()).then(d=>{
        if(!d.status){ detail.innerHTML='<div style="text-align:center;padding:30px;color:#f43f5e">'+(d.msg||'Hata')+'</div>'; return; }
        let statusTag = d.banned ? '<span class="tag tag-no">Banlı</span>' : '<span class="tag tag-ok">Aktif</span>';
        let html = '<div class="dash-grid" style="margin-bottom:20px">';
        html += '<div class="dash-card total"><div class="dc-top"><div class="dc-icon">🔑</div></div><div class="dc-val" style="font-size:18px;word-break:break-all">'+d.key+'</div><div class="dc-lbl">Key</div></div>';
        html += '<div class="dash-card usage"><div class="dc-top"><div class="dc-icon">🔄</div></div><div class="dc-val">'+(d.usage_count||0)+'</div><div class="dc-lbl">Toplam Giriş</div></div>';
        html += '<div class="dash-card device"><div class="dc-top"><div class="dc-icon">📱</div></div><div class="dc-val">'+(d.devices?d.devices.length:0)+' / '+d.max_devices+'</div><div class="dc-lbl">Cihaz</div></div>';
        html += '<div class="dash-card active"><div class="dc-top"><div class="dc-icon">✓</div></div><div class="dc-val">'+statusTag+'</div><div class="dc-lbl">Durum</div></div>';
        html += '</div>';
        if(!d.devices || d.devices.length === 0){
            html += '<div style="text-align:center;padding:30px;color:#71717a">Bu key ile henüz hiçbir cihaz giriş yapmamış.</div>';
        } else {
            html += '<div class="table-container"><table><tr><th>HWID</th><th>Oyuncu</th><th>ID</th><th>İlk</th><th>Son</th><th>Giriş</th></tr>';
            d.devices.forEach(dv=>{
                html += '<tr><td style="font-family:monospace;font-size:11px;color:#e5e7eb">'+dv.hwid+'</td><td><b style="color:#fff">'+dv.player_name+'</b></td><td style="color:#71717a;font-family:monospace">'+dv.player_uid+'</td><td style="font-size:11px;color:#a1a1aa">'+(dv.first_seen?new Date(dv.first_seen*1000).toLocaleString('tr-TR'):'—')+'</td><td style="font-size:11px;color:#a1a1aa">'+(dv.last_used?new Date(dv.last_used*1000).toLocaleString('tr-TR'):'—')+'</td><td><b style="color:var(--accent-1)">'+dv.usage_count+'</b></td></tr>';
            });
            html += '</table></div>';
        }
        detail.innerHTML = html;
    }).catch(()=>{ detail.innerHTML='<div style="text-align:center;padding:30px;color:#f43f5e">Sunucu hatası</div>'; });
}

// ================= ESER SİTESİ YÖNETİMİ =================
function loadEserKeys() {
    let list = document.getElementById('eserKeysList');
    list.innerHTML = '<div style="text-align:center;padding:30px;color:#71717a">Eser sitesinden veriler çekiliyor...</div>';
    fetch('/api/bridge/get_eser_keys').then(r => r.json()).then(keys => {
        if(keys.error) { list.innerHTML = '<div style="text-align:center;padding:30px;color:#f43f5e">Hata: ' + keys.error + '</div>'; return; }
        if(!keys.length) { list.innerHTML = '<div style="text-align:center;padding:30px;color:#71717a">Eser henüz key üretmemiş.</div>'; return; }
        let h = '<div class="table-container"><table><tr><th>KEY</th><th>KALAN SÜRE</th><th>CİHAZ DURUMU</th><th>DURUM</th><th>İŞLEM</th></tr>';
        keys.forEach(k => {
            let st = k.banned ? '<span class="tag tag-no">BANLI</span>' : '<span class="tag tag-ok">AKTİF</span>';
            let btn = k.banned ? `<button class="btn-reset" onclick="eserAction('${k.key}','unban')">Aç</button>` : `<button class="btn-reset" style="color:#f43f5e" onclick="eserAction('${k.key}','ban')">Banla</button>`;
            let sureText = ""; if (k.days > 0) sureText = k.days + " Gün"; else if (k.hours > 0) sureText = k.hours + " Saat"; else if (k.minutes > 0) sureText = k.minutes + " Dakika"; else sureText = "Bitti";
            let cihazText = `<b style="color:var(--accent-1)">${k.hwid_count}</b> / ${k.max_devices}`;
            h += `<tr><td><span class="key-code">${k.key}</span></td><td>${sureText}</td><td>${cihazText}</td><td>${st}</td><td>${btn} <button class="btn-danger" onclick="eserAction('${k.key}','delete')">Sil</button></td></tr>`;
        });
        h += '</table></div>';
        list.innerHTML = h;
    }).catch(() => { list.innerHTML = '<div style="text-align:center;padding:30px;color:#f43f5e">Bağlantı Hatası!</div>'; });
}

function eserAction(key, action) {
    if(!confirm('Emin misiniz?')) return;
    fetch('/api/bridge/eser_action', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ key: key, action: action }) })
    .then(r => r.json()).then(d => { if(d.status) loadEserKeys(); else alert('Hata: ' + (d.error || 'İşlem başarısız')); });
}

// ================= UZAKTAN SİTE KONTROLÜ =================
function toggleEserSite(mode) {
    let msg = mode === 'on' ? 'SİTEYİ KAPATMAK istediğinize emin misiniz?\\n\\nEser\\'in sitesi tamamen kapanacak ve kimse giriş yapamayacak.' : 'Siteyi açmak istediğinize emin misiniz?';
    if(!confirm(msg)) return;
    fetch('/api/bridge/toggle_eser_site', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({mode: mode})
    }).then(r => r.json()).then(d => {
        if(d.status) { alert('✅ ' + (mode === 'on' ? 'Site kapatıldı!' : 'Site açıldı!')); }
        else { alert('Hata: ' + (d.error || 'İşlem başarısız')); }
    }).catch(() => alert('Bağlantı hatası!'));
}

function panicButton(){if(confirm('⚠️ DİKKAT! Tüm keyler banlanacak. Onaylıyor musunuz?')){fetch('/api/panic',{method:'POST'}).then(r=>r.json()).then(d=>{alert(d.message);location.href='/';});}}
function restoreButton(){if(confirm('Sistem eski haline döndürülecek. Onaylıyor musunuz?')){fetch('/api/restore',{method:'POST'}).then(r=>r.json()).then(d=>{alert(d.message);location.href='/';});}}

window.onload = function(){ if(window.applyLang) window.applyLang(); loadDashboard(); };
</script>
"""

UNBAN_LOGIN_HTML = BASE_CSS + """
<div class="bg-grid"></div>
<div class="login-wrapper">
    <div class="login-box">
        <div class="login-logo-circle" style="background:linear-gradient(135deg,#f59e0b,#ef4444);">🛡</div>
        <div class="login-title">UNBAN</div>
        <div class="login-sub">SECURITY MODULE</div>
        <div class="login-inputs" style="margin-top:20px;">
            <div class="input-wrapper"><label>USERNAME</label><input type="text" id="userInput" placeholder="Enter username" style="text-align:center;"></div>
            <div class="input-wrapper"><label>PASSWORD</label><input type="password" id="keyInput" placeholder="••••••••" style="text-align:center;"></div>
        </div>
        <button class="btn-login" onclick="unbanLogin()">🔓 UNLOCK PANEL</button>
        <div class="login-error" id="loginError" style="display:none; color:#fb7185; margin-top:18px; font-size:13px; font-weight:800;"></div>
    </div>
</div>
<script>
function unbanLogin(){
    var user=document.getElementById('userInput').value.trim();
    var key=document.getElementById('keyInput').value;
    var errBox=document.getElementById('loginError');
    errBox.style.display = 'none';
    var fd=new FormData();fd.append('username',user);fd.append('password',key);
    fetch('/unban_login',{method:'POST',body:fd}).then(r=>r.json()).then(d=>{
        if(d.status){ location.href='/unban'; }
        else{ errBox.innerText = d.reason || 'HATALI GİRİŞ'; errBox.style.display = 'block'; }
    }).catch(()=>{errBox.innerText = "Sunucuya bağlanılamadı."; errBox.style.display = 'block';});
}
</script>
"""

UNBAN_HTML = BASE_CSS + """
<div class="bg-grid"></div>
<div class="login-wrapper">
    <div class="login-box" style="max-width:700px">
        <div class="login-title" style="color:#f87171">IP Unban Panel</div>
        <div class="login-sub">Security Management</div>
        <div class="input-wrapper" style="margin-bottom:20px; text-align:left;">
            <label>IP Adresi</label>
            <input type="text" id="ipInput" placeholder="Örn: 185.123.45.67" style="width:100%; background:rgba(0,0,0,0.7); border:1px solid var(--glass-border); border-radius:12px; padding:16px; color:#fff; font-size:15px;">
        </div>
        <button class="btn-login" onclick="unbanIp()" style="background:linear-gradient(135deg,#f59e0b,#ef4444);color:#fff; margin-bottom:10px;">Banı Kaldır</button>
        <button class="btn-login" style="background:rgba(255,255,255,.05); border:1px solid var(--glass-border); color:#fff;" onclick="loadBans()">Listeyi Yenile</button>
        <div class="login-error" id="statusText" style="display:none; margin-top:15px;"></div>
        <div id="bansList" style="margin-top:30px; text-align:left;"></div>
        <a href="/unban_logout" class="btn-login" style="margin-top:20px; background:rgba(244,63,94,0.15); border:1px solid rgba(244,63,94,0.4); color:#fb7185; display:block; text-align:center; text-decoration:none;">Çıkış Yap</a>
    </div>
</div>
<script>
function unbanIp(){
    var ip=document.getElementById('ipInput').value.trim(),status=document.getElementById('statusText');
    if(!ip){status.style.display='block';status.innerText='IP girin!';return}
    fetch('/api/unban_ip',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ip:ip})}).then(r=>r.json()).then(d=>{
        if(d.status){status.style.display='block';status.style.color='#34d399';status.innerText='Ban kaldırıldı!';document.getElementById('ipInput').value='';loadBans()}
        else{status.style.display='block';status.style.color='#fb7185';status.innerText='Hata: '+(d.message||'Bilinmeyen')}
    })
}
function loadBans(){
    fetch('/bans').then(r=>r.json()).then(b=>{
        var h='';
        if(!b.length)h='<div style="text-align:center;padding:20px;color:#71717a;font-size:14px;">Banlı IP yok.</div>';
        else{
            h='<div class="table-container"><table><tr><th>#</th><th>IP</th><th>Tarih</th><th>İşlem</th></tr>';
            b.forEach(function(x,i){h+='<tr><td>'+(i+1)+'</td><td style="font-family:monospace; color:#e5e7eb;">'+x.ip+'</td><td style="font-size:12px;color:#71717a;">'+new Date(x.ban_time*1000).toLocaleString('tr-TR')+'</td><td><button class="btn-reset" onclick="unbanIpDirect(\\''+x.ip+'\\')">Kaldır</button></td></tr>'});
            h+='</table></div>'
        }
        document.getElementById('bansList').innerHTML=h
    })
}
function unbanIpDirect(ip){
    if(!confirm(ip+' banını kaldırmak istiyor musunuz?'))return;
    fetch('/api/unban_ip',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ip:ip})}).then(r=>r.json()).then(d=>{if(d.status)loadBans()})
}
window.onload=loadBans;
</script>
"""

# ================= YARDIMCI FONKSİYONLAR =================
def init_config():
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG.copy())
    else:
        cfg=load_config()
        changed=False
        for k,v in DEFAULT_CONFIG.items():
            if k not in cfg: cfg[k]=v; changed=True
        if changed: save_config(cfg)

def load_config():
    try:
        with open(CONFIG_PATH,'r') as f: return json.load(f)
    except: return DEFAULT_CONFIG.copy()

def save_config(config):
    with open(CONFIG_PATH,'w') as f: json.dump(config,f,indent=4)

def init_db():
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS keys (key TEXT PRIMARY KEY, expired_at INTEGER, banned INTEGER DEFAULT 0, hwid TEXT, created_at INTEGER DEFAULT 0, usage_count INTEGER DEFAULT 0, last_used INTEGER DEFAULT 0, player_name TEXT DEFAULT '-', player_uid TEXT DEFAULT '-', max_devices INTEGER DEFAULT 1, created_by TEXT DEFAULT 'admin', ban_reason TEXT DEFAULT '')''')
    try:c.execute("ALTER TABLE keys ADD COLUMN created_by TEXT DEFAULT 'admin'")
    except:pass
    try:c.execute("ALTER TABLE keys ADD COLUMN ban_reason TEXT DEFAULT ''")
    except:pass
    c.execute('''CREATE TABLE IF NOT EXISTS devices (id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT, hwid TEXT, player_name TEXT DEFAULT '-', player_uid TEXT DEFAULT '-', first_seen INTEGER DEFAULT 0, last_used INTEGER DEFAULT 0, usage_count INTEGER DEFAULT 1, UNIQUE(key, hwid))''')
    c.execute('''CREATE TABLE IF NOT EXISTS admin_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, role TEXT, ip TEXT, user_agent TEXT, device_name TEXT DEFAULT 'Bilinmiyor', login_time INTEGER)''')
    try:c.execute("ALTER TABLE admin_logs ADD COLUMN device_name TEXT DEFAULT 'Bilinmiyor'")
    except:pass
    c.execute('''CREATE TABLE IF NOT EXISTS ip_bans (ip TEXT PRIMARY KEY, ban_time INTEGER)''')
    conn.commit();conn.close()

init_config();init_db()

def get_real_ip():
    f=request.headers.get('X-Forwarded-For')
    if f: return f.split(',')[0].strip()
    return request.remote_addr or 'Bilinmiyor'

def is_ip_banned(ip):
    try:
        conn=sqlite3.connect(DB_PATH);c=conn.cursor()
        c.execute("SELECT ip FROM ip_bans WHERE ip=?",(ip,))
        row=c.fetchone();conn.close()
        return row is not None
    except: return False

def log_login(username,role,ip,user_agent,device_name):
    try:
        conn=sqlite3.connect(DB_PATH);c=conn.cursor()
        c.execute("INSERT INTO admin_logs (username, role, ip, user_agent, device_name, login_time) VALUES (?, ?, ?, ?, ?, ?)",(username,role,ip,user_agent,device_name,int(time.time())))
        conn.commit();conn.close()
    except Exception as e: print("Log error:",e)

def log_device(c,key,hwid,player_name,player_uid):
    now=int(time.time())
    try:
        c.execute("INSERT INTO devices (key, hwid, player_name, player_uid, first_seen, last_used, usage_count) VALUES (?,?,?,?,?,?,1)",(key,hwid,player_name,player_uid,now,now))
    except sqlite3.IntegrityError:
        c.execute("UPDATE devices SET player_name=?, player_uid=?, last_used=?, usage_count=usage_count+1 WHERE key=? AND hwid=?",(player_name,player_uid,now,key,hwid))

@app.before_request
def check_ip_ban():
    if request.path in ['/api/unban_ip','/unban','/bans','/unban_login','/unban_logout','/khaled_login','/khaled_logout','/feedback','/feedback_photo','/hwid_check','/api/loader/check','/api/download-file','/api/version','/api/bridge/get_eser_keys','/api/bridge/eser_action','/api/bridge/toggle_eser_site']:
        return None
    real_ip=get_real_ip()
    if real_ip and is_ip_banned(real_ip):
        if request.path.startswith('/api/'): return jsonify({"error":"Not Found"}),404
        abort(404)
    return None

# ================= ROUTE'LAR =================
@app.route('/unban_login',methods=['POST'])
def unban_login():
    config=load_config()
    if request.form.get('username','').strip()==config.get('admin_user') and request.form.get('password','').strip()==config.get('admin_pass'):
        session['unban_logged_in']=True
        return jsonify({"status":True})
    return jsonify({"status":False,"reason":"KULLANICI VEYA ŞİFRE HATALI"})

@app.route('/unban_logout')
def unban_logout():
    session.pop('unban_logged_in',None)
    return redirect('/unban')

@app.route('/unban')
def unban_page():
    if not session.get('unban_logged_in'): return UNBAN_LOGIN_HTML
    return UNBAN_HTML

@app.route('/bans')
def get_bans():
    if not session.get('unban_logged_in'): return jsonify({"error":"Unauthorized"}),401
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("SELECT ip, ban_time FROM ip_bans ORDER BY ban_time DESC")
    rows=c.fetchall();conn.close()
    return jsonify([{"ip":r[0],"ban_time":r[1]} for r in rows])

@app.route('/khaled_login',methods=['POST'])
def khaled_login():
    config=load_config()
    username=request.form.get('username','').strip()
    if username==config.get('user_user') and request.form.get('password','').strip()==config.get('user_pass'):
        session['khaled_logged_in']=True
        log_login(username,'user',get_real_ip(),request.headers.get('User-Agent','-'),'Bilinmiyor')
        return jsonify({"status":True})
    return jsonify({"status":False,"reason":"KULLANICI VEYA ŞİFRE HATALI"})

@app.route('/khaled_logout')
def khaled_logout():
    session.pop('khaled_logged_in',None)
    return redirect('/khaledÖzelPanel31')

@app.route('/khaledÖzelPanel31')
def khaled_page():
    if not session.get('khaled_logged_in'): return KHALED_LOGIN_HTML
    return USER_HTML

@app.route('/')
def home(): return LOGIN_HTML

@app.route('/connect',methods=['POST'])
def connect():
    config=load_config()
    if request.is_json:
        data = request.get_json()
        username = data.get('username', '')
        user_key = data.get('user_key', '')
        serial = data.get('serial', '')
        hwid_new = data.get('hwid', '')
        player_name = data.get('player_name', '-')
        player_uid = data.get('player_uid', '-')
    else:
        username = request.form.get('username', '').strip()
        user_key = request.form.get('user_key', '').strip()
        serial = request.form.get('serial', '')
        hwid_new = request.form.get('hwid', '')
        player_name = request.form.get('player_name', '-')
        player_uid = request.form.get('player_uid', '-')

    final_hwid = hwid_new if hwid_new else serial
    real_ip=get_real_ip()
    user_agent = request.headers.get('User-Agent', '-')

    if config.get('panic_mode')==True:
        if username==config.get('admin_user') and user_key==config.get('admin_pass'):
            session['admin_logged_in']=True
            log_login(username,'admin',real_ip,user_agent,'-')
            return jsonify({"status":True,"data":"OK","days":999,"role":"admin","redirect_url":"/"+config.get('admin_path','Azrailbaba_panel31')})
        return jsonify({"status":False,"reason":"SİSTEM KİLİTLENDİ"})

    if username==config.get('admin_user') and user_key==config.get('admin_pass'):
        session['admin_logged_in']=True
        log_login(username,'admin',real_ip,user_agent,'-')
        return jsonify({"status":True,"data":"OK","days":999,"role":"admin","redirect_url":"/"+config.get('admin_path','Azrailbaba_panel31')})

    if not user_key: return jsonify({"status":False,"reason":"KULLANICI VEYA ŞİFRE HATALI"})

    try:
        conn=sqlite3.connect(DB_PATH);c=conn.cursor()
        c.execute("SELECT expired_at, banned, hwid, max_devices FROM keys WHERE key=?",(user_key,))
        row=c.fetchone()
        if not row:
            conn.close()
            return jsonify({"status":False,"reason":"KULLANICI VEYA ŞİFRE HATALI"})

        expired_at,banned,db_hwid,max_devices=row

        if banned==1:
            conn.close()
            return jsonify({"status":False,"reason":"KEY BANLI"})

        if expired_at<int(time.time()):
            conn.close()
            return jsonify({"status":False,"reason":"SÜRESİ BİTMİŞ"})

        if not db_hwid or db_hwid.strip() == "":
            c.execute("UPDATE keys SET hwid=?,last_used=?,usage_count=usage_count+1,player_name=?,player_uid=? WHERE key=?",(final_hwid,int(time.time()),player_name,player_uid,user_key))
            log_device(c,user_key,final_hwid,player_name,player_uid)
            conn.commit()
        else:
            hwid_list=db_hwid.split(",")
            if final_hwid not in hwid_list and final_hwid != "":
                if len(hwid_list)>=max_devices:
                    conn.close()
                    return jsonify({"status":False,"reason":"MAX DEVICE REACHED"})
                c.execute("UPDATE keys SET hwid=?,last_used=?,usage_count=usage_count+1,player_name=?,player_uid=? WHERE key=?",(db_hwid+","+final_hwid,int(time.time()),player_name,player_uid,user_key))
                log_device(c,user_key,final_hwid,player_name,player_uid)
                conn.commit()
            else:
                c.execute("UPDATE keys SET last_used=?,usage_count=usage_count+1,player_name=?,player_uid=? WHERE key=?",(int(time.time()),player_name,player_uid,user_key))
                log_device(c,user_key,final_hwid,player_name,player_uid)
                conn.commit()

        kalan=max(0,int((expired_at-time.time())/86400))
        conn.close()
        return jsonify({"status":True,"data":{"token":token_for(user_key,final_hwid),"rng":int(time.time()),"days":kalan,"hwid":final_hwid}})
    except Exception as e:
        return jsonify({"status":False,"reason":"SUNUCU HATASI: "+str(e)})

@app.route('/api/loader/check', methods=['POST'])
def loader_check():
    data = request.get_json(silent=True) or {}
    user_key = data.get('key', '').strip()
    hwid = data.get('hwid', 'unknown')
    if not user_key: return jsonify({"status": "error", "msg": "Anahtar eksik"}), 400
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT expired_at, banned, hwid, max_devices FROM keys WHERE key=?", (user_key,))
        row = c.fetchone()
        if not row:
            conn.close()
            return jsonify({"status": "fail", "msg": "Geçersiz anahtar"}), 403
        expired_at, banned, db_hwid, max_devices = row
        if banned == 1:
            conn.close()
            return jsonify({"status": "fail", "msg": "Anahtar banlı"}), 403
        if expired_at < int(time.time()):
            conn.close()
            return jsonify({"status": "fail", "msg": "Süresi dolmuş"}), 403
        if not db_hwid or db_hwid == "":
            c.execute("UPDATE keys SET hwid=?, last_used=? WHERE key=?", (hwid, int(time.time()), user_key))
            conn.commit()
        else:
            hwid_list = db_hwid.split(",")
            if hwid != 'unknown' and hwid not in hwid_list:
                if len(hwid_list) >= max_devices:
                    conn.close()
                    return jsonify({"status": "fail", "msg": "Cihaz limiti dolu"}), 403
                c.execute("UPDATE keys SET hwid=?, last_used=? WHERE key=?", (db_hwid + "," + hwid, int(time.time()), user_key))
                conn.commit()
            else:
                c.execute("UPDATE keys SET last_used=? WHERE key=?", (int(time.time()), user_key))
                conn.commit()
        conn.close()
        return jsonify({"status": "ok", "msg": "Doğrulandı"})
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/download-file', methods=['GET'])
def download_file():
    token = request.args.get('token', '')
    filename = request.args.get('file', '')
    if not token or not filename: return jsonify({"error": "Yetkisiz"}), 401
    filepath = os.path.join(STATIC_DIR, filename)
    if not os.path.exists(filepath): return jsonify({"error": "Dosya bulunamadı"}), 404
    return send_file(filepath, as_attachment=True)

@app.route('/api/version', methods=['GET'])
def api_version():
    config = load_config()
    return jsonify({"version": config.get('latest_version', '4.2.0')})

@app.route('/hwid_check',methods=['POST'])
def hwid_check(): return jsonify({"status":True})

@app.route('/heartbeat',methods=['POST'])
def heartbeat(): return jsonify({"status":True})

@app.route('/api/get_keys')
def get_keys():
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("SELECT key,expired_at,banned,hwid,created_at,usage_count,last_used,player_name,player_uid,max_devices,created_by FROM keys ORDER BY created_at DESC")
    rows=c.fetchall();conn.close()
    keys=[];now=int(time.time())
    for r in rows:
        t=max(0,int(r[1]-now))
        keys.append({"key":r[0],"expires":r[1],"banned":bool(r[2]),"hwid":r[3] if r[3] else None,"created":r[4],"usage_count":r[5],"last_used":r[6],"player_name":r[7] if r[7] else "-","player_uid":r[8] if r[8] else "-","max_devices":r[9] if r[9] else 1,"created_by":r[10] if r[10] else "admin","days":t//86400,"hours":(t%86400)//3600,"minutes":(t%3600)//60})
    return jsonify(keys)

@app.route('/api/get_devices')
def get_devices():
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("SELECT key,hwid,player_name,player_uid,first_seen,last_used,usage_count FROM devices ORDER BY last_used DESC")
    rows=c.fetchall();conn.close()
    return jsonify([{"key":r[0],"hwid":r[1],"player_name":r[2] if r[2] else "-","player_uid":r[3] if r[3] else "-","first_seen":r[4],"last_used":r[5],"usage_count":r[6]} for r in rows])

@app.route('/api/get_key_devices/<path:key_code>')
def get_key_devices(key_code):
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("""SELECT d.hwid, d.player_name, d.player_uid, d.first_seen, d.last_used, d.usage_count
                 FROM devices d WHERE d.key = ? ORDER BY d.last_used DESC""", (key_code,))
    rows = c.fetchall()
    c.execute("SELECT key, player_name, player_uid, usage_count, created_at, last_used, max_devices, banned FROM keys WHERE key=?", (key_code,))
    key_info = c.fetchone()
    conn.close()
    if not key_info:
        return jsonify({"status": False, "msg": "Key bulunamadı"})
    devices = []
    for r in rows:
        devices.append({"hwid": r[0], "player_name": r[1], "player_uid": r[2], "first_seen": r[3], "last_used": r[4], "usage_count": r[5]})
    return jsonify({"status": True, "key": key_info[0], "player_name": key_info[1], "player_uid": key_info[2], "usage_count": key_info[3], "created_at": key_info[4], "last_used": key_info[5], "max_devices": key_info[6], "banned": bool(key_info[7]), "devices": devices})

@app.route('/api/get_logs')
def get_logs():
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("SELECT username,role,ip,user_agent,device_name,MAX(login_time) as last_time,COUNT(*) as login_count FROM admin_logs GROUP BY username,ip ORDER BY last_time DESC")
    rows=c.fetchall();conn.close()
    return jsonify([{"username":r[0],"role":r[1],"ip":r[2],"user_agent":r[3],"device_name":r[4],"login_time":r[5],"login_count":r[6]} for r in rows])

@app.route('/api/get_my_keys')
def get_my_keys():
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("SELECT key,expired_at,banned,hwid,created_at,usage_count,last_used,player_name,player_uid,max_devices,ban_reason FROM keys WHERE created_by='Khaled' ORDER BY created_at DESC")
    rows=c.fetchall();conn.close()
    keys=[];now=int(time.time())
    for r in rows:
        t=max(0,int(r[1]-now))
        keys.append({"key":r[0],"expires":r[1],"banned":bool(r[2]),"hwid":r[3] if r[3] else None,"created":r[4],"usage_count":r[5],"last_used":r[6],"player_name":r[7] if r[7] else "-","player_uid":r[8] if r[8] else "-","max_devices":r[9] if r[9] else 1,"ban_reason":r[10] if r[10] else "","days":t//86400,"hours":(t%86400)//3600,"minutes":(t%3600)//60})
    return jsonify(keys)

@app.route('/api/generate',methods=['POST'])
def generate_key():
    data=request.json
    auth_pass = data.get('auth_pass', '')
    config = load_config()
    if auth_pass != config.get('admin_key_pass'):
        return jsonify({"status":False,"reason":"YETKİSİZ: Hatalı Admin Lisans Şifresi!"})
    days=int(data.get('days',30));hours=int(data.get('hours',0))
    count=min(int(data.get('count',1)),50);custom=data.get('custom_key','').strip().upper()
    maxd=int(data.get('max_devices',1))
    conn=sqlite3.connect(DB_PATH);c=conn.cursor();now=int(time.time());new=[]
    for _ in range(count):
        nk=custom if custom and count==1 else "AZR-"+"-".join(''.join(random.choices(string.ascii_uppercase+string.digits,k=4)) for _ in range(3))
        try:
            c.execute("INSERT INTO keys (key,expired_at,banned,hwid,created_at,max_devices,created_by) VALUES (?,?,0,'',?,?,'admin')",(nk,now+(days*86400)+(hours*3600),now,maxd))
            new.append(nk)
        except sqlite3.IntegrityError: pass
    conn.commit();conn.close()
    return jsonify({"status":True,"keys":new})

@app.route('/api/generate_my_key',methods=['POST'])
def generate_my_key():
    data=request.json
    auth_pass = data.get('auth_pass', '')
    config = load_config()
    if auth_pass != config.get('user_key_pass'):
        return jsonify({"status":False,"reason":"YETKİSİZ: Hatalı Khaled Lisans Şifresi!"})
    days=int(data.get('days',30));hours=int(data.get('hours',0))
    count=min(int(data.get('count',1)),50);custom=data.get('custom_key','').strip().upper()
    maxd=int(data.get('max_devices',1))
    conn=sqlite3.connect(DB_PATH);c=conn.cursor();now=int(time.time());new=[]
    for _ in range(count):
        nk=custom if custom and count==1 else "KHL-"+"-".join(''.join(random.choices(string.ascii_uppercase+string.digits,k=4)) for _ in range(3))
        try:
            c.execute("INSERT INTO keys (key,expired_at,banned,hwid,created_at,max_devices,created_by) VALUES (?,?,0,'',?,?,'Khaled')",(nk,now+(days*86400)+(hours*3600),now,maxd))
            new.append(nk)
        except sqlite3.IntegrityError: pass
    conn.commit();conn.close()
    return jsonify({"status":True,"keys":new})

@app.route('/api/delete_all_keys', methods=['POST'])
def delete_all_keys():
    data = request.json or {}
    auth_pass = data.get('auth_pass', '')
    scope = data.get('scope', 'admin')
    config = load_config()

    if scope == 'admin':
        if auth_pass != config.get('admin_key_pass'):
            return jsonify({"status": False, "reason": "YETKİSİZ: Hatalı Admin Lisans Şifresi!"})
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM keys")
        count = c.fetchone()[0]
        c.execute("DELETE FROM keys")
        c.execute("DELETE FROM devices")
        conn.commit()
        conn.close()
        return jsonify({"status": True, "message": f"Tüm keyler silindi! ({count} key)"})
    else:
        if auth_pass != config.get('user_key_pass'):
            return jsonify({"status": False, "reason": "YETKİSİZ: Hatalı Khaled Lisans Şifresi!"})
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT key FROM keys WHERE created_by='Khaled'")
        khaled_keys = [r[0] for r in c.fetchall()]
        if not khaled_keys:
            conn.close()
            return jsonify({"status": True, "message": "Silinecek key yok."})
        placeholders = ",".join("?" * len(khaled_keys))
        c.execute(f"DELETE FROM keys WHERE created_by='Khaled'")
        c.execute(f"DELETE FROM devices WHERE key IN ({placeholders})", khaled_keys)
        conn.commit()
        conn.close()
        return jsonify({"status": True, "message": f"Khaled keyleri silindi! ({len(khaled_keys)} key)"})

@app.route('/api/action',methods=['POST'])
def action_key():
    data=request.json
    auth_pass = data.get('auth_pass', '')
    config = load_config()
    if auth_pass != config.get('admin_key_pass') and auth_pass != config.get('user_key_pass'):
        return jsonify({"status":False,"reason":"YETKİSİZ: Hatalı Lisans Şifresi!"})
    k=data.get('key');a=data.get('action')
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    if a=='delete':
        c.execute("DELETE FROM keys WHERE key=?",(k,))
        c.execute("DELETE FROM devices WHERE key=?",(k,))
    elif a=='ban': c.execute("UPDATE keys SET banned=1,ban_reason='admin' WHERE key=?",(k,))
    elif a=='unban': c.execute("UPDATE keys SET banned=0,ban_reason='' WHERE key=?",(k,))
    conn.commit();conn.close()
    return jsonify({"status":True})

@app.route('/api/reset_hwid', methods=['POST'])
def reset_hwid():
    data=request.json
    auth_pass = data.get('auth_pass', '')
    config = load_config()
    if auth_pass != config.get('admin_key_pass') and auth_pass != config.get('user_key_pass'):
        return jsonify({"status":False,"reason":"YETKİSİZ: Hatalı Lisans Şifresi!"})
    k = data.get('key')
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("UPDATE keys SET hwid='', player_name='-', player_uid='-' WHERE key=?",(k,))
    c.execute("DELETE FROM devices WHERE key=?",(k,))
    conn.commit();conn.close()
    return jsonify({"status":True})

@app.route('/api/panic',methods=['POST'])
def panic():
    config=load_config()
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("UPDATE keys SET banned=1,ban_reason='admin'")
    conn.commit();conn.close()
    config['panic_mode']=True;config['admin_user']='AKINCI';config['admin_pass']='121212'
    suffix=''.join(random.choices(string.ascii_lowercase+string.digits,k=8))
    config['admin_path']="Azrailbaba_panel31_"+suffix
    save_config(config)
    return jsonify({"status":True,"message":f"SİSTEM KİLİTLENDİ! Yeni Admin: AKINCI/121212 | Panel: /Azrailbaba_panel31_{suffix}"})

@app.route('/api/restore',methods=['POST'])
def restore():
    config=load_config()
    config['admin_user']='Emirbaba';config['admin_pass']='121212'
    config['user_user']='Khaled';config['user_pass']='123123'
    config['admin_path']='Azrailbaba_panel31';config['user_path']='khaledÖzelPanel31'
    config['panic_mode']=False
    save_config(config)
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("UPDATE keys SET banned=0,ban_reason=''")
    conn.commit();conn.close()
    return jsonify({"status":True,"message":"Sistem eski haline döndürüldü."})

@app.route('/api/unban_ip',methods=['POST'])
def unban_ip():
    if not (session.get('unban_logged_in') or session.get('admin_logged_in')):
        return jsonify({"status":False,"message":"Unauthorized"}),401
    ip=(request.json or {}).get('ip','').strip()
    if not ip: return jsonify({"status":False,"message":"IP boş"})
    conn=sqlite3.connect(DB_PATH);c=conn.cursor()
    c.execute("DELETE FROM ip_bans WHERE ip=?",(ip,))
    conn.commit();conn.close()
    return jsonify({"status":True})

@app.route('/feedback', methods=['POST', 'OPTIONS'])
def feedback():
    if request.method == 'OPTIONS':
        return make_response('', 200)
    import base64
    base64_image = request.form.get('base64_image', '') or ''
    caption = request.form.get('caption', '') or ''
    location = request.form.get('location', '') or 'Bilinmiyor'
    if not base64_image or not caption:
        return jsonify({"status": False, "error": "Eksik veri"})
    BOT_TOKEN = "9182642341:AAFh46nP0AyB9GAC215Hku-NKbl6HxGj-nA"
    CHAT_ID = "-1005771807219"
    PRIVATE_ID = "8370025217"
    if location and location != "Bilinmiyor" and "📍 Konum" not in caption:
        if "</pre>" in caption: caption = caption.replace("</pre>", f"📍 Konum : {location}\n</pre>")
        else: caption = caption + f"\n\n📍 Konum : {location}"
    try:
        base64_image = base64_image.strip()
        base64_image = urllib.parse.unquote(base64_image).replace(' ', '+').replace('\n', '').replace('\r', '')
        mp = len(base64_image) % 4
        if mp: base64_image += '=' * (4 - mp)
        image_bytes = base64.b64decode(base64_image, validate=False)
        if len(image_bytes) < 100 or len(image_bytes) > 10 * 1024 * 1024:
            return jsonify({"status": False, "error": "Resim boyutu hatası"})
        if len(caption) > 1024: caption = caption[:1020] + "..."
        def send_to_chat(chat_id):
            boundary = '----Boundary' + str(int(time.time() * 1000))
            body = b''
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode()
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode()
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="parse_mode"\r\n\r\nHTML\r\n'.encode()
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="screenshot.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()
            body += image_bytes + b'\r\n' + f'--{boundary}--\r\n'.encode()
            req = urllib.request.Request(f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto", data=body, headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
            try:
                response = urllib.request.urlopen(req, timeout=60)
                return {"ok": '"ok":true' in response.read().decode()}
            except: return {"ok": False}
        return jsonify({"status": send_to_chat(CHAT_ID).get("ok", False)})
    except Exception as e:
        return jsonify({"status": False, "error": str(e)})

@app.route('/<path:panel_name>')
def dynamic_panel(panel_name):
    config=load_config()
    if panel_name==config.get('admin_path'):
        return ADMIN_HTML
    elif panel_name==config.get('user_path'):
        if not session.get('khaled_logged_in'): return KHALED_LOGIN_HTML
        return USER_HTML
    abort(404)

@app.route('/favicon.ico')
def favicon():
    ico_path = os.path.join(STATIC_DIR, 'favicon.ico')
    png_path = os.path.join(STATIC_DIR, 'favicon.png')
    if os.path.exists(ico_path): return send_file(ico_path, mimetype='image/vnd.microsoft.icon')
    elif os.path.exists(png_path): return send_file(png_path, mimetype='image/png')
    return '', 204

@app.route('/apple-touch-icon.png')
@app.route('/apple-touch-icon-precomposed.png')
def apple_touch_icon():
    png_path = os.path.join(STATIC_DIR, 'favicon.png')
    if os.path.exists(png_path): return send_file(png_path, mimetype='image/png')
    return '', 204

@app.route('/check', methods=['POST', 'GET', 'OPTIONS'])
def check_key_ip():
    if request.method == 'OPTIONS': return make_response('', 200)
    d = request.json or {}
    key = (d.get('key') or '').strip()
    hwid = d.get('hwid', 'unknown')
    if not key or key == 'unknown':
        return jsonify({"status": False, "ip": "Bilinmiyor", "location": "Bilinmiyor", "full_location": "Bilinmiyor", "reason": "NO_KEY"})
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT banned, expired_at, hwid FROM keys WHERE key=?", (key,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({"status": False, "ip": "Bilinmiyor", "location": "Bilinmiyor", "full_location": "Bilinmiyor", "reason": "KEY_NOT_FOUND"})
    banned, expired_at, db_hwid = row
    real_ip = get_real_ip()
    if hwid != 'unknown' and (not db_hwid or db_hwid == ''):
        c.execute("UPDATE keys SET hwid=?, last_used=? WHERE key=?", (hwid, int(time.time()), key))
        conn.commit()
    conn.close()
    country = "Bilinmiyor"; city = "Bilinmiyor"; district = ""; zip_code = ""; region_name = ""; isp = ""; org = ""; timezone = ""; lat = ""; lon = ""
    if real_ip and real_ip not in ('Bilinmiyor', '127.0.0.1', '0.0.0.0'):
        try:
            geo_url = f"http://ip-api.com/json/{real_ip}?fields=status,country,countryCode,region,regionName,city,district,zip,lat,lon,timezone,isp,org,as,asname,mobile,proxy,hosting"
            geo_req = urllib.request.Request(geo_url, headers={'User-Agent': 'Mozilla/5.0'})
            geo_res = urllib.request.urlopen(geo_req, timeout=5)
            geo_data = json.loads(geo_res.read().decode())
            if geo_data.get('status') == 'success':
                country = geo_data.get('country', 'Bilinmiyor'); city = geo_data.get('city', 'Bilinmiyor')
                district = geo_data.get('district', ''); zip_code = geo_data.get('zip', '')
                region_name = geo_data.get('regionName', ''); isp = geo_data.get('isp', '')
                org = geo_data.get('org', ''); timezone = geo_data.get('timezone', '')
                lat = str(geo_data.get('lat', '')); lon = str(geo_data.get('lon', ''))
        except: pass
    short_location = f"{country}/{city}" if country != "Bilinmiyor" else "Bilinmiyor"
    return jsonify({"status": True, "ip": real_ip, "last_ip": real_ip, "hwid": hwid, "banned": bool(banned), "expired_at": expired_at, "country": country, "city": city, "district": district, "zip": zip_code, "region": region_name, "isp": isp, "org": org, "timezone": timezone, "lat": lat, "lon": lon, "location": short_location})

# ================= ESER SİTESİ BAĞLANTI API'LERİ =================
@app.route('/api/bridge/get_eser_keys')
def bridge_get_eser_keys():
    try:
        req = urllib.request.Request(ESER_SITE_URL + "/api/master_get_keys", data=b'{}', headers={'Content-Type': 'application/json'})
        res = urllib.request.urlopen(req, timeout=10)
        return make_response(res.read().decode(), 200, {'Content-Type': 'application/json'})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/api/bridge/eser_action', methods=['POST'])
def bridge_eser_action():
    try:
        data = request.json
        req = urllib.request.Request(ESER_SITE_URL + "/api/master_action", data=json.dumps(data).encode(), headers={'Content-Type': 'application/json'})
        res = urllib.request.urlopen(req, timeout=10)
        return make_response(res.read().decode(), 200, {'Content-Type': 'application/json'})
    except Exception as e:
        return jsonify({"status": False, "error": str(e)})

@app.route('/api/bridge/toggle_eser_site', methods=['POST'])
def bridge_toggle_eser_site():
    try:
        data = request.json
        req = urllib.request.Request(
            ESER_SITE_URL + "/api/master_toggle_site",
            data=json.dumps(data).encode(),
            headers={'Content-Type': 'application/json'}
        )
        res = urllib.request.urlopen(req, timeout=10)
        return make_response(res.read().decode(), 200, {'Content-Type': 'application/json'})
    except Exception as e:
        return jsonify({"status": False, "error": str(e)})

# ================= FAST GENERATE ENDPOINT =================
@app.route('/api/fast_generate', methods=['POST'])
def fast_generate():
    try:
        data = request.json or {}
        days = int(data.get('days', 30))
        hours = int(data.get('hours', 0))
        count = min(int(data.get('count', 1)), 50)
        custom_key = (data.get('custom_key') or '').strip().upper()
        max_devices = int(data.get('max_devices', 1))
        secret = data.get('secret', '')

        if secret != 'AZRAIL_FAST_KEY_2025':
            return jsonify({"status": False, "reason": "YETKİSİZ"})

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        now = int(time.time())
        new_keys = []

        for i in range(count):
            if custom_key and count == 1:
                nk = custom_key
            else:
                nk = "AZR-" + "-".join(
                    ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
                    for _ in range(3)
                )
            try:
                c.execute(
                    "INSERT INTO keys (key, expired_at, banned, hwid, created_at, max_devices, created_by) "
                    "VALUES (?, ?, 0, '', ?, ?, 'admin')",
                    (nk, now + (days * 86400) + (hours * 3600), now, max_devices)
                )
                new_keys.append(nk)
            except sqlite3.IntegrityError:
                if custom_key:
                    conn.close()
                    return jsonify({"status": False, "reason": "Bu key zaten mevcut!"})
        conn.commit()
        conn.close()

        return jsonify({"status": True, "keys": new_keys})
    except Exception as e:
        return jsonify({"status": False, "reason": str(e)})


@app.route('/api/fast_keys', methods=['GET'])
def fast_keys():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "SELECT key, expired_at, banned, hwid, created_at, usage_count, "
            "last_used, player_name, player_uid, max_devices, created_by "
            "FROM keys ORDER BY created_at DESC"
        )
        rows = c.fetchall()
        conn.close()

        keys = []
        now = int(time.time())
        for r in rows:
            t = max(0, int(r[1] - now))
            keys.append({
                "key": r[0],
                "expires": r[1],
                "banned": bool(r[2]),
                "hwid": r[3] if r[3] else None,
                "created": r[4],
                "usage_count": r[5],
                "last_used": r[6],
                "player_name": r[7] if r[7] else "-",
                "player_uid": r[8] if r[8] else "-",
                "max_devices": r[9] if r[9] else 1,
                "created_by": r[10] if r[10] else "admin",
                "days": t // 86400,
                "hours": (t % 86400) // 3600,
                "minutes": (t % 3600) // 60
            })
        return jsonify(keys)
    except Exception as e:
        return jsonify({"error": str(e)})

# ================= TELEGRAM WEBHOOK =================
import requests as tg_requests

BOT_TOKEN = "9292338399:AAH0ZL0l-XF-ckEwO1kUyLJ4CsFqOdRRer8"
ADMIN_ID = 8370025217
ADMIN_PASS = "Emir2012o"
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"

BOT_SESSIONS = {}

def bot_is_auth(user_id):
    s = BOT_SESSIONS.get(user_id)
    if not s: return False
    if time.time() - s > 3600:
        BOT_SESSIONS.pop(user_id, None)
        return False
    return True

def bot_set_auth(user_id):
    BOT_SESSIONS[user_id] = time.time()

def bot_clear_auth(user_id):
    BOT_SESSIONS.pop(user_id, None)

def tg_send(chat_id, text, keyboard=None):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if keyboard:
        payload["reply_markup"] = {"inline_keyboard": keyboard}
    try:
        return tg_requests.post(f"{TELEGRAM_API}/sendMessage", json=payload, timeout=2).json()
    except Exception as e:
        print("[TG HATA]", e)
        return None

def tg_delete(chat_id, message_id):
    try:
        tg_requests.post(f"{TELEGRAM_API}/deleteMessage",
                         json={"chat_id": chat_id, "message_id": message_id}, timeout=1)
    except Exception as e:
        print("[TG DELETE HATA]", e)

def bot_generate_key_in_db(days, custom_key=None):
    key = custom_key.upper() if custom_key else "AZR-" + "-".join(
        "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
        for _ in range(3)
    )
    expires = int(time.time()) + days * 86400
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO keys (key, expired_at, banned, hwid, created_at, max_devices, created_by) "
            "VALUES (?, ?, 0, '', ?, 1, 'admin')",
            (key, expires, int(time.time()))
        )
        conn.commit()
        return key, None
    except sqlite3.IntegrityError:
        return None, "Bu key zaten mevcut!"
    finally:
        conn.close()

@app.route("/webhook", methods=["POST"])
def telegram_webhook():
    update = request.get_json(silent=True)
    print("[WEBHOOK] Gelen update:", update)

    if not update:
        return jsonify({"ok": False}), 400

    message = update.get("message")
    callback = update.get("callback_query")

    if message and message.get("text"):
        chat_id = message["chat"]["id"]
        user_id = message["from"]["id"]
        text = message["text"].strip()
        msg_id = message["message_id"]

        if user_id != ADMIN_ID:
            tg_send(chat_id, "⛔ Yetkisiz!")
            return jsonify({"ok": True}), 200

        if not bot_is_auth(user_id):
            if text == "/start":
                tg_delete(chat_id, msg_id)
                tg_send(chat_id, "🔐 <b>Şifre gerekli</b>\n\nŞifreni mesaj olarak yaz:")
            elif text == ADMIN_PASS:
                bot_set_auth(user_id)
                tg_delete(chat_id, msg_id)
                tg_send(chat_id,
                    "╔══════════════════════╗\n   👑 <b>AZRAİL KEY BOT</b> 👑\n╚══════════════════════╝\n\n"
                    "✨ <b>İşlem Seç:</b>",
                    [[{"text": "⚡ Rastgele Key", "callback_data": "gen"}],
                     [{"text": "📋 Key Listesi", "callback_data": "keys"}],
                     [{"text": "🚪 Çıkış Yap", "callback_data": "logout"}]])
            else:
                tg_delete(chat_id, msg_id)
                tg_send(chat_id, "❌ Hatalı şifre!")
            return jsonify({"ok": True}), 200

        if "/custom" in text:
            parts = text.split(" ")
            if len(parts) < 2:
                tg_send(chat_id, "❌ Kullanım: /custom KOD GÜN")
            else:
                ck = parts[1]
                days = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 30
                key, err = bot_generate_key_in_db(days, ck)
                if err:
                    tg_send(chat_id, f"❌ {err}")
                else:
                    tg_send(chat_id,
                        f"✅ <b>Özel Key Üretildi</b>\n\n🔑 <code>{key}</code>\n⏱ {days} Gün",
                        [[{"text": "🔙 Ana Menü", "callback_data": "back"}]])
        elif "/generate" in text:
            parts = text.split(" ")
            days = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 30
            key, err = bot_generate_key_in_db(days)
            if err:
                tg_send(chat_id, f"❌ {err}")
            else:
                tg_send(chat_id,
                    f"✅ <b>Key Üretildi</b>\n\n🔑 <code>{key}</code>\n⏱ {days} Gün",
                    [[{"text": "🔙 Ana Menü", "callback_data": "back"}]])
        elif text == "/start":
            tg_send(chat_id,
                "╔══════════════════════╗\n   👑 <b>AZRAİL KEY BOT</b> 👑\n╚══════════════════════╝\n\n"
                "✨ <b>İşlem Seç:</b>",
                [[{"text": "⚡ Rastgele Key", "callback_data": "gen"}],
                 [{"text": "📋 Key Listesi", "callback_data": "keys"}],
                 [{"text": "🚪 Çıkış Yap", "callback_data": "logout"}]])
        elif text == "/keys":
            try:
                conn = sqlite3.connect(DB_PATH)
                c = conn.cursor()
                c.execute("SELECT key, expired_at, banned FROM keys ORDER BY created_at DESC LIMIT 10")
                rows = c.fetchall()
                conn.close()
                if not rows:
                    tg_send(chat_id, "📋 Henüz key yok!")
                else:
                    now = int(time.time())
                    msg = "📋 <b>KEY LİSTESİ</b>\n\n"
                    for r in rows:
                        t = max(0, int(r[1] - now))
                        d = t // 86400
                        st = "🚫" if r[2] else "✅"
                        msg += f"{st} <code>{r[0]}</code> — {d} gün\n"
                    tg_send(chat_id, msg)
            except Exception as e:
                tg_send(chat_id, f"❌ Hata: {e}")
        else:
            tg_send(chat_id, "❓ Bilinmeyen komut. /start yaz.")

    if callback:
        chat_id = callback["message"]["chat"]["id"]
        data = callback["data"]
        user_id = callback["from"]["id"]

        if user_id != ADMIN_ID or not bot_is_auth(user_id):
            return jsonify({"ok": True}), 200

        if data == "back":
            tg_send(chat_id,
                "╔══════════════════════╗\n   👑 <b>AZRAİL KEY BOT</b> 👑\n╚══════════════════════╝\n\n"
                "✨ <b>İşlem Seç:</b>",
                [[{"text": "⚡ Rastgele Key", "callback_data": "gen"}],
                 [{"text": "📋 Key Listesi", "callback_data": "keys"}],
                 [{"text": "🚪 Çıkış Yap", "callback_data": "logout"}]])
        elif data == "logout":
            bot_clear_auth(user_id)
            tg_send(chat_id, "🔐 <b>Şifre gerekli</b>\n\nŞifreni mesaj olarak yaz:")
        elif data.startswith("gen_"):
            days = int(data.split("_")[1]) if "_" in data else 30
            key, err = bot_generate_key_in_db(days)
            if err:
                tg_send(chat_id, f"❌ {err}")
            else:
                tg_send(chat_id,
                    f"✅ <b>Key Üretildi</b>\n\n🔑 <code>{key}</code>\n⏱ {days} Gün",
                    [[{"text": "🔙 Ana Menü", "callback_data": "back"}]])

    return jsonify({"ok": True}), 200


if __name__ == '__main__':
    app.run()
