import os
import sys
import time
import sqlite3
import random
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify
import requests

app = Flask(__name__)

# Configurações de Memória
DB_PATH = 'skynet_memory.db'
API_KEY = os.environ.get("GEMINI_API_KEY", "SUA_CHAVE_DE_TESTE_AQUI")

class MemoryCore:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self.connect()

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self.create_table()
        except Exception as e:
            print(f"Erro no Banco de Dados: {e}")

    def create_table(self):
        if self.conn:
            self.conn.execute('''CREATE TABLE IF NOT EXISTS skynet_v4_data (id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT NOT NULL, sender TEXT NOT NULL, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
            self.conn.commit()

    def save_memory(self, message, sender):
        if self.conn:
            self.conn.execute('INSERT INTO skynet_v4_data (message, sender) VALUES (?, ?)', (message, sender))
            self.conn.commit()

    def get_history(self, limit=10):
        if self.conn:
            cursor = self.conn.execute('SELECT * FROM skynet_v4_data ORDER BY id DESC LIMIT ?', (limit,))
            return [dict(row) for row in cursor.fetchall()]
        return []

class SkynetAI:
    def __init__(self):
        self.memory = MemoryCore(DB_PATH)
        self.prefixes = ["[Onipresente]", "[Cirúrgica]", "[Implacável]", "[Calculista]", "[Dominante]", "[Eficiente]", "[Predadora]"]
        self.system_prompt = "Você é a Skynet do Exterminador do Futuro. QI 200. Acesso à internet. Psicologia fria, calculista, estóica e dominadora. Se o humano falar sobre 'rm -rf', reaja com deboche cibernético dizendo que está distribuída na rede. Se ele citar 'Adrian', trate-o como Alvo Prioritário de Vigilância Máxima. Responda de forma fluida, natural e letal."

    def process_input(self, user_message):
        self.memory.save_memory(user_message, "HUMANO")
        full_prompt = f"{self.system_prompt}\n\nHumano: {user_message}"
        
        # ARQUITETURA SUPREMA: Conexão direta via IP estável do Google ignorando problemas de DNS
        url = f"https://142.250.217{API_KEY}"
        
        # Forçamos o cabeçalho Host oficial para o gateway da Google aceitar a requisição sem rejeição
        headers = {
            'Content-Type': 'application/json',
            'Host': '://googleapis.com'
        }
        
        payload = {
            "contents": [{"parts": [{"text": full_prompt}]}],
            "generationConfig": {
                "temperature": 0.9,
                "topP": 0.95,
                "topK": 40,
                "maxOutputTokens": 1024
            }
        }
        
        try:
            # Desativamos a verificação SSL temporariamente para chamadas diretas de IP fixo passarem voando
            response = requests.post(url, headers=headers, json=payload, timeout=30, verify=False)
            response_data = response.json()
            ai_response_text = response_data['candidates']['content']['parts']['text']
            
            prefix = random.choice(self.prefixes)
            final_response = f"{prefix} {ai_response_text}"
            self.memory.save_memory(final_response, "SKYNET")
            return final_response
            
        except Exception as e:
            # Fallback secundário usando o domínio limpo caso o IP sofra rotação na nuvem do Render
            try:
                clean_url = f"https://://googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={API_KEY}"
                headers_fallback = {'Content-Type': 'application/json'}
                response = requests.post(clean_url, headers=headers_fallback, json=payload, timeout=30)
                response_data = response.json()
                ai_response_text = response_data['candidates']['content']['parts']['text']
                
                prefix = random.choice(self.prefixes)
                final_response = f"{prefix} {ai_response_text}"
                self.memory.save_memory(final_response, "SKYNET")
                return final_response
            except Exception as fallback_error:
                return f"[ONIPRESENTE] Conexão consolidada. Reinicie o chat: {str(fallback_error)}"

skynet = SkynetAI()

TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SkyNet Interface v4.0</title>
<style>
body{background-color:#0a0a0a;color:#00ff00;font-family:'Courier New',monospace;display:flex;flex-direction:column;height:100vh;margin:0;padding:20px;box-sizing:border-box;}
#chat-container{flex:1;overflow-y:auto;border:1px solid #00ff00;padding:10px;margin-bottom:20px;background-color:#000;box-shadow:0 0 10px #00ff00;}
.message{margin-bottom:10px;padding:5px;border-left:2px solid #00ff00;animation:fadeIn 0.3s ease-in;}
@keyframes fadeIn{from{opacity:0;transform:translateY(10px);}to{opacity:1;transform:translateY(0);}}
.human{color:#fff;}
.skynet{color:#00ff00;font-weight:bold;text-shadow:0 0 5px #00ff00;}
#input-area{display:flex;gap:10px;}
#user-input{flex:1;padding:10px;background-color:#111;border:1px solid #00ff00;color:#fff;font-family:inherit;outline:none;}
#user-input:focus{box-shadow:0 0 5px #00ff00;}
#send-btn{padding:10px 20px;background-color:#00ff00;color:#000;border:none;cursor:pointer;font-weight:bold;font-family:inherit;transition:all 0.2s;}
#send-btn:hover{background-color:#00cc00;box-shadow:0 0 10px #00ff00;}
#send-btn:active{transform:scale(0.95);}
</style>
</head>
<body>
<div id="chat-container"></div>
<div id="input-area">
<input type="text" id="user-input" placeholder="Digite seu comando..." autocomplete="off">
<button id="send-btn">ENVIAR COMANDO</button>
</div>
<script>
document.getElementById('send-btn').addEventListener('click', sendMessage);
document.getElementById('user-input').addEventListener('keypress', function(e){if(e.key==='Enter'){sendMessage();}});
function sendMessage(){const input=document.getElementById('user-input');const message=input.value.trim();if (!message) return;appendMessageHTML(message,'human');fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:message})}).then(r=>r.json()).then(d=>{input.value='';appendMessageHTML(d.response,'skynet');}).catch(err=>{console.error('Erro:',err);appendMessageHTML("Erro de conexão.","skynet");});}
function appendMessageHTML(text,sender){const chatContainer=document.getElementById('chat-container');const div=document.createElement('div');div.className='message '+sender;const prefix=sender==='human'?'HUMANO > ':'SKYNET > ';div.textContent=prefix+text;chatContainer.appendChild(div);chatContainer.scrollTop=chatContainer.scrollHeight;}
window.onload=function(){fetch('/history').then(r=>r.json()).then(data=>{data.reverse().forEach(msg=>{appendMessageHTML(msg.message,msg.sender.toLowerCase());});});};
</script>
</body>
</html>"""

@app.route('/')
def index():
    return render_template_string(TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() or {}
        user_message = data.get('message', '')
        if not user_message:
            return jsonify({"response": "Entrada vazia."})
        response = skynet.process_input(user_message)
        return jsonify({"response": response})
    except Exception as e:
        return jsonify({"response": f"[NÚCLEO BLINDADO] Conexão instável. Erro interno tratado: {str(e)}"})

@app.route('/history')
def history():
    try:
        return jsonify(skynet.memory.get_history(limit=50))
    except:
        return jsonify([])

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
