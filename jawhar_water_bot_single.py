import html
import logging
from datetime import datetime

import telebot
from telebot import types
from supabase import create_client, Client

# Javhaar Water bot — bitta Python fayl (buyurtmachiga topshirish uchun tayyor)
# O'rnatish: python -m pip install pyTelegramBotAPI supabase

TOKEN = "8726179343:AAHu1xU9AQaHsi-gYVz6Svwk5mYlH5nKKQM"
SUPABASE_URL = "https://ewatjdluojyujbrqwjpw.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImV3YXRqZGx1b2p5dWpicnF3anB3Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc5NTg4NzkxOCwiZXhwIjoyMTExNDYzOTE4fQ.YJklZV0w5NNGypTHfzSLpm01FHJUulOFS-uEA7yJ3FQ"
ADMIN_IDS_TEXT = "1343190785"

CONTACT_PHONES = ["+998(88)5085555", "+998(77)0225555"]
WELCOME_IMAGE_URL = "https://raw.githubusercontent.com/raxma1lyv01-crypto/javhaar-water-bot/main/photo_2026-12-03_11-56-30.jpg"
INSTAGRAM_URL = "https://instagram.com/javhaarsuv"
TELEGRAM_CHANNEL_URL = "https://t.me/jizzaxwater"

ADMIN_IDS = {
    int(x.strip()) for x in ADMIN_IDS_TEXT.split(",")
    if x.strip().isdigit()
}

if (
    not TOKEN
    or TOKEN.startswith("BU_YERGA_")
    or not SUPABASE_URL
    or SUPABASE_URL.startswith("BU_YERGA_")
    or not SUPABASE_KEY
    or SUPABASE_KEY.startswith("BU_YERGA_")
):
    raise RuntimeError("TOKEN, SUPABASE_URL va SUPABASE_KEY qiymatlarini tekshiring.")
if not ADMIN_IDS:
    raise RuntimeError("ADMIN_IDS ga kamida bitta Telegram admin ID kiriting.")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("javhaar-water")

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

STATES = {}
USER_LANG = {}
GROUP_CHATS = set()


def contact_block_text(lang):
    phones_formatted = "\n".join(f"• <code>{p}</code>" for p in CONTACT_PHONES)
    if lang == "ru":
        return (
            "📞 <b>Контакты Javhaar Water</b>\n\n"
            f"{phones_formatted}\n\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Javhaar Water Instagram</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Javhaar Water Telegram</a>"
        )
    if lang == "en":
        return (
            "📞 <b>Javhaar Water Contact Numbers</b>\n\n"
            f"{phones_formatted}\n\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Javhaar Water Instagram</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Javhaar Water Telegram</a>"
        )
    return (
        "📞 <b>Javhaar Water bog‘lanish raqamlari</b>\n\n"
        f"{phones_formatted}\n\n"
        f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Javhaar Water Instagram</a>\n"
        f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Javhaar Water Telegram</a>"
    )


