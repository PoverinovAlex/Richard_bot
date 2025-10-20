import telebot
from telebot import types
bot = telebot.TeleBot('7993781319:AAFAniMq7YFxO15zVvyjj6JN0JXMuhxw6uo', parse_mode="HTML")

# --- Состояния ожидания ---
waiting_photo = set()
waiting_video = set()
waiting_text  = set()

# Один админ (назначается командой /setadmin)
admin_id = None

# --- Клавиатура ---
def main_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(types.KeyboardButton("Отправить фото"))
    kb.row(types.KeyboardButton("Отправить видео"))
    kb.row(types.KeyboardButton("Отправить текст"))
    return kb

# --- Команды ---
@bot.message_handler(commands=["start"])
def cmd_start(m: types.Message):
    bot.send_message(m.chat.id, "Салам. Выберите действие в меню ниже.", reply_markup=main_kb())

@bot.message_handler(commands=["setadmin"])
def cmd_setadmin(m: types.Message):
    global admin_id
    admin_id = m.from_user.id
    bot.reply_to(m, f"Вы назначены админом. Ваш id: {admin_id}")

# --- Обработка текстовых сообщений (кнопки + передача текстового контента админу) ---
@bot.message_handler(content_types=["text"])
def on_text(m: types.Message):
    text = (m.text or "").strip()

    # Нажатие кнопок
    if text == "Отправить фото":
        # сбрасываем другие ожидания для пользователя
        waiting_video.discard(m.from_user.id)
        waiting_text.discard(m.from_user.id)
        waiting_photo.add(m.from_user.id)
        bot.send_message(m.chat.id, "Грузите фото одним сообщением (можно с подписью).")
        return

    if text == "Отправить видео":
        waiting_photo.discard(m.from_user.id)
        waiting_text.discard(m.from_user.id)
        waiting_video.add(m.from_user.id)
        bot.send_message(m.chat.id, "Грузите видео одним сообщением (можно с подписью).")
        return

    if text == "Отправить текст":
        waiting_photo.discard(m.from_user.id)
        waiting_video.discard(m.from_user.id)
        waiting_text.add(m.from_user.id)
        bot.send_message(m.chat.id, "Отправьте текст поста одним сообщением.")
        return

    # Пользователь прислал текст как контент после «Отправить текст»
    if m.from_user.id in waiting_text:
        if admin_id is None:
            bot.reply_to(m, "Админ не назначен. Выполните /setadmin с аккаунта модератора.")
            waiting_text.discard(m.from_user.id)
            return

        u = m.from_user
        header = (
            f"<b>Новая текстовая предложка</b>\n"
            f"От: {u.first_name or ''} {u.last_name or ''} (id {u.id}) "
            f"@{u.username or '—'}"
        )
        bot.send_message(admin_id, header)
        bot.send_message(admin_id, m.text)

        bot.reply_to(m, "Текст отправлен админу. Спасибо!")
        waiting_text.discard(m.from_user.id)
        return

    # Иначе — подсказка
    bot.send_message(m.chat.id, "Выберите действие: «Отправить фото», «Отправить видео» или «Отправить текст».", reply_markup=main_kb())

# --- Пришло фото ---
@bot.message_handler(content_types=["photo"])
def on_photo(m: types.Message):
    if m.from_user.id not in waiting_photo:
        bot.reply_to(m, "Сначала нажмите «Отправить фото».")
        return
    if admin_id is None:
        bot.reply_to(m, "Админ не назначен. Выполните /setadmin с аккаунта модератора.")
        waiting_photo.discard(m.from_user.id)
        return

    file_id = m.photo[-1].file_id
    cap = m.caption or ""

    u = m.from_user
    header = (
        f"<b>Новое фото</b>\n"
        f"От: {u.first_name or ''} {u.last_name or ''} (id {u.id}) "
        f"@{u.username or '—'}"
    )
    bot.send_message(admin_id, header)
    bot.send_photo(admin_id, file_id, caption=cap)

    bot.reply_to(m, "Фото отправлено админу. Спасибо!")
    waiting_photo.discard(m.from_user.id)

# --- Пришло видео ---
@bot.message_handler(content_types=["video"])
def on_video(m: types.Message):
    if m.from_user.id not in waiting_video:
        bot.reply_to(m, "Сначала нажмите «Отправить видео».")
        return
    if admin_id is None:
        bot.reply_to(m, "Админ не назначен. Выполните /setadmin с аккаунта модератора.")
        waiting_video.discard(m.from_user.id)
        return

    file_id = m.video.file_id
    cap = m.caption or ""

    u = m.from_user
    header = (
        f"<b>Новое видео</b>\n"
        f"От: {u.first_name or ''} {u.last_name or ''} (id {u.id}) "
        f"@{u.username or '—'}"
    )
    bot.send_message(admin_id, header)
    bot.send_video(admin_id, file_id, caption=cap)

    bot.reply_to(m, "Видео отправлено админу. Спасибо!")
    waiting_video.discard(m.from_user.id)

# --- Запуск ---
bot.infinity_polling(skip_pending=True)
