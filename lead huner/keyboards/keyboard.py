from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

def main_menu() -> InlineKeyboardMarkup:
    """Главное меню управления парсером"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🔑 Ключевые слова', callback_data='list_keywords')],
        [InlineKeyboardButton(text='🚫 Стоп-слова', callback_data='list_stopwords')],
        [
            InlineKeyboardButton(text='➕ Ключ (Сайт)', callback_data='add_key_site'),
            InlineKeyboardButton(text='➕ Ключ (Бот)', callback_data='add_key_bot')
        ],
        [InlineKeyboardButton(text='➕ Добавить стоп-слово', callback_data='add_stop')]
    ])

def back_to_main() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='⬅️ В меню', callback_data='back_to_main')]
    ])
