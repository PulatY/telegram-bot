import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)
from telegram.constants import ParseMode
from telegram.error import BadRequest

import os

TOKEN = os.getenv("TOKEN")

logging.basicConfig(level=logging.INFO)

# =====================================================
# 🌍 TEXTS
# =====================================================

TEXTS = {
    "ru": {
        "start": "👋 <b>Добро пожаловать на CAC2026!</b>\n\nВыберите раздел:",
        "schedule": "📅 <b>Расписание</b>\n\nВыберите дату:",
        "date": "📅 <b>{date}</b>\n\nВыберите время:",
        "choose_group": "<b>Малые группы</b>\n\nВыберите тему:",
        "back": "⬅ Назад",
        "language": "🌍 Выберите язык"
    },
    "en": {
        "start": "👋 <b>Welcome to CAC2026!</b>\n\nChoose a section:",
        "schedule": "📅 <b>Schedule</b>\n\nChoose a date:",
        "date": "📅 <b>{date}</b>\n\nChoose a time:",
        "choose_group": "<b>Small Groups</b>\n\nChoose a topic:",
        "back": "⬅ Back",
        "language": "🌍 Choose language"
    }
}

# =====================================================
# 📅 CLEAN SCHEDULE STRUCTURE
# =====================================================

SCHEDULE = [
    {
        "date": "12.03.2026",
        "events": [
            {"time": "8:45-10:45", "title": "Открытие CAC2026"},
            {"time": "11:25-12:30", "title": "ПРЕЗЕНТАЦИЯ СТРАН"},
            {
                "time": "14:00-15:20",
                "title": "Малые группы",
                "groups": [
                    {
                        "name": "Христианская культура",
                        "desc": "Какой должна быть христианская церковь в Центральной Азии. Спикеры: Сергей и Джаббар."
                    },
                    {
                        "name": "Отцовство",
                        "desc": "Роль отца в семье и служении. Спикеры: Александр Величко, Юрий Солёнов."
                    },
                    {
                        "name": "Стратегическая молитва",
                        "desc": "Спикеры: Юнис."
                    }
                ]
            },
            {
                "time": "16:00-17:20",
                "title": "Малые группы",
                "groups": [
                    {
                        "name": "Работа с детьми и подростками",
                        "desc": "Методы и инструменты работы с детьми и подростками. Спикеры: Людмила Токарь."
                    },
                    {
                        "name": "МОЛОДЕЖЬ",
                        "desc": "Спикеры: Равиль и Ибрагим."
                    },
                    {
                        "name": "Современные методы благовестия",
                        "desc": "Спикеры: Гарик."
                    }
                ]
            },
            {
                "time": "20:00-21:00",
                "title": "Малые группы",
                "groups": [
                    {
                        "name": "Просто история",
                        "desc": "Simply The Story. Спикеры: Дэн МакДонаф."
                    },
                    {
                        "name": "Ресурсы по целостному развитию",
                        "desc": "Resources for holistic development of children and adults. Спикеры: Убейволк."
                    },
                    {
                        "name": "Введение в динамику здоровой церкви",
                        "desc": "Healthy Church Dynamics Introduction. Спикеры: Bill Cosgrove и Jay Devers."
                    }
                ]
            },
            {
                "time": "21:00-22:00",
                "title": "Малые группы",
                "groups": [
                    {
                        "name": "Как служить служителям?",
                        "desc": "Спикеры: Артур и Кристина."
                    },
                    {
                        "name": "Как служить азиатам",
                        "desc": "Спикеры: Марлен Жарменов."
                    },
                    {
                        "name": "Путь к умножению",
                        "desc": "Pathway to Multiplication. Спикеры: Caleb Bermúdez."
                    }
                ]
            }
        ]
    },
    {
        "date": "13.03.2026",
        "events": [
            {"time": "8:45-10:45", "title": "УТРЕННЯЯ СЕССИЯ — ДОСТОЙНОЕ НАЧАЛО"},
            {"time": "11:25-12:30", "title": "ПРЕЗЕНТАЦИЯ СТРАН"},
            {
                "time": "14:00-15:20",
                "title": "Малые группы",
                "groups": [
                    {"name": "Миссия из ЦА", "desc": "Mobilizing and sending people from Central Asia. Спикеры: Чалданбаев."},
                    {"name": "Неженатые/незамужние", "desc": "Single people ministry. Спикеры: Юнис."},
                    {"name": "Брак / семья", "desc": "Спикеры: -"}
                ]
            },
            {
                "time": "16:00-17:20",
                "title": "Малые группы",
                "groups": [
                    {"name": "BAM / БКМ", "desc": "Спикеры: Hans."},
                    {"name": "Сбалансированная жизнь служителя", "desc": "Дух, душа, тело. Спикеры: Семен Ли."},
                    {"name": "Служение глухонемым", "desc": "Спикеры: Нодир, Amanda Palusky."}
                ]
            },
            {
                "time": "17:30-18:50",
                "title": "Малые группы",
                "groups": [
                    {"name": "Евангельский Альянс", "desc": "Спикеры: -"},
                    {"name": "NACAF", "desc": "Спикеры: -"},
                    {"name": "CFL", "desc": "Спикеры: -"}
                ]
            },
            {
                "time": "20:00-21:00",
                "title": "Малые группы",
                "groups": [
                    {"name": "Миссия в профессии", "desc": "Спикеры: Радион Вельсев."},
                    {"name": "Библейские принципы финансов", "desc": "Спикеры: А. Пташников."},
                    {"name": "Онлайн академия", "desc": "Спикеры: Ибрагим."}
                ]
            }
        ]
    },
    {
        "date": "14.03.2026",
        "events": [
            {"time": "8:45-10:45", "title": "УТРЕННЯЯ СЕССИЯ — ДОСТОЙНОЕ ПРОДОЛЖЕНИЕ"},
            {"time": "11:25-12:30", "title": "ПРЕЗЕНТАЦИЯ СТРАН"},
            {
                "time": "14:00-15:20",
                "title": "Малые группы",
                "groups": [
                    {"name": "МЕДИА — социальные сети", "desc": "ИИ и служение. Спикеры: Ron Wismer, Andy Game."},
                    {"name": "Искусство восстановления", "desc": "Вопрос выгорания. Спикеры: А. Белев, Р. Вельчев."},
                    {"name": "Принципы управления ресурсами", "desc": "Поддержка служителей. Спикеры: Саша Ким."}
                ]
            },
            {
                "time": "16:00-17:20",
                "title": "Малые группы",
                "groups": [
                    {"name": "Медиа служение", "desc": "Спикеры: Умида."},
                    {"name": "Преемственность", "desc": "Передача веры следующему поколению."},
                    {"name": "Финансовое обеспечение пастора", "desc": "После завершения служения."}
                ]
            },
            {
                "time": "17:30-18:50",
                "title": "Малые группы",
                "groups": [
                    {"name": "CFL", "desc": "Спикеры: -"},
                    {"name": "Служение мамам", "desc": "Воспитание детей. Спикеры: Анна Гурбанова."}
                ]
            },
            {
                "time": "20:00-21:00",
                "title": "Малые группы",
                "groups": [
                    {"name": "Реабилитация зависимых", "desc": "Спикеры: -"},
                    {"name": "Бытовое насилие", "desc": "Спикеры: -"},
                    {"name": "Служение уйгурам", "desc": "Спикеры: -"}
                ]
            }
        ]
    },
    {
        "date": "15.03.2026",
        "events": [
            {"time": "08:45-10:45", "title": "УТРЕННЯЯ СЕССИЯ — ДОСТОЙНОЕ ЗАВЕРШЕНИЕ"},
            {"time": "11:25-12:30", "title": "Вечеря"},
            {"time": "14:00-18:50", "title": "Экскурсия в Анталию (Пергия, Аспендос)"},
            {"time": "20:00-22:00", "title": "ЗАКРЫТИЕ — Парад"}
        ]
    }
]