TEXTS = {
    "uz": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "lang_set": "✅ Til o‘zgartirildi: <b>O‘zbekcha</b>",
        "welcome_title": "💧 <b>Javhaar Water</b> botiga xush kelibsiz!",
        "welcome_body": (
            "18.9 litrli toza ichimlik suvi buyurtma qilish va shartnoma rasmiylashtirish xizmati.\n\n"
            f"📞 Bog‘lanish: <code>{CONTACT_PHONES[0]}</code>, <code>{CONTACT_PHONES[1]}</code>\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Javhaar Water Instagram</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Javhaar Water Telegram</a>"
        ),
        "admin_welcome": (
            "🛠 <b>Javhaar Water — Admin panel</b>\n"
            "Siz admin sifatida kirdingiz.\n\n"
            f"📞 Bog‘lanish: <code>{CONTACT_PHONES[0]}</code>, <code>{CONTACT_PHONES[1]}</code>\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Instagram</a> | "
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Telegram</a>"
        ),
        "reg_ask_name": "📝 Ro‘yxatdan o‘tish uchun <b>Ism va familiyangizni</b> qo‘lda kiriting (masalan: <i>Ali Valiyev</i>):",
        "reg_bad_name": "Iltimos, ism va familiyangizni to‘liqroq kiriting (kamida 2 ta belgi).",
        "reg_ask_address": "🏠 Endi <b>yashash manzilingizni</b> qo‘lda kiriting (ko‘cha, uy/kvartira, mo‘ljal):",
        "reg_bad_address": "Iltimos, yashash manzilingizni batafsilroq kiriting (kamida 4 ta belgi).",
        "reg_ask_phone": "📞 Telefon raqamingizni yuboring (tugmani bosing yoki <code>+998901234567</code> ko‘rinishida yozing):",
        "reg_done": "✅ Ro‘yxatdan muvaffaqiyatli o‘tdingiz! Xizmat turini tanlang.",
        "reg_err": "❌ Ro‘yxatdan o‘tishda xatolik yuz berdi. Qayta urinib ko‘ring.",
        "need_reg": "Avval /start orqali ro‘yxatdan o‘ting.",
        "admin_no_order": "Admin hisobidan mijoz buyurtmasi berilmaydi.",
        "cancel": "❌ Bekor qilish",
        "cancelled": "Amal bekor qilindi.",
        "btn_order": "💧 18.9L suv buyurtma",
        "btn_passport": "🪪 Shartnoma (Pasport yuborish)",
        "btn_my_orders": "📦 Buyurtmalarim",
        "btn_contact": "📞 Bog‘lanish",
        "btn_social": "🌐 Instagram & Telegram",
        "btn_lang": "🌐 Tilni o‘zgartirish",
        "btn_help": "❓ Yordam",
        "adm_new": "📥 Yangi buyurtmalar",
        "adm_active": "🚚 Qabul qilinganlar",
        "adm_all": "📋 Barcha buyurtmalar",
        "adm_contracts": "🪪 Shartnoma pasportlari",
        "adm_stats": "📊 Statistika",
        "ask_qty": "Nechta 18.9 litrli suv buyurtma qilmoqchisiz? (1 dan 100 gacha son kiriting):",
        "bad_qty": "Iltimos, 1 dan 100 gacha butun son kiriting.",
        "ask_loc": "📍 Yetkazib berish lokatsiyasini yuboring (yoki matn ko‘rinishida manzil yozing):",
        "btn_send_loc": "📍 Lokatsiyani yuborish",
        "order_saved": "✅ Buyurtmangiz qabul qilindi! Adminlar tez orada ko‘rib chiqishadi.",
        "order_err": "❌ Buyurtmani saqlashda xatolik yuz berdi.",
        "ask_passport": (
            "🪪 Shartnoma rasmiylashtirish uchun <b>pasportingiz rasmini</b> yuboring.\n"
            "Xohlasangiz rasm tagiga qo‘shimcha izoh ham yozishingiz mumkin."
        ),
        "passport_only_photo": "Iltimos, pasport rasmini (foto) yuboring.",
        "passport_saved": "✅ Pasport ma’lumotlaringiz shartnoma uchun adminga yuborildi!",
        "my_orders_title": "<b>📦 Buyurtmalaringiz</b>",
        "no_orders": "\nHozircha buyurtmalaringiz yo‘q.",
        "st_pending": "Kutilmoqda ⏳",
        "st_accepted": "Admin qabul qildi 👨‍💼",
        "st_completed": "Yetkazildi ✅",
        "st_rejected": "Rad etildi ❌",
        "social_text": (
            "🌐 <b>Javhaar Water rasmiy sahifalari</b>\n\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>{INSTAGRAM_URL}</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>{TELEGRAM_CHANNEL_URL}</a>"
        ),
        "help_client": (
            "ℹ️ <b>Yordam</b>\n"
            "• <b>💧 18.9L suv buyurtma</b> — suv miqdori va lokatsiyani yuboring.\n"
            "• <b>🪪 Shartnoma (Pasport yuborish)</b> — shartnoma uchun pasport rasmini yuboring.\n"
            "• <b>📞 Bog‘lanish</b> — aloqa raqamlarini oling."
        ),
        "help_admin": (
            "🛠 <b>Admin yo‘riqnomasi</b>\n"
            "• Yangi buyurtma tushganda <b>«✅ Qabul qilish»</b> tugmasini bosing — uni faqat bitta admin oladi.\n"
            "• Suv yetkazilgach <b>«📦 Buyurtma yetkazildi»</b> tugmasini bosing.\n"
            "• Botni Telegram guruhga qo‘shsangiz, barcha yangi buyurtmalar o‘sha guruhga ham yuboriladi."
        ),
        "fallback": "Menyudagi tugmalardan foydalaning.",
        "unknown_cmd": "Noma’lum buyruq. /start ni bosing.",
        "only_admin": "⛔ Bu bo‘lim faqat admin uchun.",
    },
    "ru": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "lang_set": "✅ Язык изменён: <b>Русский</b>",
        "welcome_title": "💧 Добро пожаловать в бот <b>Javhaar Water</b>!",
        "welcome_body": (
            "Заказ чистой питьевой воды 18.9 л и оформление договора.\n\n"
            f"📞 Контакты: <code>{CONTACT_PHONES[0]}</code>, <code>{CONTACT_PHONES[1]}</code>\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Javhaar Water Instagram</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Javhaar Water Telegram</a>"
        ),
        "admin_welcome": (
            "🛠 <b>Javhaar Water — Панель администратора</b>\n"
            "Вы вошли как администратор.\n\n"
            f"📞 Контакты: <code>{CONTACT_PHONES[0]}</code>, <code>{CONTACT_PHONES[1]}</code>\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Instagram</a> | "
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Telegram</a>"
        ),
        "reg_ask_name": "📝 Для регистрации введите вручную <b>Имя и фамилию</b> (например: <i>Али Валиев</i>):",
        "reg_bad_name": "Пожалуйста, введите имя и фамилию (минимум 2 символа).",
        "reg_ask_address": "🏠 Теперь введите вручную <b>адрес проживания</b> (улица, дом/квартира, ориентир):",
        "reg_bad_address": "Пожалуйста, укажите адрес подробнее (минимум 4 символа).",
        "reg_ask_phone": "📞 Отправьте номер телефона (нажмите кнопку или введите в формате <code>+998901234567</code>):",
        "reg_done": "✅ Регистрация успешно завершена! Выберите услугу.",
        "reg_err": "❌ Ошибка при регистрации. Попробуйте позже.",
        "need_reg": "Сначала пройдите регистрацию через /start.",
        "admin_no_order": "С аккаунта администратора заказ клиента не оформляется.",
        "cancel": "❌ Отмена",
        "cancelled": "Действие отменено.",
        "btn_order": "💧 Заказ воды 18.9л",
        "btn_passport": "🪪 Договор (Отправить паспорт)",
        "btn_my_orders": "📦 Мои заказы",
        "btn_contact": "📞 Контакты",
        "btn_social": "🌐 Instagram и Telegram",
        "btn_lang": "🌐 Сменить язык",
        "btn_help": "❓ Помощь",
        "adm_new": "📥 Новые заказы",
        "adm_active": "🚚 Принятые заказы",
        "adm_all": "📋 Все заказы",
        "adm_contracts": "🪪 Паспорта по договорам",
        "adm_stats": "📊 Статистика",
        "ask_qty": "Сколько бутылей воды 18.9 л вам нужно? (Введите число от 1 до 100):",
        "bad_qty": "Введите целое число от 1 до 100.",
        "ask_loc": "📍 Отправьте геолокацию доставки (или напишите адрес текстом):",
        "btn_send_loc": "📍 Отправить геолокацию",
        "order_saved": "✅ Ваш заказ принят! Администраторы скоро его обработают.",
        "order_err": "❌ Ошибка при сохранении заказа.",
        "ask_passport": (
            "🪪 Для оформления договора отправьте <b>фото паспорта</b>.\n"
            "При желании добавьте комментарий к фото."
        ),
        "passport_only_photo": "Пожалуйста, отправьте фотографию паспорта.",
        "passport_saved": "✅ Данные паспорта отправлены администратору для договора!",
        "my_orders_title": "<b>📦 Ваши заказы</b>",
        "no_orders": "\nУ вас пока нет заказов.",
        "st_pending": "Ожидает ⏳",
        "st_accepted": "Принят админом 👨‍💼",
        "st_completed": "Доставлен ✅",
        "st_rejected": "Отклонён ❌",
        "social_text": (
            "🌐 <b>Официальные страницы Javhaar Water</b>\n\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>{INSTAGRAM_URL}</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>{TELEGRAM_CHANNEL_URL}</a>"
        ),
        "help_client": (
            "ℹ️ <b>Помощь</b>\n"
            "• <b>💧 Заказ воды 18.9л</b> — укажите количество и геолокацию.\n"
            "• <b>🪪 Договор (Отправить паспорт)</b> — отправьте фото паспорта для договора.\n"
            "• <b>📞 Контакты</b> — получить номера телефонов."
        ),
        "help_admin": (
            "🛠 <b>Инструкция администратора</b>\n"
            "• При новом заказе нажмите <b>«✅ Принять»</b> — заказ закрепится только за одним админом.\n"
            "• После доставки нажмите <b>«📦 Заказ доставлен»</b>.\n"
            "• Если добавить бота в Telegram-группу, новые заказы будут отправляться и туда."
        ),
        "fallback": "Воспользуйтесь кнопками меню.",
        "unknown_cmd": "Неизвестная команда. Нажмите /start.",
        "only_admin": "⛔ Раздел доступен только администратору.",
    },
    "en": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "lang_set": "✅ Language updated: <b>English</b>",
        "welcome_title": "💧 Welcome to <b>Javhaar Water</b>!",
        "welcome_body": (
            "18.9L drinking water delivery and contract registration.\n\n"
            f"📞 Contact: <code>{CONTACT_PHONES[0]}</code>, <code>{CONTACT_PHONES[1]}</code>\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Javhaar Water Instagram</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Javhaar Water Telegram</a>"
        ),
        "admin_welcome": (
            "🛠 <b>Javhaar Water — Admin Panel</b>\n"
            "You are signed in as an admin.\n\n"
            f"📞 Contact: <code>{CONTACT_PHONES[0]}</code>, <code>{CONTACT_PHONES[1]}</code>\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>Instagram</a> | "
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>Telegram</a>"
        ),
        "reg_ask_name": "📝 Please manually enter your <b>Full Name</b> to register (e.g. <i>Ali Valiyev</i>):",
        "reg_bad_name": "Please enter your full name (at least 2 characters).",
        "reg_ask_address": "🏠 Now manually enter your <b>Living Address</b> (street, house/apt, landmark):",
        "reg_bad_address": "Please enter your living address (at least 4 characters).",
        "reg_ask_phone": "📞 Send your phone number (tap the button or type like <code>+998901234567</code>):",
        "reg_done": "✅ Registration completed! Choose a service.",
        "reg_err": "❌ Registration error. Please try again later.",
        "need_reg": "Please register first via /start.",
        "admin_no_order": "Client orders cannot be placed from an admin account.",
        "cancel": "❌ Cancel",
        "cancelled": "Action cancelled.",
        "btn_order": "💧 Order 18.9L Water",
        "btn_passport": "🪪 Contract (Send Passport)",
        "btn_my_orders": "📦 My Orders",
        "btn_contact": "📞 Contact",
        "btn_social": "🌐 Instagram & Telegram",
        "btn_lang": "🌐 Change Language",
        "btn_help": "❓ Help",
        "adm_new": "📥 New Orders",
        "adm_active": "🚚 Accepted Orders",
        "adm_all": "📋 All Orders",
        "adm_contracts": "🪪 Contract Passports",
        "adm_stats": "📊 Statistics",
        "ask_qty": "How many 18.9L water bottles do you need? (Enter a number from 1 to 100):",
        "bad_qty": "Please enter a whole number from 1 to 100.",
        "ask_loc": "📍 Send your delivery location (or type your address):",
        "btn_send_loc": "📍 Send Location",
        "order_saved": "✅ Your order has been received! Admins will review it shortly.",
        "order_err": "❌ Failed to save your order.",
        "ask_passport": (
            "🪪 Please send a <b>photo of your passport</b> for the contract.\n"
            "You may also add a note in the photo caption."
        ),
        "passport_only_photo": "Please send a passport photo.",
        "passport_saved": "✅ Your passport has been sent to admins for the contract!",
        "my_orders_title": "<b>📦 Your Orders</b>",
        "no_orders": "\nYou have no orders yet.",
        "st_pending": "Pending ⏳",
        "st_accepted": "Accepted by Admin 👨‍💼",
        "st_completed": "Delivered ✅",
        "st_rejected": "Rejected ❌",
        "social_text": (
            "🌐 <b>Javhaar Water Official Channels</b>\n\n"
            f"📸 Instagram: <a href='{INSTAGRAM_URL}'>{INSTAGRAM_URL}</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CHANNEL_URL}'>{TELEGRAM_CHANNEL_URL}</a>"
        ),
        "help_client": (
            "ℹ️ <b>Help</b>\n"
            "• <b>💧 Order 18.9L Water</b> — enter quantity and location.\n"
            "• <b>🪪 Contract (Send Passport)</b> — submit passport photo for contract.\n"
            "• <b>📞 Contact</b> — get phone numbers."
        ),
        "help_admin": (
            "🛠 <b>Admin Guide</b>\n"
            "• When an order arrives, tap <b>«✅ Accept»</b> — only one admin can claim it.\n"
            "• Once delivered, tap <b>«📦 Mark Delivered»</b>.\n"
            "• Adding the bot to a Telegram group sends new orders there automatically."
        ),
        "fallback": "Please use the menu buttons.",
        "unknown_cmd": "Unknown command. Press /start.",
        "only_admin": "⛔ Admin access only.",
    },
}


