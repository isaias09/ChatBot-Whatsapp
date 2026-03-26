from flask import Flask, request, jsonify
import requests
import json
from config import VERIFY_TOKEN, ACCESS_TOKEN, PHONE_NUMBER_ID

app = Flask(__name__)

# 📂 Cargar datos dinámicos
def load_data():
    with open("menu.json", "r", encoding="utf-8") as file:
        return json.load(file)

# 🔐 Verificación del webhook
@app.route('/webhook', methods=['GET'])
def verify():
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if token == VERIFY_TOKEN:
        print("✅ Webhook verificado correctamente")
        return challenge
    return "Error de verificación"

# 📩 Recibir mensajes
@app.route('/webhook', methods=['POST'])
def receive_message():
    data = request.json

    try:
        value = data['entry'][0]['changes'][0]['value']

        # ✅ SOLO procesar mensajes reales
        if 'messages' in value:
            message = value['messages'][0]
            sender = message['from']

            # Solo texto
            if 'text' in message:
                text = message['text']['body'].lower()
                print("📩 Mensaje recibido:", text)

                response = handle_message(text)
                send_message(sender, response)

        else:
            print("⚠️ Evento ignorado:", value)

    except Exception as e:
        import traceback
        print("❌ ERROR:")
        traceback.print_exc()

    return jsonify({"status": "ok"}), 200

# 🤖 Lógica del chatbot
def handle_message(text):
    data = load_data()

    if "hola" in text or "menu" in text:
        return (
            f"👋 Bienvenido a {data['info']['nombre']}\n"
            "🍽️ Sabor casero como el de mamá ❤️\n\n"

            "📍 Ubicación:\n"
            f"{data['info']['direccion']}\n\n"

            "📞 Teléfono:\n"
            f"{data['info']['telefono']}\n\n"

            "📷 Instagram:\n"
            f"{data['info']['instagram']}\n\n"

            "🕒 Horario:\n"
            f"{data['info']['horario']}\n\n"

            "━━━━━━━━━━━━━━━\n"
            "📋 MENÚ PRINCIPAL\n\n"

            "1️⃣ Menú del día\n"
            "2️⃣ Menú a la carta\n"
            "3️⃣ Bebidas\n"
            "4️⃣ Hacer pedido\n"
            "5️⃣ Información\n"
            "6️⃣ Horario\n\n"

            "✍️ Escribe el número de la opción que deseas"
        )

    elif text == "1":
        return format_menu("🍽️ MENÚ DEL DÍA", data["menu_dia"])

    elif text == "2":
        return format_menu("🍽️ A LA CARTA", data["a_la_carta"])

    elif text == "3":
        return format_menu("🥤 BEBIDAS", data["bebidas"])

    elif text == "4":
        return (
            "🛒 Para hacer tu pedido escribe así:\n\n"
            "Nombre:\nDirección:\nPedido:\n\n"
            "Ejemplo:\nJuan Pérez\nLa Vega\n2 pollos + 1 jugo"
        )

    elif text == "5":
        return (
            f"📍 Dirección: {data['info']['direccion']}\n"
            f"📞 Teléfono: {data['info']['telefono']}\n"
            f"📷 Instagram: {data['info']['instagram']}"
        )

    elif text == "6":
        return f"🕒 Horario: {data['info']['horario']}"

    return "❓ No entendí. Escribe *hola* para ver el menú"

# 📋 Formatear menú
def format_menu(title, items):
    text = f"{title}:\n\n"
    for item in items:
        text += f"{item['id']}. {item['nombre']} - RD${item['precio']}\n"
    return text

# 📤 Enviar mensaje
def send_message(to, message):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message}
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        print("📤 Enviado:", response.status_code, response.text)
    except Exception as e:
        print("❌ Error enviando mensaje:", e)

# 🚀 Ejecutar app
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)