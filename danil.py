import os
import json
import telebot
from dotenv import load_dotenv

# Твой токен от @BotFather
from pathlib import Path

env_path = Path(__file__).parent / ".env"

print("Путь к .env:", env_path)
print("Файл существует:", env_path.exists())

load_dotenv(dotenv_path=env_path)

print("TOKEN =", os.getenv("TOKEN"))

TOKEN = os.getenv("TOKEN")

if not TOKEN:
    raise ValueError("TOKEN не найден в .env файле!")

bot = telebot.TeleBot(TOKEN)

# Файл для хранения данных на диске
DATA_FILE = "user.json"

# Словарь для хранения данных в оперативной памяти (RAM)
user_data = {}

# --- Блок работы с файлом user.json ---

def load_data():
    """Загружает данные из JSON-файла при старте бота."""
    global user_data
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            try:
                user_data = json.load(f)
            except json.JSONDecodeError:
                user_data = {}  # Если файл пустой или поврежден
    else:
        user_data = {}

def save_data():
    """Сохраняет текущий словарь user_data в JSON-файл."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(user_data, f, ensure_ascii=False, indent=4)

# Загружаем данные сразу при запуске скрипта
load_data()


# --- Обработчики команд и диалогов ---

@bot.message_handler(commands=['start'])
def start_command(message):
    """Приветствие и начало опроса."""
    bot.send_message(
        message.chat.id, 
        "Привет! Давай настроим твой профиль. Как тебя зовут?"
    )
    # Регистрируем следующий шаг: ожидаем, что пользователь напишет имя
    bot.register_next_step_handler(message, get_name)

def get_name(message):
    """Ловим имя пользователя и спрашиваем про фильм."""
    user_id = str(message.from_user.id) # JSON превращает ключи-числа в строки, поэтому приводим сразу
    name = message.text

    # Создаем запись для пользователя в словаре
    user_data[user_id] = {"name": name}
    
    bot.send_message(message.chat.id, f"Приятно познакомиться, {name}! А какой твой любимый фильм?")
    # Регистрируем следующий шаг: ожидаем название фильма
    bot.register_next_step_handler(message, get_movie, user_id)

def get_movie(message, user_id):
    """Ловим любимый фильм и сохраняем всё на диск."""
    movie = message.text
    
    # Дозаписываем фильм в профиль пользователя
    user_data[user_id]["movie"] = movie
    
    # Сохраняем обновленный словарь в файл user.json
    save_data()
    
    bot.send_message(
        message.chat.id, 
        "Отлично! Данные успешно сохранены на диск. Напиши /profile, чтобы посмотреть."
    )


@bot.message_handler(commands=['profile'])
def show_profile(message):
    """Показывает сохраненный профиль пользователя."""
    user_id = str(message.from_user.id)
    
    # Проверяем, есть ли пользователь в нашей базе данных
    if user_id in user_data:
        name = user_data[user_id].get("name", "Не указано")
        movie = user_data[user_id].get("movie", "Не указано")
        
        profile_text = (
            f"👤 *Твой профиль:*\n"
            f"━━━━━━━━━━━━━━\n"
            f"📝 Имя: {name}\n"
            f"🎬 Любимый фильм: {movie}"
        )
        bot.send_message(message.chat.id, profile_text, parse_mode="Markdown")
    else:
        bot.send_message(
            message.chat.id, 
            "Твоего профиля еще нет в базе. Напиши /start, чтобы заполнить его!"
        )


# Запуск бота в режиме бесконечного опроса
if __name__ == '__main__':
    print("Бот успешно запущен и готов к работе...")
    bot.infinity_polling()