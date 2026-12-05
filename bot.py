import os
import logging
import asyncio
import re
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import httpx

# Настройки
TELEGRAM_TOKEN = "9020240771:AAG_6-MegbSagP_bopQgsLAAGcz0nJ8qYaQ"
MODEL = "kilo-auto/free"
API_URL = "https://ai-gateway.kilo.ai/api/v1/chat/completions"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

user_histories: dict[int, list[dict]] = {}

def escape_markdown_v2(text: str) -> str:
    """Экранирует спецсимволы MarkdownV2."""
    reserved = r'\_*[]()~`>#+-=|{}.!'
    for char in reserved:
        text = text.replace(char, '\\' + char)
    return text

def format_code_blocks(text: str) -> str:
    """Заменяет ```code``` на Telegram code blocks."""
    def replace_code(match):
        lang = match.group(1) or ''
        code = match.group(2)
        if lang:
            return f"```{lang}\n{code}```"
        return f"```\n{code}```"
    
    text = re.sub(r'```(\w*)\n(.*?)```', replace_code, text, flags=re.DOTALL)
    return text

async def call_ai(user_id: int, message: str) -> str:
    if user_id not in user_histories:
        user_histories[user_id] = [
            {"role": "system", "content": "Ты полезный ИИ-ассистент. Отвечай кратко и по делу. Код оборачивай в ```language ... ```"}
        ]
    
    user_histories[user_id].append({"role": "user", "content": message})
    
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": MODEL,
        "messages": user_histories[user_id][-10:],
        "max_tokens": 1024
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        logger.debug(f"Sending request: {payload}")
        resp = await client.post(API_URL, json=payload, headers=headers)
        logger.debug(f"API status: {resp.status_code}")
        logger.debug(f"API response: {resp.text}")
        resp.raise_for_status()
        data = resp.json()
    
    assistant_message = data["choices"][0]["message"]["content"]
    logger.debug(f"Assistant message: {assistant_message}")
    
    user_histories[user_id].append({"role": "assistant", "content": assistant_message})
    
    if len(user_histories[user_id]) > 20:
        user_histories[user_id] = user_histories[user_id][-20:]
    
    return assistant_message

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я ИИ-бот на базе kilo-auto/free.\n"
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
        formatted = format_code_blocks(response)
        await update.message.reply_text(formatted, parse_mode="MarkdownV2")
    except Exception as e:
        logger.error(f"Ошибка: {e}", exc_info=True)
        await update.message.reply_text("Произошла ошибка. Попробуйте позже.")

async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in user_histories:
        del user_histories[user_id]
    await update.message.reply_text("История диалога очищена.")

async def run_bot():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear_history))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Бот запущен...")
    await app.initialize()
    await app.start()
    await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    
    while True:
        await asyncio.sleep(1)

def main():
    asyncio.run(run_bot())

if __name__ == "__main__":
    main()
