import os
import random
import requests
from flask import Flask, request, jsonify
from discord_interactions import verify_key_decorator, InteractionType, InteractionResponseType

app = Flask(__name__)

# Безопасное получение ключей из переменных окружения Render
PUBLIC_KEY = os.environ.get("PUBLIC_KEY")
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CLIENT_ID = os.environ.get("CLIENT_ID", "1575583633253601380")

# Полный список слэш-команд с аргументами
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
        "description": "Замутить участника (тайм-аут)",
        "options": [
            {"name": "user", "description": "Пользователь", "type": 6, "required": True},
            {"name": "minutes", "description": "Время мута в минутах", "type": 4, "required": True},
            {"name": "reason", "description": "Причина", "type": 3, "required": False}
        ]
    },
    {
        "name": "clear", 
        "description": "Очистить сообщения в чате",
        "options": [{"name": "count", "description": "Количество сообщений (от 1 до 100)", "type": 4, "required": True}]
    },
    {
        "name": "unban", 
        "description": "Снять бан с пользователя по ID", 
        "options": [{"name": "userid", "description": "ID пользователя", "type": 3, "required": True}]
    },
    {
        "name": "unmute", 
        "description": "Снять мут с участника", 
        "options": [{"name": "user", "description": "Пользователь", "type": 6, "required": True}]
    },
    {
        "name": "serverinfo", 
        "description": "Показать информацию о сервере"
    },
    {
        "name": "userinfo", 
        "description": "Показать информацию о пользователе", 
        "options": [{"name": "user", "description": "Пользователь", "type": 6, "required": False}]
    }
]

def register_commands():
    """Автоматическая регистрация команд в Discord API"""
    if not BOT_TOKEN:
        return
    url = f"https://discord.com/api/v10/applications/{CLIENT_ID}/commands"
    headers = {"Authorization": f"Bot {BOT_TOKEN}", "Content-Type": "application/json"}
    try:
        requests.put(url, headers=headers, json=COMMANDS, timeout=10)
    except Exception:
        pass

