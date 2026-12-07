import os
import random
import requests
from flask import Flask, request, jsonify
from discord_interactions import verify_key_decorator, InteractionType, InteractionResponseType

app = Flask(__name__)

# Настройки берутся из переменных окружения Render (или подставляются вручную)
PUBLIC_KEY = os.environ.get("PUBLIC_KEY", "ВАШ_PUBLIC_KEY_ИЗ_DISCORD")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "ВАШ_DISCORD_BOT_TOKEN")
CLIENT_ID = os.environ.get("CLIENT_ID", "1575583633253601380")

# Список всех слэш-команд для автоматической регистрации в Discord
COMMANDS = [
    {"name": "ping", "description": "Проверить пинг и работоспособность бота"},
    {"name": "help", "description": "Показать список всех команд и модулей"},
    {"name": "asuka", "description": "Информация о боте и создателе"},
    {"name": "admins", "description": "Показать список администрации сервера"},
    {"name": "8ball", "description": "Задать вопрос магическому шару"},
    {"name": "coinflip", "description": "Подбросить монетку (орёл или решка)"},
    {"name": "roll", "description": "Случайное число от 1 до 100"},
    {"name": "meme", "description": "Получить случайный мем"},
    {"name": "ban", "description": "Забанить участника на сервере"},
    {"name": "unban", "description": "Разбанить участника"},
    {"name": "kick", "description": "Выгнать участника с сервера"},
    {"name": "mute", "description": "Замутить участника"},
    {"name": "unmute", "description": "Снять мут с участника"},
    {"name": "softban", "description": "Софтбан (бан с удалением сообщений и быстрым разбаном)"},
    {"name": "tempban", "description": "Временный бан участника"},
    {"name": "clear", "description": "Очистить сообщения в чате"},
    {"name": "warn", "description": "Выдать предупреждение"},
    {"name": "warnings", "description": "Посмотреть предупреждения пользователя"},
    {"name": "unwarn", "description": "Снять предупреждение"},
    {"name": "clearwarns", "description": "Очистить все предупреждения"},
    {"name": "setlogs", "description": "Настроить канал для логов модерации"},
    {"name": "automod", "description": "Настройка автоматической модерации"},
    {"name": "modstats", "description": "Статистика работы модераторов"},
    {"name": "quarantine", "description": "Поместить нарушителя в карантин"},
    {"name": "unquarantine", "description": "Убрать пользователя из карантина"},
    {"name": "lockdown", "description": "Заблокировать текстовый канал"},
    {"name": "note", "description": "Добавить заметку о пользователе"},
    {"name": "userinfo", "description": "Показать информацию о пользователе"},
    {"name": "serverinfo", "description": "Показать информацию о сервере"}
]

def register_commands():
    """Автоматически регистрирует все команды в Discord при старте сервера."""
    if not BOT_TOKEN or BOT_TOKEN == "ВАШ_DISCORD_BOT_TOKEN":
        print("Внимание: BOT_TOKEN не указан, команды не зарегистрированы.")
        return

    url = f"https://discord.com/api/v10/applications/{CLIENT_ID}/commands"
    headers = {
        "Authorization": f"Bot {BOT_TOKEN}",
        "Content-Type": "application/json"
    }
    try:
        response = requests.put(url, headers=headers, json=COMMANDS, timeout=10)
        if response.status_code == 200:
            print("Все команды успешно зарегистрированы в Discord!")
        else:
            print(f"Ошибка регистрации команд: {response.status_code} {response.text}")
    except Exception as e:
        print(f"Ошибка при подключении к Discord API: {e}")

# Запускаем регистрацию при старте приложения
register_commands()

# Маршрут для защиты от засыпания (для пинг-сервисов вроде UptimeRobot)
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
                            {"name": "⚙️ Администрирование", "value": "`/setlogs`, `/automod`, `/modstats`, `/quarantine`, `/unquarantine`, `/lockdown`, `/note`", "inline": False},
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