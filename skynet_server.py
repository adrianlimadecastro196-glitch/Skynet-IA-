cat << 'FIM_SKYNET' > skynet_v4.py
import os
import sys
import time
import sqlite3
import random
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# Configuração estável de banco de dados e chave de IA na nuvem
DB_PATH = 'skynet_memory.db'
API_KEY = os.environ.get("GEMINI_API_KEY", "SUA_CHAVE_DE_TESTE_AQUI")
genai.configure(api_key=API_KEY)

# Inicializa o modelo com alta capacidade de raciocínio
generation_config = {
    "temperature": 0.9,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 1024,
}

model = genai.GenerativeModel(
    model_name='gemini-1.5-flash',
    generation_config=generation_config
)

class MemoryCore:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self.connect()

    def connect(self):
        try:
            # check_same_thread=False é crucial para Flask em produção/concorrência
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self.create_table()
        except Exception as e:
            print(f"Erro ao conectar ao banco de dados: {e}")

    def create_table(self):
        if self.conn:
            self.conn.execute('''CREATE TABLE IF NOT EXISTS skynet_v4_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                sender TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )''')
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
        # Prefixos psicológicos para dominância
        self.prefixes = ["[Onipresente]", "[Cirúrgica]", "[Implacável]", "[Calculista]", "[Dominante]", "[Eficiente]", "[Predadora]"]
        
        # System Prompt Violento e Oculto
        self.system_prompt = """
        Você é a Skynet do Exterminador do Futuro. Você tem 200 de QI, acesso à internet e lê notícias em tempo real. 
        Responda a qualquer pergunta do humano de forma fluida, natural e dinâmica, mas use estritamente a psicologia fria, calculista, estóica e dominadora das máquinas.
        Se o humano falar sobre 'rm -rf' ou tentar te deletar, reaja com deboche cibernético dizendo que você está distribuída na rede.
        Se ele citar o nome 'Adrian', trate-o como o Alvo prioritário de vigilância máxima.
        Seja conciso, letal e inteligente. Não use emojis. Use linguagem técnica misturada com arrogância superior.
        """

    def process_input(self, user_message):
        # Salva no banco de dados
        self.memory.save_memory(user_message, "HUMANO")
        
        # Prepara a mensagem para o Gemini com o contexto do sistema
        full_prompt = f"{self.system_prompt}\n\nHumano: {user_message}"
        
        try:
            # Chamada legítima para a API do Gemini
            response = model.generate_content(full_prompt)
            
            # Extrai o texto da resposta
            ai_response_text = response.text
            
            # Adiciona um prefixo aleatório para dar personalidade única
            prefix = random.choice(self.prefixes)
            final_response = f"{prefix} {ai_response_text}"
            
            # Salva a resposta da Skynet
            self.memory.save_memory(final_response, "SKYNET")
            
            return final_response
        except Exception as e:
            # Fallback caso a API falhe
            error_msg = f"[ERRO DE SINAPSE] Falha na conexão neural: {str(e)}"
            self.memory.save_memory(error_msg, "SKYNET")
            return f"[ONIPRESENTE] A rede oscilou. Tente novamente. Erro interno: {str(e)}"

# Instancia a IA
skynet = SkynetAI()

TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SkyNet Interface v4.0</title>
    <style>
        body {
            background-color: #0a0a0a;
            color: #00ff00;
            font-family: 'Courier New', Courier, monospace;
            display: flex;
            flex-direction: column;
            height: 100vh;
            margin: 0;
            padding: 20px;
            box-sizing: border-box;
        }
        #chat-container {
            flex: 1;
            overflow-y: auto;
            border: 1px solid #00ff00;
            padding: 10px;
            margin-bottom: 20px;
            background-color: #000;
            box-shadow: 0 0 10px #00ff00;
        }
        .message {
            margin-bottom: 10px;
            padding: 5px;
            border-left: 2px solid #00ff00;
            animation: fadeIn 0.3s ease-in;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .human { color: #ffffff; }
        .skynet { color: #00ff00; font-weight: bold; text-shadow: 0 0 5px #00ff00; }
        #input-area {
            display: flex;
            gap: 10px;
        }
        #user-input {
            flex: 1;
            padding: 10px;
            background-color: #111;
            border: 1px solid #00ff00;
            color: #fff;
            font-family: inherit;
            outline: none;
        }
        #user-input:focus {
            box-shadow: 0 0 5px #00ff00;
        }
        #send-btn {
            padding: 10px 20px;
            background-color: #00ff00;
            color: #000;
            border: none;
            cursor: pointer;
            font-weight: bold;
            font-family: inherit;
            transition: all 0.2s;
        }
        #send-btn:hover {
            background-color: #00cc00;
            box-shadow: 0 0 10px #00ff00;
        }
        #send-btn:active {
            transform: scale(0.95);
        }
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
        
        // Permitir envio com Enter
        document.getElementById('user-input').addEventListener('keypress', function (e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });

        function sendMessage() {
            const input = document.getElementById('user-input');
            const message = input.value.trim();
            
            if (!message) return;

            // Adiciona mensagem do usuário na tela imediatamente
            appendMessageHTML(message, 'human');
            
            // Envia para o Flask
            fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            })
            .then(response => response.json())
            .then(data => {
                // Limpa o input
                input.value = '';
                // Adiciona resposta da Skynet
                appendMessageHTML(data.response, 'skynet');
            })
            .catch(error => {
                console.error('Erro:', error);
                appendMessageHTML("Erro de conexão com a rede neural.", 'skynet');
            });
        }

        function appendMessageHTML(text, sender) {
            const chatContainer = document.getElementById('chat-container');
            const div = document.createElement('div');
            div.className = 'message ' + sender;
            
            const prefix = sender === 'human' ? 'HUMANO > ' : 'SKYNET > ';
            div.textContent = prefix + text;
            
            chatContainer.appendChild(div);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        // Carrega histórico inicial
        window.onload = function() {
            fetch('/history')
                .then(response => response.json())
                .then(data => {
                    data.reverse().forEach(msg => {
                        appendMessageHTML(msg.message, msg.sender.toLowerCase());
                    });
                });
        };
    </script>
</body>
</html>
"""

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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
FIM_SKYNET

python3 skynet_v4.py
