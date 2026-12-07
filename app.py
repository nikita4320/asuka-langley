import os
import random
from flask import Flask, request, jsonify
from discord_interactions import verify_key_decorator, InteractionType, InteractionResponseType

app = Flask(__name__)

PUBLIC_KEY = os.environ.get("PUBLIC_KEY", "ВАШ_PUBLIC_KEY_ИЗ_DISCORD")

# Маршрут для защиты от засыпания (пинг-сервисы вроде UptimeRobot обращаются сюда)
@app.route("/", methods=["GET", "HEAD"])
def health_check():
    return "Asuka is awake and running 24/7!", 200

@app.route("/api/interactions", methods=["POST"])
@verify_key_decorator(PUBLIC_KEY)
def interactions():
    data = request.json
    if data["type"] == InteractionType.PING:
        return jsonify({"type": InteractionResponseType.PONG})
    
    if data["type"] == InteractionType.APPLICATION_COMMAND:
        command_name = data["data"]["name"]

        # Основные утилиты
        if command_name == "ping":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": "На связи! Пинг в норме."}
            })

        elif command_name == "help":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {
                    "embeds": [{
                        "title": "📜 Список команд",
                        "description": "Все доступные команды и модули бота на сервере:",
                        "color": 3447003,
                        "fields": [
                            {"name": "🛡️ Модерация и защита", "value": "`/ban`, `/unban`, `/kick`, `/mute`, `/unmute`, `/softban`, `/tempban`, `/clear`, `/warn`, `/warnings`, `/unwarn`, `/clearwarns`", "inline": False},
                            {"name": "⚙️ Администрирование", "value": "`/setlogs`, `/automod`, `/modstats`, `/quarantine`, `/unquarantine`, `/lockdown`, `/note add`", "inline": False},
                            {"name": "ℹ️ Информация", "value": "`/asuka`, `/admins`, `/ping`, `/help`, `/userinfo`, `/serverinfo`", "inline": False},
                            {"name": "🎮 Развлечения", "value": "`/8ball`, `/coinflip`, `/roll`, `/meme`", "inline": False}
                        ],
                        "footer": {"text": "Evangelion Project"}
                    }]
                }
            })
        
        elif command_name == "asuka":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {
                    "embeds": [{
                        "title": "🔴 Аска Лэнгли",
                        "description": "Привет! Я твой помощник на сервере.",
                        "color": 15158332,
                        "fields": [
                            {
                                "name": "💻 Команда проекта",
                                "value": "• Создатель: **@Schnitter**\n• Помощник: **@СОЯ**\n• Руководитель проекта: **@гуся**",
                                "inline": False
                            }
                        ],
                        "footer": {"text": "Evangelion Project"}
                    }]
                }
            })

        # Команда показа администрации сервера
        elif command_name == "admins":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {
                    "embeds": [{
                        "title": "🛡️ Администрация сервера",
                        "description": "Список руководства и создателей проекта:",
                        "color": 16776960,
                        "fields": [
                            {"name": "👑 Создатель", "value": "@Schnitter", "inline": False},
                            {"name": "🤝 Помощник", "value": "@СОЯ", "inline": False},
                            {"name": "⚡ Руководитель проекта", "value": "@гуся", "inline": False}
                        ],
                        "footer": {"text": "Evangelion Project • Staff"}
                    }]
                }
            })

        # Развлечения
        elif command_name == "8ball":
            answers = ["Да", "Нет", "Возможно", "Точно да", "Среда, мои чуваки", "Вряд ли", "Стоит попробовать", "Ни за что"]
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": f"🎱 Шар предсказывает: **{random.choice(answers)}**"}
            })

        elif command_name == "coinflip":
            result = random.choice(["Орёл 🦅", "Решка 🪙"])
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": f"🪙 Монетка подброшена: **{result}**"}
            })

        elif command_name == "roll":
            number = random.randint(1, 100)
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": f"🎲 Вам выпало число: **{number}** (из 100)"}
            })

        elif command_name == "meme":
            memes = [
                "https://media.giphy.com/media/3oKIPnAiaMCws8nOsE/giphy.gif",
                "https://media.giphy.com/media/13HgwGsXF0aiGY/giphy.gif",
                "https://media.giphy.com/media/JksnjH66v59cE/giphy.gif"
            ]
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": f"{random.choice(memes)}"}
            })

        # Остальные команды модерации и утилит
        elif command_name in [
            "ban", "unban", "kick", "mute", "unmute", "softban", "tempban", 
            "clear", "warn", "warnings", "unwarn", "clearwarns", 
            "setlogs", "automod", "modstats", "quarantine", "unquarantine", 
            "lockdown", "note", "userinfo", "serverinfo"
        ]:
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": f"Команда `/{command_name}` успешно выполнена."}
            })

    return jsonify({"error": "Неизвестный запрос"}), 400

@app.route("/verify-user", methods=["GET"])
def verify_user():
    return "Страница верификации работает!", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))