def esc(value):
    return html.escape(str(value if value is not None else ""))


def is_admin(telegram_id):
    return int(telegram_id) in ADMIN_IDS


def get_lang(telegram_id):
    tid = int(telegram_id)
    if tid in USER_LANG:
        return USER_LANG[tid]
    try:
        res = supabase.table("users").select("lang").eq("telegram_id", tid).limit(1).execute()
        if res.data and res.data[0].get("lang") in TEXTS:
            USER_LANG[tid] = res.data[0]["lang"]
            return USER_LANG[tid]
    except Exception:
        pass
    return "uz"


def set_lang(telegram_id, lang_code):
    if lang_code not in TEXTS:
        lang_code = "uz"
    tid = int(telegram_id)
    USER_LANG[tid] = lang_code
    try:
        supabase.table("users").update({"lang": lang_code}).eq("telegram_id", tid).execute()
    except Exception:
        pass


def tr(telegram_id, key):
    lang = get_lang(telegram_id)
    return TEXTS.get(lang, TEXTS["uz"]).get(key, TEXTS["uz"].get(key, key))


def register_group_chat(chat):
    if not chat or chat.type not in ("group", "supergroup"):
        return
    cid = int(chat.id)
    GROUP_CHATS.add(cid)
    try:
        supabase.table("groups").upsert({
            "chat_id": cid,
            "title": chat.title or "Telegram Group",
        }, on_conflict="chat_id").execute()
    except Exception:
        log.exception("Guruhni bazaga yozishda xato")


