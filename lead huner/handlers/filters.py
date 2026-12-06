from aiogram import Router, F, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from keyboards import main_menu, back_to_main
from database import get_keywords, get_stopwords, add_keyword, add_stopword
from config import load_botconfig

router = Router()
admin_id = load_botconfig().admin_id

class FilterStates(StatesGroup):
    waiting_key_site = State()
    waiting_key_bot = State()
    waiting_stopword = State()

# Фильтр доступа: управлять ботом можешь только ты
@router.message(CommandStart(), F.from_user.id == admin_id)
async def start_function(message: types.Message, state: FSMContext):
    await state.clear()
    text = (
        "🎯 **Панель управления Lead Hunter**\n\n"
        "Юзербот в реальном времени мониторит твои чаты и ищет клиентов на **разработку сайтов** и **Telegram-ботов**.\n\n"
        "Используй меню ниже для настройки фильтров:"
    )
    await message.answer(text, parse_mode="Markdown", reply_markup=main_menu())

@router.callback_query(F.data == "back_to_main")
async def back_handler(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("🎯 **Главное меню**", parse_mode="Markdown", reply_markup=main_menu())

@router.callback_query(F.data == "list_keywords")
async def show_keywords(callback: types.CallbackQuery):
    keys = get_keywords()
    sites = [w for w, c in keys if c == "Сайт"]
    bots = [w for w, c in keys if c == "Бот"]
    
    text = (
        f"🌐 **Ключи (Сайты):**\n`{', '.join(sites)}`\n\n"
        f"🤖 **Ключи (Боты):**\n`{', '.join(bots)}`"
    )
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=back_to_main())

@router.callback_query(F.data == "list_stopwords")
async def show_stopwords(callback: types.CallbackQuery):
    stops = get_stopwords()
    text = f"🚫 **Активные стоп-слова (игнорируем):**\n`{', '.join(stops)}`"
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=back_to_main())

# --- Добавление новых слов ---
@router.callback_query(F.data.in_({"add_key_site", "add_key_bot", "add_stop"}))
async def ask_new_word(callback: types.CallbackQuery, state: FSMContext):
    if callback.data == "add_key_site":
        await state.set_state(FilterStates.waiting_key_site)
        prompt = "✍️ Введи ключевую фразу для поиска клиентов на **САЙТ** (например: *ищу верстальщика*):"
    elif callback.data == "add_key_bot":
        await state.set_state(FilterStates.waiting_key_bot)
        prompt = "✍️ Введи ключевую фразу для поиска клиентов на **БОТА** (например: *нужен бот на aiogram*):"
    else:
        await state.set_state(FilterStates.waiting_stopword)
        prompt = "✍️ Введи **стоп-слово**, при наличии которого сообщение будет игнорироваться:"

    await callback.message.edit_text(prompt, parse_mode="Markdown", reply_markup=back_to_main())

@router.message(FilterStates.waiting_key_site)
async def save_key_site(message: types.Message, state: FSMContext):
    add_keyword(message.text, "Сайт")
    await state.clear()
    await message.answer(f"✅ Фраза `{message.text.lower()}` добавлена в категорию **Сайт**!", parse_mode="Markdown", reply_markup=main_menu())

@router.message(FilterStates.waiting_key_bot)
async def save_key_bot(message: types.Message, state: FSMContext):
    add_keyword(message.text, "Бот")
    await state.clear()
    await message.answer(f"✅ Фраза `{message.text.lower()}` добавлена в категорию **Бот**!", parse_mode="Markdown", reply_markup=main_menu())

@router.message(FilterStates.waiting_stopword)
async def save_stopword(message: types.Message, state: FSMContext):
    add_stopword(message.text)
    await state.clear()
    await message.answer(f"✅ Стоп-слово `{message.text.lower()}` добавлено!", parse_mode="Markdown", reply_markup=main_menu())

def register_start_handlers(dp: Dispatcher):
    dp.include_router(router)
