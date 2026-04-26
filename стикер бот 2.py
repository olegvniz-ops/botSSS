import io
import logging
from telegram import Update, InputSticker
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from PIL import Image
async def process_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    pack_name = f"u{user_id}_by_{BOT_USERNAME}" # Имя должно начинаться с буквы
    pack_title = f"Pack for {update.effective_user.first_name}"

    # 1. Скачиваем фото
    photo_file = await update.message.photo[-1].get_file()
    out_buffer = io.BytesIO()
    await photo_file.download_to_memory(out_buffer) # Новый метод для v20+
    out_buffer.seek(0)
    
    # 2. Обработка изображения (подгоняем под 512px)
    img = Image.open(out_buffer)
    img.thumbnail((512, 512), Image.Resampling.LANCZOS)
    
    final_buffer = io.BytesIO()
    img.save(final_buffer, format='PNG')
    final_buffer.seek(0)

    try:
        # 3. Добавляем в пак
        await context.bot.add_sticker_to_set(
            user_id=user_id,
            name=pack_name,
            sticker=InputSticker(sticker=final_buffer, emoji_list=["⭐"])
        )
        await update.message.reply_text(f"Добавлено! t.me/addstickers/{pack_name}")

    except Exception as e:
        if "Stickerset_invalid" in str(e):
            final_buffer.seek(0)
            await context.bot.create_new_sticker_set(
                user_id=user_id,
                name=pack_name,
                title=pack_title,
                stickers=[InputSticker(sticker=final_buffer, emoji_list=["⭐"])],
                sticker_format="static"
            )
            await update.message.reply_text(f"Создан новый пак! t.me/addstickers/{pack_name}")
        else:
            logging.error(f"Error: {e}")
            await update.message.reply_text(f"Ошибка: {e}")