def get_all_group_ids():
    ids = set(GROUP_CHATS)
    try:
        rows = supabase.table("groups").select("chat_id").execute().data or []
        for r in rows:
            if r.get("chat_id") is not None:
                ids.add(int(r["chat_id"]))
    except Exception:
        pass
    return list(ids)


def get_user(telegram_id):
    tid = int(telegram_id)
    try:
        result = supabase.table("users").select("*").eq("telegram_id", tid).limit(1).execute()
        if result.data:
            return dict(result.data[0])
    except Exception:
        log.exception("Foydalanuvchi profili o'qilmadi")
    if is_admin(tid):
        return {
            "id": None,
            "telegram_id": tid,
            "role": "admin",
            "full_name": "Admin",
            "address": "",
            "phone": "",
            "lang": get_lang(tid),
        }
    return None


def ensure_client(message):
    user = get_user(message.from_user.id)
    if not user:
        bot.send_message(message.chat.id, tr(message.from_user.id, "need_reg"))
        return None
    if is_admin(message.from_user.id):
        bot.send_message(message.chat.id, tr(message.from_user.id, "admin_no_order"))
        return None
    return user


def require_admin(message):
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, tr(message.from_user.id, "only_admin"))
        return False
    return True


def cancel_markup(telegram_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton(tr(telegram_id, "cancel")))
    return markup


def main_menu(telegram_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    if is_admin(telegram_id):
        markup.add(
            types.KeyboardButton(tr(telegram_id, "adm_new")),
            types.KeyboardButton(tr(telegram_id, "adm_active")),
            types.KeyboardButton(tr(telegram_id, "adm_all")),
            types.KeyboardButton(tr(telegram_id, "adm_contracts")),
            types.KeyboardButton(tr(telegram_id, "adm_stats")),
            types.KeyboardButton(tr(telegram_id, "btn_contact")),
            types.KeyboardButton(tr(telegram_id, "btn_lang")),
            types.KeyboardButton(tr(telegram_id, "btn_help")),
        )
    else:
        markup.add(
            types.KeyboardButton(tr(telegram_id, "btn_order")),
            types.KeyboardButton(tr(telegram_id, "btn_passport")),
            types.KeyboardButton(tr(telegram_id, "btn_my_orders")),
            types.KeyboardButton(tr(telegram_id, "btn_contact")),
            types.KeyboardButton(tr(telegram_id, "btn_social")),
            types.KeyboardButton(tr(telegram_id, "btn_lang")),
            types.KeyboardButton(tr(telegram_id, "btn_help")),
        )
    return markup


def language_inline_markup():
    markup = types.InlineKeyboardMarkup(row_width=3)
    markup.add(
        types.InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="set_lang:uz"),
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data="set_lang:ru"),
        types.InlineKeyboardButton("🇬🇧 English", callback_data="set_lang:en"),
    )
    return markup


def admin_accept_markup(order_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(
        "✅ Qabul qilish",
        callback_data=f"adm_claim:{order_id}"
    ))
    return markup


def admin_delivered_markup(order_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(
        "📦 Buyurtma yetkazildi",
        callback_data=f"adm_done:{order_id}"
    ))
    return markup


def broadcast_to_groups(text, location=None, photo_file_id=None):
    for gid in get_all_group_ids():
        try:
            if photo_file_id:
                bot.send_photo(gid, photo_file_id, caption=text)
            else:
                bot.send_message(gid, text)
            if location:
                bot.send_location(gid, location[0], location[1])
        except Exception:
            log.exception("Guruhga xabar yuborilmadi: %s", gid)


def notify_admins_new_order(order_id, text, location=None):
    markup = admin_accept_markup(order_id)
    for admin_id in ADMIN_IDS:
        try:
            bot.send_message(admin_id, text, reply_markup=markup)
            if location:
                bot.send_location(admin_id, location[0], location[1])
        except Exception:
            log.exception("Adminga buyurtma yuborilmadi: %s", admin_id)
    broadcast_to_groups(text, location=location)


def notify_admins_passport(text, photo_file_id):
    for admin_id in ADMIN_IDS:
        try:
            bot.send_photo(admin_id, photo_file_id, caption=text)
        except Exception:
            log.exception("Adminga pasport yuborilmadi: %s", admin_id)
    broadcast_to_groups(text, photo_file_id=photo_file_id)


def send_welcome_screen(chat_id, telegram_id):
    if is_admin(telegram_id):
        caption = tr(telegram_id, "admin_welcome")
    else:
        caption = f"{tr(telegram_id, 'welcome_title')}\n\n{tr(telegram_id, 'welcome_body')}"
    try:
        bot.send_photo(
            chat_id,
            WELCOME_IMAGE_URL,
            caption=caption,
            reply_markup=main_menu(telegram_id),
        )
    except Exception:
        bot.send_message(
            chat_id,
            caption,
            reply_markup=main_menu(telegram_id),
        )


def save_user_profile(telegram_id, full_name, address, phone):
    tid = int(telegram_id)
    lang = get_lang(tid)
    role_val = "admin" if is_admin(tid) else "client"
    existing = supabase.table("users").select("id, role").eq("telegram_id", tid).limit(1).execute()
    if existing.data:
        supabase.table("users").update({
            "full_name": full_name,
            "address": address,
            "phone": phone,
            "lang": lang,
        }).eq("telegram_id", tid).execute()
    else:
        supabase.table("users").insert({
            "telegram_id": tid,
            "full_name": full_name,
            "address": address,
            "phone": phone,
            "lang": lang,
            "role": role_val,
        }).execute()


