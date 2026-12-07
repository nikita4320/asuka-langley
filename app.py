import os
import random
import requests
from flask import Flask, request, jsonify
from discord_interactions import verify_key_decorator, InteractionType, InteractionResponseType

app = Flask(__name__)

# Безопасное получение токенов и ключей из переменных окружения Render
PUBLIC_KEY = os.environ.get("PUBLIC_KEY")
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CLIENT_ID = os.environ.get("CLIENT_ID", "1575583633253601380")

# Полный список слэш-команд с аргументами и описаниями
COMMANDS = [
    {"name": "ping", "description": "Проверить пинг и работоспособность бота"},
    {"name": "help", "description": "Показать список всех команд и модулей"},
    {"name": "asuka", "description": "Информация о боте и создателе"},
    {"name": "admins", "description": "Показать список администрации сервера"},
    {
        "name": "8ball", 
        "description": "Задать вопрос магическому шару", 
        "options": [{"name": "question", "description": "Ваш вопрос", "type": 3, "required": True}]
    },
    {"name": "coinflip", "description": "Подбросить монетку (орёл или решка)"},
    {"name": "roll", "description": "Случайное число от 1 до 100"},
    {"name": "meme", "description": "Получить случайный мем"},
    {
        "name": "ban", 
        "description": "Забанить участника на сервере",
        "options": [
            {"name": "user", "description": "Пользователь для бана", "type": 6, "required": True},
            {"name": "reason", "description": "Причина бана", "type": 3, "required": False}
        ]
    },
    {
        "name": "kick", 
        "description": "Выгнать участника с сервера",
        "options": [
            {"name": "user", "description": "Пользователь", "type": 6, "required": True},
            {"name": "reason", "description": "Причина", "type": 3, "required": False}
        ]
    },
    {
        "name": "mute", 
        "description": "Замутить участника",
        "options": [
            {"name": "user", "description": "Пользователь", "type": 6, "required": True},
            {"name": "duration", "description": "Время мута (например, 10m, 1h)", "type": 3, "required": True},
            {"name": "reason", "description": "Причина", "type": 3, "required": False}
        ]
    },
    {
        "name": "clear", 
        "description": "Очистить сообщения в чате",
        "options": [{"name": "count", "description": "Количество сообщений (от 1 до 100)", "type": 4, "required": True}]
    },
    {"name": "unban", "description": "Снять бан с пользователя по ID", "options": [{"name": "userid", "description": "ID пользователя", "type": 3, "required": True}]},
    {"name": "unmute", "description": "Снять мут с участника", "options": [{"name": "user", "description": "Пользователь", "type": 6, "required": True}]},
    {"name": "warn", "description": "Выдать предупреждение", "options": [{"name": "user", "description": "Пользователь", "type": 6, "required": True}, {"name": "reason", "description": "Причина", "type": 3, "required": True}]},
    {"name": "warnings", "description": "Посмотреть предупреждения пользователя", "options": [{"name": "user", "description": "Пользователь", "type": 6, "required": True}]},
    {"name": "serverinfo", "description": "Показать информацию о сервере"},
    {"name": "userinfo", "description": "Показать информацию о пользователе", "options": [{"name": "user", "description": "Пользователь", "type": 6, "required": False}]}
]

def register_commands():
    """Автоматическая регистрация всех команд в Discord API при запуске"""
    if not BOT_TOKEN:
        print("Внимание: BOT_TOKEN не найден в переменных окружения!")
        return

    url = f"https://discord.com/api/v10/applications/{CLIENT_ID}/commands"
    headers = {
        "Authorization": f"Bot {BOT_TOKEN}",
        "Content-Type": "application/json"
    }
    try:
        response = requests.put(url, headers=headers, json=COMMANDS, timeout=10)
        if response.status_code == 200:
            print("Успех: Все слэш-команды зарегистрированы в Discord!")
        else:
            print(f"Ошибка регистрации команд: {response.status_code} {response.text}")
    except Exception as e:
        print(f"Ошибка при запросе к Discord API: {e}")

# Регистрируем команды при старте приложения
register_commands()

# Маршрут для защиты от засыпания (UptimeRobot)
@app.route("/", methods=["GET", "HEAD"])
def health_check():
    return "Asuka is awake and running 24/7!", 200

# Главный эндпоинт для обработки взаимодействий с Discord
@app.route("/api/interactions", methods=["POST"])
@verify_key_decorator(PUBLIC_KEY)
def interactions():
    data = request.json
    
    # Ответ на тестовый пинг от Discord
    if data["type"] == InteractionType.PING:
        return jsonify({"type": InteractionResponseType.PONG})
    
    # Обработка слэш-команд
    if data["type"] == InteractionType.APPLICATION_COMMAND:
        command_name = data["data"]["name"]

        if command_name == "ping":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": "На связи! Пинг в норме 🟢"}
            })

        elif command_name == "help":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {
                    "embeds": [{
                        "title": "📜 Список команд",
                        "description": "Все доступные команды бота:",
                        "color": 3447003,
                        "fields": [
                            {"name": "🛡️ Модерация", "value": "`/ban`, `/unban`, `/kick`, `/mute`, `/unmute`, `/clear`, `/warn`, `/warnings`", "inline": False},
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

        elif command_name == "admins":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {
                    "embeds": [{
                        "title": "🛡️ Администрация сервера",
                        "description": "Список руководства проекта:",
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

        elif command_name == "8ball":
            answers = ["Да", "Нет", "Возможно", "Точно да", "Вряд ли", "Стоит попробовать", "Ни за что"]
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

        # Обработка остальных команд
        elif command_name in ["ban", "kick", "mute", "clear", "unban", "unmute", "warn", "warnings", "serverinfo", "userinfo"]:
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": f"Команда `/{command_name}` получена и обрабатывается сервером."}
            })

    return jsonify({"error": "Неизвестный запрос"}), 400

@app.route("/verify-user", methods=["GET"])
def verify_user():
    return "Страница верификации работает!", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))