register_commands()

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
        guild_id = data.get("guild_id")
        headers = {"Authorization": f"Bot {BOT_TOKEN}", "Content-Type": "application/json"}
        
        # Извлекаем опции/аргументы, если они есть
        options = {}
        if "data" in data and "options" in data["data"]:
            for opt in data["data"]["options"]:
                options[opt["name"]] = opt["value"]

        # 1. Пинг
        if command_name == "ping":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": "На связи! Пинг в норме 🟢"}
            })

        # 2. Помощь
        elif command_name == "help":
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {
                    "embeds": [{
                        "title": "📜 Список команд",
                        "description": "Все доступные команды бота с реальной логикой:",
                        "color": 3447003,
                        "fields": [
                            {"name": "🛡️ Модерация", "value": "`/ban`, `/unban`, `/kick`, `/mute`, `/unmute`, `/clear`", "inline": False},
                            {"name": "ℹ️ Информация", "value": "`/asuka`, `/admins`, `/ping`, `/help`, `/userinfo`, `/serverinfo`", "inline": False},
                            {"name": "🎮 Развлечения", "value": "`/8ball`, `/coinflip`, `/roll`, `/meme`", "inline": False}
                        ],
                        "footer": {"text": "Evangelion Project"}
                    }]
                }
            })
        
        # 3. Информация о боте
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

        # 4. Администрация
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

        # 5. Развлечения (8ball, coinflip, roll, meme)
        elif command_name == "8ball":
            question = options.get("question", "нет вопроса")
            answers = ["Да", "Нет", "Возможно", "Точно да", "Вряд ли", "Стоит попробовать", "Ни за что"]
            return jsonify({
                "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                "data": {"content": f"❓ Вопрос: *{question}*\n🎱 Шар предсказывает: **{random.choice(answers)}**"}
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

        # --- РЕАЛЬНЫЕ КОМАНДЫ МОДЕРАЦИИ ---

        # Бан участника
        elif command_name == "ban":
            target_user = options.get("user")
            reason = options.get("reason", "Причина не указана")
            url = f"https://discord.com/api/v10/guilds/{guild_id}/bans/{target_user}"
            res = requests.put(url, headers=headers, json={"reason": reason})
            
            msg = f"🔨 Пользователь успешно забанен." if res.status_code in [200, 204] else f"❌ Ошибка бана (проверьте права бота)."
            return jsonify({"type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE, "data": {"content": msg, "flags": 64}})

        # Кик участника
        elif command_name == "kick":
            target_user = options.get("user")
            reason = options.get("reason", "Причина не указана")
            url = f"https://discord.com/api/v10/guilds/{guild_id}/members/{target_user}"
            res = requests.delete(url, headers=headers, json={"reason": reason})
            
            msg = f"👢 Пользователь изгнан с сервера." if res.status_code == 204 else f"❌ Ошибка кика."
            return jsonify({"type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE, "data": {"content": msg, "flags": 64}})

        # Мут (Тайм-аут через системное поле communication_disabled_until)
        elif command_name == "mute":
            target_user = options.get("user")
            minutes = options.get("minutes", 5)
            reason = options.get("reason", "Мут")
            
            import datetime
            duration_delta = datetime.timedelta(minutes=int(minutes))
            iso_time = (datetime.datetime.utcnow() + duration_delta).isoformat() + "Z"
            
            url = f"https://discord.com/api/v10/guilds/{guild_id}/members/{target_user}"
            res = requests.patch(url, headers=headers, json={"communication_disabled_until": iso_time, "reason": reason})
            
            msg = f"🔇 Пользователь отправлен в мут на {minutes} мин." if res.status_code in [200, 204] else f"❌ Ошибка мута."
            return jsonify({"type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE, "data": {"content": msg, "flags": 64}})

        # Снять мут
        elif command_name == "unmute":
            target_user = options.get("user")
            url = f"https://discord.com/api/v10/guilds/{guild_id}/members/{target_user}"
            res = requests.patch(url, headers=headers, json={"communication_disabled_until": None})
            
            msg = f"🔊 Мут снят с пользователя." if res.status_code in [200, 204] else f"❌ Ошибка."
            return jsonify({"type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE, "data": {"content": msg, "flags": 64}})

        # Разбан по ID
        elif command_name == "unban":
            target_userid = options.get("userid")
            url = f"https://discord.com/api/v10/guilds/{guild_id}/bans/{target_userid}"
            res = requests.delete(url, headers=headers)
            
            msg = f"✅ Бан успешно снят с ID `{target_userid}`." if res.status_code == 204 else f"❌ Пользователь с таким ID не найден в банах."
            return jsonify({"type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE, "data": {"content": msg, "flags": 64}})

        # Очистка чата (Clear)
        elif command_name == "clear":
            count = options.get("count", 10)
            channel_id = data["channel_id"]
            
            get_url = f"https://discord.com/api/v10/channels/{channel_id}/messages?limit={count}"
            res = requests.get(get_url, headers=headers)
            
            if res.status_code == 200:
                messages = res.json()
                message_ids = [msg["id"] for msg in messages]
                if message_ids:
                    del_url = f"https://discord.com/api/v10/channels/{channel_id}/messages/bulk-delete"
                    del_res = requests.post(del_url, headers=headers, json={"messages": message_ids})
                    if del_res.status_code == 204:
                        return jsonify({
                            "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                            "data": {"content": f"🧹 Успешно удалено сообщений: {len(message_ids)}", "flags": 64}
                        })
            return jsonify({"type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE, "data": {"content": "❌ Ошибка очистки (сообщения старше 14 дней удалять нельзя).", "flags": 64}})

        # Информация о сервере
        elif command_name == "serverinfo":
            guild_url = f"https://discord.com/api/v10/guilds/{guild_id}?with_counts=true"
            g_res = requests.get(guild_url, headers=headers)
            if g_res.status_code == 200:
                g_data = g_res.json()
                name = g_data.get("name")
                members = g_data.get("approximate_member_count", "Недоступно")
                return jsonify({
                    "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                    "data": {
                        "embeds": [{
                            "title": f"📊 Статистика сервера: {name}",
                            "color": 3447003,
                            "fields": [{"name": "👥 Участники", "value": str(members), "inline": True}]
                        }]
                    }
                })

        # Информация о пользователе
        elif command_name == "userinfo":
            target_user = options.get("user", data["member"]["user"]["id"])
            u_url = f"https://discord.com/api/v10/users/{target_user}"
            u_res = requests.get(u_url, headers=headers)
            if u_res.status_code == 200:
                u_data = u_res.json()
                username = u_data.get("username")
                return jsonify({
                    "type": InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
                    "data": {"content": f"👤 Информация о пользователе: **{username}** (ID: `{target_user}`)"}
                })

    return jsonify({"error": "Неизвестный запрос"}), 400

@app.route("/verify-user", methods=["GET"])
def verify_user():
    return "Страница верификации работает!", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))