# -------------------- GURUHGA QO'SHILGANDA --------------------

@bot.my_chat_member_handler()
def on_my_chat_member(update: types.ChatMemberUpdated):
    chat = update.chat
    if chat and chat.type in ("group", "supergroup"):
        new_status = update.new_chat_member.status
        if new_status in ("member", "administrator"):
            register_group_chat(chat)
            try:
                bot.send_message(
                    chat.id,
                    "💧 <b>Javhaar Water</b> boti guruhga ulandi!\n"
                    "Yangi buyurtmalar va shartnoma pasportlari shu guruhga yuboriladi."
                )
            except Exception:
                pass
        elif new_status in ("left", "kicked"):
            GROUP_CHATS.discard(int(chat.id))


# -------------------- START & TIL --------------------

@bot.message_handler(commands=["start"])
def start(message):
    if message.chat.type in ("group", "supergroup"):
        register_group_chat(message.chat)
        bot.reply_to(message, "💧 <b>Javhaar Water</b> guruhda faol.")
        return

    tid = message.from_user.id
    STATES.pop(tid, None)
    user = get_user(tid)

    if not user and not is_admin(tid):
        bot.send_message(
            message.chat.id,
            TEXTS["uz"]["choose_lang"],
            reply_markup=language_inline_markup(),
        )
        STATES[tid] = {"step": "reg_name"}
        bot.send_message(
            message.chat.id,
            tr(tid, "reg_ask_name"),
            reply_markup=cancel_markup(tid),
        )
        return

    send_welcome_screen(message.chat.id, tid)


@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["btn_lang"], TEXTS["ru"]["btn_lang"], TEXTS["en"]["btn_lang"]
))
def change_language_menu(message):
    bot.send_message(
        message.chat.id,
        tr(message.from_user.id, "choose_lang"),
        reply_markup=language_inline_markup(),
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("set_lang:"))
def callback_set_lang(call):
    lang_code = call.data.split(":", 1)[1]
    set_lang(call.from_user.id, lang_code)
    bot.answer_callback_query(call.id, "OK")
    try:
        bot.edit_message_text(
            tr(call.from_user.id, "lang_set"),
            call.message.chat.id,
            call.message.message_id,
        )
    except Exception:
        pass
    if call.from_user.id not in STATES:
        send_welcome_screen(call.message.chat.id, call.from_user.id)


@bot.message_handler(commands=["cancel"])
@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["cancel"], TEXTS["ru"]["cancel"], TEXTS["en"]["cancel"]
))
def cancel_action(message):
    tid = message.from_user.id
    STATES.pop(tid, None)
    bot.send_message(message.chat.id, tr(tid, "cancelled"), reply_markup=main_menu(tid))


# -------------------- RO'YXATDAN O'TISH --------------------

@bot.message_handler(func=lambda m: m.chat.type == "private" and STATES.get(m.from_user.id, {}).get("step") == "reg_name")
def reg_step_name(message):
    tid = message.from_user.id
    name = (message.text or "").strip()
    if len(name) < 2:
        bot.send_message(message.chat.id, tr(tid, "reg_bad_name"))
        return
    STATES[tid] = {"step": "reg_address", "full_name": name}
    bot.send_message(message.chat.id, tr(tid, "reg_ask_address"), reply_markup=cancel_markup(tid))


@bot.message_handler(func=lambda m: m.chat.type == "private" and STATES.get(m.from_user.id, {}).get("step") == "reg_address")
def reg_step_address(message):
    tid = message.from_user.id
    addr = (message.text or "").strip()
    if len(addr) < 4:
        bot.send_message(message.chat.id, tr(tid, "reg_bad_address"))
        return
    STATES[tid]["address"] = addr
    STATES[tid]["step"] = "reg_phone"

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    btn_txt = {
        "uz": "📞 Telefon raqamni yuborish",
        "ru": "📞 Отправить номер телефона",
        "en": "📞 Send Phone Number",
    }[get_lang(tid)]
    markup.add(types.KeyboardButton(btn_txt, request_contact=True))
    markup.add(types.KeyboardButton(tr(tid, "cancel")))
    bot.send_message(message.chat.id, tr(tid, "reg_ask_phone"), reply_markup=markup)


def _complete_registration(message, phone):
    tid = message.from_user.id
    state = STATES.get(tid, {})
    full_name = state.get("full_name") or (message.from_user.full_name or "Mijoz")
    address = state.get("address") or ""
    try:
        save_user_profile(tid, full_name, address, phone)
        STATES.pop(tid, None)
        bot.send_message(message.chat.id, tr(tid, "reg_done"), reply_markup=main_menu(tid))
        send_welcome_screen(message.chat.id, tid)
    except Exception:
        log.exception("Ro'yxatdan o'tish xatosi")
        bot.send_message(message.chat.id, tr(tid, "reg_err"))


@bot.message_handler(content_types=["contact"])
def reg_contact_handler(message):
    tid = message.from_user.id
    if not message.contact or message.contact.user_id != tid:
        bot.send_message(message.chat.id, tr(tid, "reg_ask_phone"))
        return
    _complete_registration(message, message.contact.phone_number)


@bot.message_handler(func=lambda m: m.chat.type == "private" and STATES.get(m.from_user.id, {}).get("step") == "reg_phone")
def reg_phone_text(message):
    tid = message.from_user.id
    phone = (message.text or "").strip()
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 7:
        bot.send_message(message.chat.id, tr(tid, "reg_ask_phone"))
        return
    _complete_registration(message, phone)


# -------------------- MIJOZ: SUV BUYURTMASI --------------------

@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["btn_order"], TEXTS["ru"]["btn_order"], TEXTS["en"]["btn_order"]
))
def start_water_order(message):
    user = ensure_client(message)
    if not user:
        return
    tid = message.from_user.id
    STATES[tid] = {"step": "water_qty"}
    bot.send_message(message.chat.id, tr(tid, "ask_qty"), reply_markup=cancel_markup(tid))


