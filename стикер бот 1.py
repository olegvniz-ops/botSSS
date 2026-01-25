import io
import logging
from telegram import Update, InputSticker
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from PIL import Image

# Настройка логов
logging.basicConfig(level=logging.INFO)

TOKEN = 'ВАШ_ТОКЕН_БОТА'
BOT_USERNAME = 'ВАШ_ЮЗЕРНЕЙМ_БОТА' # Без символа @

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Пришли мне фото, и я добавлю его в твой персональный набора стикеров!")

async def process_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    # Уникальное имя для пака (должно быть уникальным и заканчиваться на _by_botusername)
    pack_name = f"user_{user_id}_pack_by_{BOT_USERNAME}"
    pack_title = f"Pack for {update.effective_user.first_name}"

    # 1. Скачиваем и обрабатываем фото
    photo_file = await update.message.photo[-1].get_file()
    photo_bytes = await photo_file.download_as_bytearray()
    
    img = Image.open(io.BytesIO(photo_bytes))
    img.thumbnail((512, 512), Image.Resampling.LANCZOS)
    
    out_buffer = io.BytesIO()
    img.save(out_buffer, format='PNG')
    out_buffer.seek(0)

    try:
        # 2. Пытаемся добавить стикер в существующий пак
        await context.bot.add_sticker_to_set(
            user_id=user_id,
            name=pack_name,
            sticker=InputSticker(sticker=out_buffer, emoji_list=["⭐"])
        )
        await update.message.reply_text(f"Стикер добавлен! Проверь тут: t.me/addstickers/{pack_name}")

    except Exception as e:
        # 3. Если пака еще нет (ошибка 400), создаем новый
        if "Stickerset_invalid" in str(e) or "Peer_id_invalid" in str(e):
            out_buffer.seek(0)
            await context.bot.create_new_sticker_set(
                user_id=user_id,
                name=pack_name,
                title=pack_title,
                stickers=[InputSticker(sticker=out_buffer, emoji_list=["⭐"])],
                sticker_format="static"
            )
            await update.message.reply_text(f"Создан новый набор! Ссылка: t.me/addstickers/{pack_name}")
        else:
            logging.error(f"Ошибка: {e}")
            await update.message.reply_text("Произошла ошибка при создании стикера.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, process_sticker))
    
    print("Бот запущен...")
    app.run_polling()

if __name__ == '__main__':
    main()