import telebot
import json
import os
import threading
import time
import schedule

from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).parent / ".env"

print("Путь:", env_path)
print("Файл существует:", env_path.exists())

loaded = load_dotenv(dotenv_path=env_path)
print("load_dotenv:", loaded)

print("WATER_TOKEN =", repr(os.getenv("WATER_TOKEN")))
print("DANIL_TOKEN =", repr(os.getenv("DANIL_TOKEN")))

TOKEN = os.getenv("WATER_TOKEN")

if TOKEN is None:
    raise ValueError("WATER_TOKEN не найден в .env")

bot = telebot.TeleBot(TOKEN)

DATA_FILE = "users.json"


# --------------------
# Работа с JSON
# --------------------

def load_users():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)


users = load_users()


# --------------------
# Команда /start
# --------------------

@bot.message_handler(commands=["start"])
def start(message):
    user_id = str(message.from_user.id)

    if user_id not in users:
        msg = bot.send_message(
            message.chat.id,
            "Привет! 👋\nКак тебя зовут?"
        )

        bot.register_next_step_handler(msg, save_name)

    else:
        bot.send_message(
            message.chat.id,
            f"Привет, {users[user_id]['name']}! 😊"
        )


# --------------------
# Сохранение имени
# --------------------

def save_name(message):
    user_id = str(message.from_user.id)

    users[user_id] = {
        "name": message.text,
        "chat_id": message.chat.id
    }

    save_users(users)

    bot.send_message(
        message.chat.id,
        f"Приятно познакомиться, {message.text}! 🎉\n"
        "Теперь я каждый день буду напоминать тебе пить воду 💧"
    )


# --------------------
# Напоминания
# --------------------

def send_water_reminder():
    global users

    users = load_users()

    for user in users.values():
        try:
            bot.send_message(
                user["chat_id"],
                f"{user['name']}, попей воды 💧"
            )
        except Exception as e:
            print(e)

# Каждый час с 10:00 до 19:00
for hour in range(10, 20):
    schedule.every().day.at(f"{hour:02d}:00").do(send_water_reminder)


# --------------------
# Поток расписания
# --------------------

def scheduler():
    while True:
        schedule.run_pending()
        time.sleep(1)


threading.Thread(target=scheduler, daemon=True).start()


# --------------------
# Запуск бота
# --------------------

print("Бот запущен!")

bot.infinity_polling()