@bot.message_handler(func=lambda m: m.chat.type == "private" and STATES.get(m.from_user.id, {}).get("step") == "water_qty")
def water_qty_step(message):
    tid = message.from_user.id
    txt = (message.text or "").strip()
    if not txt.isdigit() or not (1 <= int(txt) <= 100):
        bot.send_message(message.chat.id, tr(tid, "bad_qty"))
        return
    STATES[tid].update({"quantity": int(txt), "step": "water_loc"})
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(types.KeyboardButton(tr(tid, "btn_send_loc"), request_location=True))
    markup.add(types.KeyboardButton(tr(tid, "cancel")))
    bot.send_message(message.chat.id, tr(tid, "ask_loc"), reply_markup=markup)


def finalize_water_order(message, lat=None, lon=None, manual_address=None):
    tid = message.from_user.id
    user = ensure_client(message)
    if not user:
        return
    state = STATES.get(tid, {})
    qty = state.get("quantity", 1)
    addr_display = manual_address or user.get("address") or ("Telegram lokatsiyasi" if lat is not None else "-")

    try:
        res = supabase.table("orders").insert({
            "client_id": user.get("id"),
            "quantity": int(qty),
            "latitude": lat,
            "longitude": lon,
            "address_text": addr_display,
            "status": "pending",
        }).execute()
        order_id = str(res.data[0]["id"]) if (res.data and res.data[0].get("id") is not None) else f"ord_{int(datetime.now().timestamp())}"

        text = (
            "🆕 <b>Javhaar Water — Yangi suv buyurtmasi</b>\n\n"
            f"🆔 Buyurtma: <code>{esc(order_id)}</code>\n"
            f"👤 Mijoz: {esc(user.get('full_name'))}\n"
            f"📞 Telefon: {esc(user.get('phone') or '-')}\n"
            f"🏠 Manzil: {esc(addr_display)}\n"
            f"💧 Mahsulot: 18.9 litrli suv\n"
            f"🔢 Miqdor: {qty} dona\n"
            "📌 Holati: Kutilmoqda ⏳"
        )
        loc = (lat, lon) if (lat is not None and lon is not None) else None
        notify_admins_new_order(order_id, text, location=loc)
        STATES.pop(tid, None)
        bot.send_message(message.chat.id, tr(tid, "order_saved"), reply_markup=main_menu(tid))
    except Exception:
        log.exception("Buyurtmani saqlashda xato")
        bot.send_message(message.chat.id, tr(tid, "order_err"), reply_markup=main_menu(tid))


@bot.message_handler(content_types=["location"])
def water_location_handler(message):
    tid = message.from_user.id
    state = STATES.get(tid)
    if state and state.get("step") == "water_loc":
        finalize_water_order(
            message,
            lat=message.location.latitude,
            lon=message.location.longitude,
        )


@bot.message_handler(func=lambda m: m.chat.type == "private" and STATES.get(m.from_user.id, {}).get("step") == "water_loc")
def water_text_address_handler(message):
    addr = (message.text or "").strip()
    if len(addr) < 3:
        bot.send_message(message.chat.id, tr(message.from_user.id, "ask_loc"))
        return
    finalize_water_order(message, manual_address=addr)


# -------------------- MIJOZ: SHARTNOMA UCHUN PASPORT YUBORISH --------------------

@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["btn_passport"], TEXTS["ru"]["btn_passport"], TEXTS["en"]["btn_passport"]
))
def start_passport_contract(message):
    user = ensure_client(message)
    if not user:
        return
    tid = message.from_user.id
    STATES[tid] = {"step": "passport_photo"}
    bot.send_message(message.chat.id, tr(tid, "ask_passport"), reply_markup=cancel_markup(tid))


@bot.message_handler(content_types=["photo"])
def passport_photo_handler(message):
    tid = message.from_user.id
    state = STATES.get(tid)
    if not state or state.get("step") != "passport_photo":
        return
    user = ensure_client(message)
    if not user:
        return
    photo_id = message.photo[-1].file_id
    note = (message.caption or "").strip()
    try:
        supabase.table("contracts").insert({
            "client_id": user.get("id"),
            "telegram_id": tid,
            "full_name": user.get("full_name") or "",
            "phone": user.get("phone") or "",
            "address": user.get("address") or "",
            "passport_file_id": photo_id,
            "note": note,
            "status": "pending",
        }).execute()

        caption = (
            "🪪 <b>Javhaar Water — Shartnoma uchun pasport</b>\n\n"
            f"👤 Mijoz: {esc(user.get('full_name'))}\n"
            f"📞 Telefon: {esc(user.get('phone') or '-')}\n"
            f"🏠 Manzil: {esc(user.get('address') or '-')}\n"
            f"📝 Izoh: {esc(note or 'Yo‘q')}"
        )
        notify_admins_passport(caption, photo_id)
        STATES.pop(tid, None)
        bot.send_message(message.chat.id, tr(tid, "passport_saved"), reply_markup=main_menu(tid))
    except Exception:
        log.exception("Pasport yuborishda xato")
        bot.send_message(message.chat.id, tr(tid, "order_err"), reply_markup=main_menu(tid))


@bot.message_handler(func=lambda m: m.chat.type == "private" and STATES.get(m.from_user.id, {}).get("step") == "passport_photo")
def passport_non_photo(message):
    bot.send_message(message.chat.id, tr(message.from_user.id, "passport_only_photo"))


# -------------------- MIJOZ: BUYURTMALARIM, BOG'LANISH, IJTIMOIY TARMOQ, YORDAM --------------------

def format_status_label(tid, status):
    mapping = {
        "pending": "st_pending",
        "accepted": "st_accepted",
        "completed": "st_completed",
        "rejected": "st_rejected",
    }
    key = mapping.get(status)
    return tr(tid, key) if key else (status or "-")


@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["btn_my_orders"], TEXTS["ru"]["btn_my_orders"], TEXTS["en"]["btn_my_orders"]
))
def my_orders_handler(message):
    user = ensure_client(message)
    if not user:
        return
    tid = message.from_user.id
    lines = [tr(tid, "my_orders_title")]
    try:
        q = supabase.table("orders").select("*")
        if user.get("id") is not None:
            q = q.eq("client_id", user["id"])
        rows = q.order("created_at", desc=True).limit(20).execute().data or []
        for o in rows:
            lines.append(
                f"\n💧 18.9L: <b>{esc(o.get('quantity'))}</b> dona | "
                f"{esc(format_status_label(tid, o.get('status')))}"
            )
    except Exception:
        log.exception("Mijoz buyurtmalarini o'qishda xato")
    if len(lines) == 1:
        lines.append(tr(tid, "no_orders"))
    bot.send_message(message.chat.id, "\n".join(lines))


