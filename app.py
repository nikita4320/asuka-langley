import os
from flask import Flask, request, jsonify
from discord_interactions import verify_key_decorator, InteractionType, InteractionResponseType

app = Flask(__name__)

# Сюда нужно подставить PUBLIC KEY вашего приложения из вкладки General Information в Discord
PUBLIC_KEY = os.environ.get("PUBLIC_KEY", "ВАШ_PUBLIC_KEY_ИЗ_DISCORD")

# 0. Маршрут для защиты от засыпания на Render
@app.route("/", methods=["GET", "HEAD"])
def health_check():
    return "Asuka is awake!", 200

# 1. Обработчик для "URL конечной точки взаимодействия" (/api/interactions)
@app.route("/api/interactions", methods=["POST"])
@verify_key_decorator(PUBLIC_KEY)
def interactions():
    data = request.json
    if data["type"] == InteractionType.PING:
        return jsonify({"type": InteractionResponseType.PONG})
    
    # Обработка слэш-команд
    if data["type"] == InteractionType.APPLICATION_COMMAND:
        command_name = data["data"]["name"]

        # Команда /test
        if command_name == "test":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": "Бот работает через HTTP Interactions!"}
            })
        
        # Команда /asuka (информация о боте и создателях)
        elif command_name == "asuka":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {
                    "embeds": [{
                        "title": "🔴 Информация об Аске Лэнгли",
                        "description": "Привет! Я ваш интерактивный бот-помощник на сервере.",
                        "color": 15158332,  # Красный цвет
                        "fields": [
                            {
                                "name": "🎯 Зачем я здесь?",
                                "value": "Я помогаю управлять сервером, отвечать на команды и делать общение удобнее.",
                                "inline": False
                            },
                            {
                                "name": "💻 Команда проекта",
                                "value": "• Создатель: **@Schnitter**\n• Помощник: **@СОЯ**\n• Руководитель проекта: **@гуся**",
                                "inline": False
                            }
                        ],
                        "footer": {
                            "text": "Evangelion Project • Asuka Langley Bot"
                        }
                    }]
                }
            })
    
    return jsonify({"error": "Неизвестный запрос"}), 400

# 2. Заглушка для "URL-адреса подтверждения ролей" (/verify-user)
@app.route("/verify-user", methods=["GET"])
def verify_user():
    return "Страница верификации пользователя работает!", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))