# =====================================================
# 🛟 SAFE EDIT
# =====================================================

async def safe_edit(query, text, keyboard=None):
    try:
        await query.edit_message_text(
            text=text,
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML
        )
    except BadRequest as e:
        if "Message is not modified" not in str(e):
            raise

# =====================================================
# 🧠 HISTORY STACK
# =====================================================

def push_state(context, text, keyboard):
    history = context.user_data.setdefault("history", [])
    history.append({"text": text, "keyboard": keyboard})

def back_button(lang):
    return InlineKeyboardButton(TEXTS[lang]["back"], callback_data="back")

# =====================================================
# 🚀 START
# =====================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["lang"] = "ru"

    lang = "ru"

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📅 Расписание", callback_data="schedule")],
        [InlineKeyboardButton("🌍 Language", callback_data="language")]
    ])

    text = TEXTS[lang]["start"]
    push_state(context, text, keyboard)

    await update.message.reply_text(text, reply_markup=keyboard, parse_mode=ParseMode.HTML)

# =====================================================
# 📅 SHOW SCHEDULE
# =====================================================

async def show_schedule(update, context):
    query = update.callback_query
    await query.answer()

    lang = context.user_data["lang"]

    keyboard = []
    for i, day in enumerate(SCHEDULE):
        keyboard.append([
            InlineKeyboardButton(day["date"], callback_data=f"d|{i}")
        ])

    keyboard.append([back_button(lang)])
    keyboard = InlineKeyboardMarkup(keyboard)

    text = TEXTS[lang]["schedule"]
    push_state(context, text, keyboard)
    await safe_edit(query, text, keyboard)