@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["btn_contact"], TEXTS["ru"]["btn_contact"], TEXTS["en"]["btn_contact"]
))
def contact_numbers_handler(message):
    tid = message.from_user.id
    bot.send_message(message.chat.id, contact_block_text(get_lang(tid)))


@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["btn_social"], TEXTS["ru"]["btn_social"], TEXTS["en"]["btn_social"]
))
def social_handler(message):
    bot.send_message(message.chat.id, tr(message.from_user.id, "social_text"), disable_web_page_preview=False)


@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["btn_help"], TEXTS["ru"]["btn_help"], TEXTS["en"]["btn_help"]
))
def help_handler(message):
    tid = message.from_user.id
    key = "help_admin" if is_admin(tid) else "help_client"
    bot.send_message(message.chat.id, tr(tid, key))


# -------------------- ADMIN: BUYURTMANI BITTA ADMIN QABUL QILISHI VA YETKAZILDI TUGMASI --------------------

def _get_order_by_id(order_id):
    res = supabase.table("orders").select("*").eq("id", int(order_id)).limit(1).execute()
    return res.data[0] if res.data else None


def _get_client_info(client_id):
    if not client_id:
        return {}
    res = supabase.table("users").select("full_name, phone, address, telegram_id").eq("id", client_id).limit(1).execute()
    return res.data[0] if res.data else {}


@bot.callback_query_handler(func=lambda c: c.data.startswith("adm_claim:"))
def admin_claim_order(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "Faqat admin!", show_alert=True)
        return

    order_id = call.data.split(":", 1)[1]
    admin_tid = int(call.from_user.id)
    admin_user = get_user(admin_tid)
    admin_name = (admin_user or {}).get("full_name") or (call.from_user.full_name or f"Admin {admin_tid}")

    order = _get_order_by_id(order_id)
    if not order:
        bot.answer_callback_query(call.id, "Buyurtma topilmadi.", show_alert=True)
        return

    current_status = order.get("status")
    accepted_by = order.get("accepted_by")

    if current_status != "pending" or (accepted_by is not None and int(accepted_by) != admin_tid):
        bot.answer_callback_query(
            call.id,
            "Bu buyurtmani boshqa admin allaqachon qabul qilgan!",
            show_alert=True,
        )
        try:
            bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
        except Exception:
            pass
        return

    supabase.table("orders").update({
        "status": "accepted",
        "accepted_by": admin_tid,
    }).eq("id", order.get("id")).eq("status", "pending").execute()

    bot.answer_callback_query(call.id, "✅ Buyurtma sizga biriktirildi!")

    try:
        updated_text = (
            f"{call.message.text or ''}\n\n"
            f"👨‍💼 Qabul qildi: <b>{esc(admin_name)}</b>"
        ).strip()
        bot.edit_message_text(
            updated_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=admin_delivered_markup(str(order.get("id"))),
        )
    except Exception:
        try:
            bot.edit_message_reply_markup(
                call.message.chat.id,
                call.message.message_id,
                reply_markup=admin_delivered_markup(str(order.get("id"))),
            )
        except Exception:
            pass

    for other_admin in ADMIN_IDS:
        if other_admin != admin_tid:
            try:
                bot.send_message(
                    other_admin,
                    f"ℹ️ Buyurtma <code>{esc(order.get('id'))}</code> <b>{esc(admin_name)}</b> tomonidan qabul qilindi.",
                )
            except Exception:
                pass

    client = _get_client_info(order.get("client_id"))
    if client.get("telegram_id"):
        try:
            bot.send_message(int(client["telegram_id"]), "👨‍💼 Buyurtmangiz admin tomonidan qabul qilindi!")
        except Exception:
            pass


@bot.callback_query_handler(func=lambda c: c.data.startswith("adm_done:"))
def admin_mark_delivered(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "Faqat admin!", show_alert=True)
        return

    order_id = call.data.split(":", 1)[1]
    admin_tid = int(call.from_user.id)
    order = _get_order_by_id(order_id)
    if not order:
        bot.answer_callback_query(call.id, "Buyurtma topilmadi.", show_alert=True)
        return

    accepted_by = order.get("accepted_by")
    if accepted_by is not None and int(accepted_by) != admin_tid:
        bot.answer_callback_query(
            call.id,
            "Faqat buyurtmani qabul qilgan admin «Yetkazildi» tugmasini bosa oladi.",
            show_alert=True,
        )
        return

    if order.get("status") == "completed":
        bot.answer_callback_query(call.id, "Buyurtma allaqachon yetkazilgan.", show_alert=True)
        return

    supabase.table("orders").update({"status": "completed"}).eq("id", order.get("id")).execute()
    bot.answer_callback_query(call.id, "📦 Buyurtma yetkazildi deb belgilandi!")

    try:
        done_text = (
            f"{call.message.text or ''}\n\n"
            f"✅ Holati: <b>Yetkazildi</b>"
        ).strip()
        bot.edit_message_text(done_text, call.message.chat.id, call.message.message_id, reply_markup=None)
    except Exception:
        try:
            bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
        except Exception:
            pass

    done_notice = (
        f"✅ <b>Javhaar Water — Buyurtma yetkazildi</b>\n"
        f"🆔 Buyurtma: <code>{esc(order.get('id'))}</code>\n"
        f"💧 Miqdor: {esc(order.get('quantity'))} dona"
    )
    broadcast_to_groups(done_notice)

    client = _get_client_info(order.get("client_id"))
    if client.get("telegram_id"):
        try:
            bot.send_message(int(client["telegram_id"]), "✅ Buyurtmangiz muvaffaqiyatli yetkazildi! Rahmat.")
        except Exception:
            pass


# -------------------- ADMIN MENYU BO'LIMLARI --------------------

