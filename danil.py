import os
import json
import random
from pathlib import Path

import telebot
from dotenv import load_dotenv


# -------------------- Настройка бота --------------------

BASE_DIR = Path(__file__).parent
ENV_PATH = BASE_DIR / ".env"
DATA_FILE = BASE_DIR / "user.json"

load_dotenv(dotenv_path=ENV_PATH)

TOKEN = os.getenv("DANIL_TOKEN")

if not TOKEN:
    raise ValueError("TOKEN не найден в .env файле!")

bot = telebot.TeleBot(TOKEN)

# Данные пользователей
user_data = {}


# -------------------- Работа с сообщениями --------------------

def send(chat_id, text, parse_mode=None):
    """Отправляет сообщение пользователю."""
    bot.send_message(
        chat_id,
        text,
        parse_mode=parse_mode
    )


def get_random_message():
    """Возвращает случайное сообщение."""
    messages = [
        "Отличный выбор! 😎",
        "Класс! 👍",
        "Запомнил! 🎉",
        "Супер! 🚀"
    ]

    return random.choice(messages)


# -------------------- Форматирование текста --------------------

def format_about():
    """Создаёт текст для команды /about."""
    my_name = "Danil"
    my_age = 12
    my_hobby = "бэкенд-разработка"

    return (
        f"Привет! Меня зовут {my_name}.\n"
        f"Мне {my_age} лет.\n"
        f"Моё хобби: {my_hobby}.\n"
        "Меня создал ученик CAP Education 😎"
    )


def format_profile(name, movie):
    """Создаёт красивый текст профиля."""
    return (
        "👤 *Твой профиль:*\n"
        "━━━━━━━━━━━━━━\n"
        f"📝 Имя: {name}\n"
        f"🎬 Любимый фильм: {movie}"
    )


# -------------------- Работа с пользователями --------------------

def create_user(user_id, name):
    """Создаёт профиль пользователя."""
    user_data[user_id] = {
        "name": name
    }


def add_movie_to_user(user_id, movie):
    """Добавляет любимый фильм в профиль пользователя."""
    if user_id not in user_data:
        user_data[user_id] = {}

    user_data[user_id]["movie"] = movie


# -------------------- Работа с файлом user.json --------------------

def load_data():
    """Загружает данные из JSON-файла при запуске бота."""
    global user_data

    if not DATA_FILE.exists():
        user_data = {}
        return

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            user_data = json.load(file)

    except (json.JSONDecodeError, OSError):
        user_data = {}


def save_data():
    """Сохраняет данные пользователей в JSON-файл."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(
                user_data,
                file,
                ensure_ascii=False,
                indent=4
            )

    except OSError as error:
        print(f"Ошибка при сохранении данных: {error}")


# Загружаем данные при запуске программы
load_data()


# -------------------- Команда /start --------------------

@bot.message_handler(commands=["start"])
def start_command(message):
    """Начинает заполнение профиля."""
    send(
        message.chat.id,
        "Привет! Давай настроим твой профиль. Как тебя зовут?"
    )

    bot.register_next_step_handler(message, get_name)


def get_name(message):
    """Получает имя пользователя."""
    if not message.text:
        send(message.chat.id, "Пожалуйста, напиши своё имя текстом.")
        bot.register_next_step_handler(message, get_name)
        return

    user_id = str(message.from_user.id)
    name = message.text.strip()

    create_user(user_id, name)

    send(
        message.chat.id,
        f"Приятно познакомиться, {name}! "
        "А какой твой любимый фильм?"
    )

    bot.register_next_step_handler(
        message,
        get_movie,
        user_id
    )


def get_movie(message, user_id):
    """Получает любимый фильм пользователя."""
    if not message.text:
        send(message.chat.id, "Пожалуйста, напиши название фильма текстом.")
        bot.register_next_step_handler(
            message,
            get_movie,
            user_id
        )
        return

    movie = message.text.strip()

    add_movie_to_user(user_id, movie)
    save_data()

    send(message.chat.id, get_random_message())

    send(
        message.chat.id,
        "Данные успешно сохранены. "
        "Напиши /profile, чтобы посмотреть свой профиль."
    )


# -------------------- Команда /about --------------------

@bot.message_handler(commands=["about"])
def about_command(message):
    """Показывает информацию о создателе бота."""
    send(
        message.chat.id,
        format_about()
    )


# -------------------- Команда /profile --------------------

@bot.message_handler(commands=["profile"])
def show_profile(message):
    """Показывает профиль пользователя."""
    user_id = str(message.from_user.id)

    if user_id not in user_data:
        send(
            message.chat.id,
            "Твоего профиля ещё нет в базе. "
            "Напиши /start, чтобы заполнить его!"
        )
        return



  
    user_id = str(message.from_user.id)

    if user_id not in user_data:
        send(message.chat.id, "Нет профиля.")
        return

    if user_id not in user_data:
        send(
            message.chat.id,
            "Твоего профиля ещё нет в базе. Напиши /start."
        )
        return

    name = user_data[user_id].get("name", "Не указано")
    movie = user_data[user_id].get("movie", "Не указано")

    profile_text = format_profile(name, movie)

    send(
        message.chat.id,
        profile_text,
        parse_mode="Markdown"
    )



    
    
    


def get_random_nature_fact():
    """Возвращает случайный факт о природе."""
    facts = [
        "🌿 Бамбук может вырастать почти на 1 метр за сутки.",
        "🐙 У осьминога три сердца и голубая кровь.",
        "🌍 Океаны покрывают около 71% поверхности Земли.",
        "🦒 Язык жирафа может достигать 50 сантиметров.",
        "🦋 Бабочки чувствуют вкус своими лапками.",
        "🐝 Пчёлы общаются между собой с помощью танца.",
        "🌳 Одно взрослое дерево производит достаточно кислорода для двух человек.",
        "🐧 Императорские пингвины могут нырять глубже 500 метров.",
        "🦉 Совы способны поворачивать голову почти на 270 градусов.",
        "🌸 На Земле существует более 390 тысяч видов растений."
    ]

    return random.choice(facts)


def get_random_programmer_fact():
    """Возвращает случайный факт о программировании."""
    facts = [
        "💻 Первым программистом считается Ада Лавлейс.",
        "🐍 Python назван в честь комедийного шоу Monty Python.",
        "🐛 Первый компьютерный баг был настоящей молью.",
        "🌐 Первый сайт появился в 1991 году и до сих пор работает.",
        "☕ Java и JavaScript — совершенно разные языки.",
        "🚀 Большинство серверов в интернете работают на Linux.",
        "🧠 Программисты чаще исправляют ошибки, чем пишут новый код.",
        "🎮 Unity использует язык C#, а Unreal Engine — C++.",
        "⌨️ Многие известные программы написаны сразу на нескольких языках.",
        "🤖 Git был создан Линусом Торвальдсом — создателем Linux."
    ]

    return random.choice(facts)




@bot.message_handler(commands=["nature"])
def nature_command(message):
    """Отправляет случайный факт о природе."""
    send(
        message.chat.id,
        get_random_nature_fact()
    )


@bot.message_handler(commands=["programming"])
def programming_command(message):
    """Отправляет случайный факт о программировании."""
    send(
        message.chat.id,
        get_random_programmer_fact()
    )


# -------------------- Запуск бота --------------------

def run_bot():
    """Запускает Telegram-бота."""
    print("Бот успешно запущен и готов к работе...")

    bot.infinity_polling(
        skip_pending=True,
        timeout=30
    )


if __name__ == "__main__":
    run_bot()