from aiogram import Dispatcher
from .filters import register_start_handlers

def register_all_handlers(dp: Dispatcher):
    register_start_handlers(dp)