@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["adm_new"], TEXTS["ru"]["adm_new"], TEXTS["en"]["adm_new"],
    TEXTS["uz"]["adm_active"], TEXTS["ru"]["adm_active"], TEXTS["en"]["adm_active"],
    TEXTS["uz"]["adm_all"], TEXTS["ru"]["adm_all"], TEXTS["en"]["adm_all"],
))
def admin_list_orders(message):
    if not require_admin(message):
        return
    tid = message.from_user.id
    txt = message.text
    try:
        q = supabase.table("orders").select("*")
        if txt in (TEXTS["uz"]["adm_new"], TEXTS["ru"]["adm_new"], TEXTS["en"]["adm_new"]):
            q = q.eq("status", "pending")
        elif txt in (TEXTS["uz"]["adm_active"], TEXTS["ru"]["adm_active"], TEXTS["en"]["adm_active"]):
            q = q.eq("status", "accepted")
        rows = q.order("created_at", desc=True).limit(25).execute().data or []
        if not rows:
            bot.send_message(message.chat.id, "Hozircha buyurtmalar yo‘q.")
            return
        for o in rows:
            client = _get_client_info(o.get("client_id"))
            addr_val = o.get("address_text") or client.get("address") or "-"
            text = (
                "💧 <b>Javhaar Water buyurtmasi</b>\n"
                f"🆔 ID: <code>{esc(o.get('id'))}</code>\n"
                f"👤 Mijoz: {esc(client.get('full_name') or 'Mijoz')}\n"
                f"📞 Tel: {esc(client.get('phone') or '-')}\n"
                f"🏠 Manzil: {esc(addr_val)}\n"
                f"🔢 Miqdor: {esc(o.get('quantity'))} dona\n"
                f"📌 Holat: {esc(format_status_label(tid, o.get('status')))}"
            )
            markup = None
            if o.get("status") == "pending":
                markup = admin_accept_markup(str(o.get("id")))
            elif o.get("status") == "accepted":
                acc_by = o.get("accepted_by")
                if acc_by is None or int(acc_by) == int(tid):
                    markup = admin_delivered_markup(str(o.get("id")))

            bot.send_message(message.chat.id, text, reply_markup=markup)
            if o.get("latitude") is not None and o.get("longitude") is not None:
                bot.send_location(message.chat.id, o["latitude"], o["longitude"])
    except Exception:
        log.exception("Admin buyurtmalarini olishda xato")
        bot.send_message(message.chat.id, "Buyurtmalarni olishda xatolik yuz berdi.")


@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["adm_contracts"], TEXTS["ru"]["adm_contracts"], TEXTS["en"]["adm_contracts"]
))
def admin_contracts_list(message):
    if not require_admin(message):
        return
    try:
        rows = supabase.table("contracts").select("*").order("created_at", desc=True).limit(20).execute().data or []
        if not rows:
            bot.send_message(message.chat.id, "Hozircha shartnoma pasportlari yo‘q.")
            return
        for c in rows:
            caption = (
                "🪪 <b>Shartnoma pasporti</b>\n"
                f"👤 Mijoz: {esc(c.get('full_name') or '-')}\n"
                f"📞 Tel: {esc(c.get('phone') or '-')}\n"
                f"🏠 Manzil: {esc(c.get('address') or '-')}\n"
                f"📝 Izoh: {esc(c.get('note') or '-')}"
            )
            if c.get("passport_file_id"):
                bot.send_photo(message.chat.id, c["passport_file_id"], caption=caption)
            else:
                bot.send_message(message.chat.id, caption)
    except Exception:
        log.exception("Shartnomalarni olishda xato")
        bot.send_message(message.chat.id, "Shartnomalarni olishda xatolik yuz berdi.")


@bot.message_handler(func=lambda m: m.chat.type == "private" and m.text in (
    TEXTS["uz"]["adm_stats"], TEXTS["ru"]["adm_stats"], TEXTS["en"]["adm_stats"]
))
def admin_stats_handler(message):
    if not require_admin(message):
        return
    try:
        users_count = len(supabase.table("users").select("id").execute().data or [])
        orders = supabase.table("orders").select("id, status, quantity").execute().data or []
        total_orders = len(orders)
        pending_cnt = sum(1 for o in orders if o.get("status") == "pending")
        accepted_cnt = sum(1 for o in orders if o.get("status") == "accepted")
        delivered_cnt = sum(1 for o in orders if o.get("status") == "completed")
        total_bottles = sum(int(o.get("quantity") or 0) for o in orders)
        groups_cnt = len(get_all_group_ids())

        text = (
            "📊 <b>Javhaar Water statistikasi</b>\n\n"
            f"👥 Foydalanuvchilar: {users_count}\n"
            f"📦 Jami buyurtmalar: {total_orders}\n"
            f"⏳ Kutilmoqda: {pending_cnt}\n"
            f"👨‍💼 Qabul qilingan: {accepted_cnt}\n"
            f"✅ Yetkazilgan: {delivered_cnt}\n"
            f"💧 Jami suv (18.9L): {total_bottles} dona\n"
            f"📣 Ulangan guruhlar: {groups_cnt}"
        )
        bot.send_message(message.chat.id, text)
    except Exception:
        log.exception("Statistika xatosi")
        bot.send_message(message.chat.id, "Statistikani hisoblashda xatolik.")


@bot.message_handler(commands=["myid"])
def my_id_cmd(message):
    bot.reply_to(message, f"ID: <code>{message.from_user.id}</code> | Chat ID: <code>{message.chat.id}</code>")


@bot.message_handler(func=lambda m: True)
def fallback_handler(message):
    if message.chat.type in ("group", "supergroup"):
        register_group_chat(message.chat)
        return
    tid = message.from_user.id
    if message.text and message.text.startswith("/"):
        bot.send_message(message.chat.id, tr(tid, "unknown_cmd"))
    else:
        bot.send_message(message.chat.id, tr(tid, "fallback"), reply_markup=main_menu(tid))


import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Javhaar Water Bot is running 24/7!")

    def log_message(self, format, *args):
        pass


def run_health_server():
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    log.info("Javhaar Water bot 24/7 rejimda ishga tushmoqda...")
    bot.infinity_polling(
        skip_pending=True,
        timeout=30,
        long_polling_timeout=30,
        allowed_updates=["message", "callback_query", "my_chat_member"],
    )
