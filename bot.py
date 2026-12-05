import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import httpx

# Настройки
TELEGRAM_TOKEN = "9020240771:AAG_6-MegbSagP_bopQgsLAAGcz0nJ8qYaQ"
MODEL = "Nemotron 3.5 Super VL"
API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.getenv("OPENROUTER_API_KEY", "")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Хранилище контекста диалога по user_id
user_histories: dict[int, list[dict]] = {}

async def call_ai(user_id: int, message: str) -> str:
    if user_id not in user_histories:
        user_histories[user_id] = [
            {"role": "system", "content": "Ты полезный ИИ-ассистент. Отвечай кратко и по делу."}
        ]
    
    user_histories[user_id].append({"role": "user", "content": message})
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/telegram-bot",
        "X-Title": "Telegram Bot"
    }
    
    payload = {
        "model": MODEL,
        "messages": user_histories[user_id][-10:],  # последние 10 сообщений
        "max_tokens": 1024
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(API_URL, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
    
    assistant_message = data["choices"][0]["message"]["content"]
    user_histories[user_id].append({"role": "assistant", "content": assistant_message})
    
    # Ограничиваем историю
    if len(user_histories[user_id]) > 20:
        user_histories[user_id] = user_histories[user_id][-20:]
    
    return assistant_message

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я ИИ-бот на базе Nemotron 3.5 Super VL.\n"
        "Задай мне любой вопрос!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message_text = update.message.text
    
    if not message_text:
        return
    
    await update.message.reply_text("Думаю...")
    
    try:
        response = await call_ai(user_id, message_text)
        await update.message.reply_text(response)
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        await update.message.reply_text("Произошла ошибка. Попробуйте позже.")

async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in user_histories:
        del user_histories[user_id]
    await update.message.reply_text("История диалога очищена.")

def main():
    if not API_KEY:
        logger.error("OPENROUTER_API_KEY не установлен!")
        return
    
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear_history))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
