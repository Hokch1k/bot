# Telegram AI Bot

Бот на базе Nemotron 3.5 Super VL через OpenRouter API.

## Локальный запуск

1. Установи зависимости:
```bash
pip install -r requirements.txt
```

2. Задай переменные окружения:
```bash
export OPENROUTER_API_KEY="your-key"
export TELEGRAM_TOKEN="9020240771:AAG_6-MegbSagP_bopQgsLAAGcz0nJ8qYaQ"
```

3. Запусти:
```bash
python bot.py
```

## Деплой на Render

1. Зарегистрируйся на https://render.com
2. Создай новый Web Service
3. Подключи репозиторий с этим кодом
4. В настройках укажи:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python bot.py`
   - Environment Variables: `OPENROUTER_API_KEY`, `TELEGRAM_TOKEN`

## Деплой на Railway

1. Установи CLI: `npm i -g @railway/cli`
2. Залогинься: `railway login`
3. В папке проекта: `railway up`
4. Добавь переменные окружения в dashboard Railway

## Команды бота

- `/start` — приветствие
- `/clear` — очистить историю диалога
- Любое текстовое сообщение — ответ от ИИ

## Модель

Nemotron 3.5 Super VL (бесплатная версия на OpenRouter)
