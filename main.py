import logging
from urllib.parse import quote
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- НАСТРОЙКИ ---
TELEGRAM_TOKEN = "8859164223:AAFz42Bmardth6PinmJG4dp3_Nuvb2E38q8"

# 🚫 СТОП-ЛИСТ: слова, которые запрещено использовать в промпте.
# Редактируй этот список под свои правила. Регистр не важен.
FORBIDDEN_WORDS = [
    "насилие",
    "кровь",
    "оружие",
    "политика",
    "18+",
    "порно",
    "наркотики",
    "война",
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот для генерации картинок.\n"
        "Напиши: /img кот в космосе\n\n"
        "⚠️ Некоторые темы запрещены — бот откажет, если увидит их в запросе."
    )

async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)

    if not prompt:
        await update.message.reply_text(
            "Пожалуйста, напиши описание картинки после команды.\n"
            "Пример: /img закат на море"
        )
        return

    # 🔍 Проверка на запрещённые слова (без учёта регистра)
    prompt_lower = prompt.lower()
    found = [word for word in FORBIDDEN_WORDS if word.lower() in prompt_lower]

    if found:
        await update.message.reply_text(
            f"🚫 Запрос отклонён. Запрещённые темы: {', '.join(found)}.\n"
            "Пожалуйста, переформулируй запрос."
        )
        return

    status_message = await update.message.reply_text("🎨 Генерирую изображение, подожди...")

    try:
        encoded_prompt = quote(prompt)
        image_url = (
            f"https://image.pollinations.ai/prompt/{encoded_prompt}"
            f"?width=1024&height=1024&nologo=true&private=true"
        )

        await update.message.reply_photo(
            photo=image_url,
            caption=f"🖼 Запрос: {prompt}"
        )
        await status_message.delete()

    except Exception as e:
        logging.error(f"Ошибка при генерации: {e}")
        await status_message.edit_text(
            "😔 Не удалось сгенерировать картинку. Попробуй ещё раз или измени запрос."
        )

def main():
    application = (
        Application.builder()
        .token(TELEGRAM_TOKEN)
        .connect_timeout(30)
        .read_timeout(30)
        .build()
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("img", generate_image))

    print("Бот запущен...")
    application.run_polling()

if __name__ == '__main__':
    main()
