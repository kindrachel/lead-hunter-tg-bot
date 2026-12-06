import html
import logging
from pyrogram import Client, filters
from pyrogram.types import Message
from aiogram import Bot

from config import load_ubconfig, load_botconfig
from database import get_keywords, get_stopwords

logger = logging.getLogger(__name__)
ub_cfg = load_ubconfig()
bot_cfg = load_botconfig()

app = Client("lead_hunter_session", api_id=ub_cfg.id, api_hash=ub_cfg.hash)
notifier_bot: Bot | None = None

@app.on_message(filters.group & filters.text)
async def catch_leads(client: Client, message: Message):
    if not message.from_user or message.from_user.is_bot or message.from_user.is_self:
        return

    text_lower = message.text.lower()

    stopwords = get_stopwords()
    if any(stop in text_lower for stop in stopwords):
        return

    keywords = get_keywords()
    matched_category = None
    matched_word = None

    for word, category in keywords:
        if word in text_lower:
            matched_category = category
            matched_word = word
            break

    if not matched_category or not notifier_bot:
        return

    user = message.from_user
    safe_name = html.escape(user.first_name or "Без имени")
    safe_chat = html.escape(message.chat.title or "Частный чат")
    safe_word = html.escape(matched_word)
    safe_text = html.escape(message.text[:800])

    if user.username:
        contact = f"@{html.escape(user.username)}"
    else:
        contact = f'<a href="tg://user?id={user.id}">Написать в ЛС</a>'

    if message.chat.username:
        msg_link = f'<a href="{message.link}">Открыть сообщение</a>'
    else:
        msg_link = "Закрытый чат"

    lead_text = (
        f"🔥 <b>Новый лид! Категория: {matched_category}</b>\n"
        f"🔑 Триггер: <code>{safe_word}</code>\n\n"
        f"👤 <b>Клиент:</b> {safe_name} ({contact})\n"
        f"💬 <b>Чат:</b> {safe_chat}\n"
        f"🔗 <b>Сообщение:</b> {msg_link}\n\n"
        f"📝 <b>Текст запроса:</b>\n<i>{safe_text}</i>"
    )

    try:
        await notifier_bot.send_message(
            chat_id=bot_cfg.admin_id,
            text=lead_text,
            parse_mode="HTML",
            disable_web_page_preview=True
        )
        logger.info(f"Отправлен лид от {user.id} по ключу '{matched_word}'")
    except Exception as e:
        logger.error(f"Ошибка отправки лида в бот: {e}")
