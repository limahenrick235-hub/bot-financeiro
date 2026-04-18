from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import json
import os

app = Flask(__name__)

ARQUIVO = "dados.json"

# =========================
# 🔄 CARREGAR / SALVAR
# =========================

def carregar_dados():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    return {}

def salvar_dados(dados):
    with open(ARQUIVO, "w") as f:
        json.dump(dados, f, indent=4)

# =========================
# 🧠 CONFIG PADRÃO
# =========================

def novo_usuario():
    return {
        "saldo": 0,
        "recebido": 0,
        "gasto": 0,
        "limite": 130,
        "usado_cartao": 0,
        "divida_total": 120,
        "divida_restante": 120,
        "guardou": False,
        "bike": "Em andamento"
    }

# =========================
# 🤖 BOT
# =========================

@app.route("/bot", methods=["POST"])
def bot():
    dados = carregar_dados()

    numero = request.form.get("From")
    msg = request.form.get("Body").lower()

    if numero not in dados:
        dados[numero] = novo_usuario()

    user = dados[numero]
    resposta = MessagingResponse()

    palavras_gasto = ["gastei", "comprei", "paguei"]
    palavras_entrada = ["ganhei", "recebi"]

    # =========================
    # 💸 GASTO
    # =========================
    if any(p in msg for p in palavras_gasto):
        try:
            valor = int([s for s in msg.split() if s.isdigit()][0])
            user["saldo"] -= valor
            user["gasto"] += valor
            user["usado_cartao"] += valor

            categoria = "📦 Outros"
            if "lanche" in msg or "comida" in msg:
                categoria = "🍔 Alimentação"
            elif "uber" in msg or "transporte" in msg:
                categoria = "🚗 Transporte"

            resposta.message(f"{categoria}\n💸 R${valor} gasto\nSaldo: R${user['saldo']}")

        except:
            resposta.message("❌ Não entendi o valor")

    # =========================
    # 💰 ENTRADA
    # =========================
    elif any(p in msg for p in palavras_entrada):
        try:
            valor = int([s for s in msg.split() if s.isdigit()][0])
            user["saldo"] += valor
            user["recebido"] += valor

            resposta.message(f"💰 Recebeu R${valor}\nSaldo: R${user['saldo']}")

        except:
            resposta.message("❌ Não entendi o valor")

    # =========================
    # 💼 PAINEL
    # =========================
    elif "painel" in msg:

        restante_semana = user["recebido"] - user["gasto"]
        limite_disp = user["limite"] - user["usado_cartao"]

        resumo = "Semana controlada"
        if user["gasto"] > user["recebido"]:
            resumo = "Semana apertada"
        elif user["gasto"] < user["recebido"] * 0.5:
            resumo = "Semana excelente"

        painel = f"""
💼📊 PAINEL FINANCEIRO

💰 SALDO ATUAL
R$ {user['saldo']}

📅 SEMANA ATUAL
💵 Recebido: R$ {user['recebido']}
💸 Gasto: R$ {user['gasto']}
💰 Restante: R$ {restante_semana}

💳 CARTÃO
🎯 Limite: R$ {user['limite']}
📉 Usado: R$ {user['usado_cartao']}
📈 Disponível: R$ {limite_disp}

🏍️ META MOTO
Status: {'ATIVA ✔' if user['guardou'] else '❌ Não guardou'}

💳 DÍVIDA
💰 Total: R$ {user['divida_total']}
📉 Restante: R$ {user['divida_restante']}

🚲 BIKE
Status: {user['bike']}

📈 RESUMO:
👉 {resumo}
"""

        resposta.message(painel)

    # =========================
    # 💾 GUARDAR
    # =========================
    elif "guardei" in msg:
        user["guardou"] = True
        resposta.message("💾 Guardado com sucesso!")

    # =========================
    # 💳 PAGAR DÍVIDA
    # =========================
    elif "paguei" in msg:
        try:
            valor = int([s for s in msg.split() if s.isdigit()][0])
            user["divida_restante"] -= valor
            resposta.message(f"💳 Pagou R${valor}\nRestante: R${user['divida_restante']}")
        except:
            resposta.message("❌ Não entendi")

    # =========================
    # 📊 SALDO
    # =========================
    elif "saldo" in msg:
        resposta.message(f"💰 Saldo atual: R${user['saldo']}")

    else:
        resposta.message(
            "🤖 Comandos:\n"
            "- gastei 20\n"
            "- ganhei 100\n"
            "- painel\n"
            "- saldo\n"
            "- guardei\n"
            "- paguei 50"
        )

    salvar_dados(dados)
    return str(resposta)

if __name__ == "__main__":
    app.run(port=5000)