# =====================================================
# 📅 SHOW DATE
# =====================================================

async def show_date(update, context, day_index):
    query = update.callback_query
    await query.answer()

    lang = context.user_data["lang"]
    day = SCHEDULE[int(day_index)]

    keyboard = []
    for i, event in enumerate(day["events"]):
        keyboard.append([
            InlineKeyboardButton(
                event["time"],
                callback_data=f"t|{day_index}|{i}"
            )
        ])

    keyboard.append([back_button(lang)])
    keyboard = InlineKeyboardMarkup(keyboard)

    text = TEXTS[lang]["date"].format(date=day["date"])
    push_state(context, text, keyboard)
    await safe_edit(query, text, keyboard)

# =====================================================
# 🧩 SHOW EVENT
# =====================================================

async def show_event(update, context, day_i, event_i):
    query = update.callback_query
    await query.answer()

    lang = context.user_data["lang"]
    event = SCHEDULE[int(day_i)]["events"][int(event_i)]

    # если есть группы
    if "groups" in event:
        keyboard = []
        for i, group in enumerate(event["groups"]):
            keyboard.append([
                InlineKeyboardButton(
                    group["name"],
                    callback_data=f"g|{day_i}|{event_i}|{i}"
                )
            ])

        keyboard.append([back_button(lang)])
        keyboard = InlineKeyboardMarkup(keyboard)

        text = TEXTS[lang]["choose_group"]
        push_state(context, text, keyboard)
        await safe_edit(query, text, keyboard)

    else:
        keyboard = InlineKeyboardMarkup([[back_button(lang)]])
        text = f"<b>{event['time']}</b>\n\n{event['title']}"

        push_state(context, text, keyboard)
        await safe_edit(query, text, keyboard)

# =====================================================
# 📖 SHOW GROUP
# =====================================================

async def show_group(update, context, day_i, event_i, group_i):
    query = update.callback_query
    await query.answer()

    lang = context.user_data["lang"]
    group = SCHEDULE[int(day_i)]["events"][int(event_i)]["groups"][int(group_i)]

    text = f"<b>{group['name']}</b>\n\n{group['desc']}"
    keyboard = InlineKeyboardMarkup([[back_button(lang)]])

    push_state(context, text, keyboard)
    await safe_edit(query, text, keyboard)

# =====================================================
# ⬅ BACK
# =====================================================

async def handle_back(update, context):
    query = update.callback_query
    await query.answer()

    history = context.user_data.get("history", [])
    if len(history) < 2:
        return

    history.pop()
    prev = history[-1]

    await safe_edit(query, prev["text"], prev["keyboard"])

# =====================================================
# 🔘 BUTTON ROUTER
# =====================================================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data

    if data == "back":
        await handle_back(update, context)

    elif data == "schedule":
        await show_schedule(update, context)

    elif data.startswith("d|"):
        _, day_i = data.split("|")
        await show_date(update, context, day_i)

    elif data.startswith("t|"):
        _, day_i, event_i = data.split("|")
        await show_event(update, context, day_i, event_i)

    elif data.startswith("g|"):
        _, day_i, event_i, group_i = data.split("|")
        await show_group(update, context, day_i, event_i, group_i)

# =====================================================
# 🚀 MAIN
# =====================================================

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    print("🤖 Bot started")
    app.run_polling()

if __name__ == "__main__":
    main()
