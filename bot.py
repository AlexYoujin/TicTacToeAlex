import logging
import os
from dotenv import load_dotenv

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

from game_logic import GameManager

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
logging.basicConfig(level=logging.INFO)

games = GameManager()  # менеджер игр

# --- команда /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало игры: убираем старую клавиатуру и показываем кнопку 'Играть'"""
    # убрать ReplyKeyboard, если была
    await update.message.reply_text(
        "Добро пожаловать! Начнём игру Крестики-нолики.",
        reply_markup=ReplyKeyboardRemove()
    )

    # показать кнопку 'Играть' через InlineKeyboard
    keyboard = [[InlineKeyboardButton("Играть 🎮", callback_data="start_game")]]
    await update.message.reply_text(
        "Нажмите 'Играть', чтобы начать игру:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# --- обработка нажатий кнопок ---
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    # кнопка 'Играть'
    if query.data == "start_game":
        games.start_game(user_id)
        await query.edit_message_text(
            "Выберите клетку:",
            reply_markup=render_keyboard(user_id)
        )
        return

    # если нажата клетка 3x3
    if not games.has_game(user_id):
        await query.edit_message_text("Игра не запущена. Напишите /start")
        return

    response = games.process_move(user_id, query.data)

    # если игра закончилась, убираем клавиатуру
    if games.has_game(user_id):
        await query.edit_message_text(
            response,
            reply_markup=render_keyboard(user_id)
        )
    else:
        await query.edit_message_text(response)

# --- отрисовка InlineKeyboard 3x3 ---
def render_keyboard(user_id):
    board = games.games[user_id]
    buttons = []
    rows = ['1','2','3']
    cols = ['A','B','C']
    for r in range(3):
        row_buttons = []
        for c in range(3):
            cell = board[r][c]
            text = cell if cell != '.' else f"{cols[c]}{rows[r]}"
            row_buttons.append(InlineKeyboardButton(text, callback_data=f"{cols[c]}{rows[r]}"))
        buttons.append(row_buttons)
    return InlineKeyboardMarkup(buttons)

# --- запуск ---
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()

if __name__ == "__main__":
    main()
