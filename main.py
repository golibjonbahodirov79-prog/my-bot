from typing import Final 
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
import yt_dlp
import os

TOKEN: Final = '8383059015:AAHGANUni9b590ILcb3Ckuh1wL0_Ya0-Tgw'
BOT_USERNAME: Final = '@Efound_bot'


#Commands
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text('Salom! Men sizga xizmat korsatuvchi botman. Bugun qanday yordam bera olaman?')
    
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text('Mavjud buyruqlar:\n/start - Botni ishga tushurish\n/help - Yordam buyruqlari\n/download - Video yuklab olish')

async def download_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text('Iltimos, siz yuklab olmoqchi bo‘lgan videoni linkini yuboring.')
    
#Responses
def handle_response(text: str) -> str:
    processed: str = text.lower()
    if 'salom'in processed:
        return 'Salom! Qanday yordam bera olaman?'
    
    if 'qandaysan' in processed:
        return "Menda hammasi yaxshi. Sizdachi?"
    
    if 'nimalar qila olasan' in processed:
        return "Men yuborgan linkingizni videosini yuklab bera olaman."
    
    return "Kechirasiz, Men tushunmadim. Qaytib takrorlay olasizmi?"

#Handle normal messages
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id: int = update.message.chat.id
    message_type: str = update.message.chat.type
    text: str = update.message.text
    
    print(f'User ({update.message.chat.id}) in {message_type} sent: {text}')
    if text.startswith("http"):  # agar link bo'lsa
        await update.message.reply_text("⏳ Video yuklanmoqda, biroz kuting...")

        try:
            filename = f"video_{chat_id}.mp4"

            ydl_opts = {
                "outtmpl": filename,
                "format": "mp4",
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([text])

            filesize = os.path.getsize(filename)

            with open(filename, "rb") as video:
                if filesize <= 50 * 1024 * 1024:
                    await update.message.reply_video(video)
                else:
                    await update.message.reply_document(video)

            os.remove(filename)

        except Exception as e:
            await update.message.reply_text(f"⚠️ Xatolik yuz berdi: {e}")

    else:  # oddiy matn bo‘lsa
        response: str = handle_response(text)
        await update.message.reply_text(response)
#Error handler
        async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
            print(f'Xatolik yuz berdi: {context.error}')
            if isinstance(update, Update) and update.message:
                await update.message.reply_text('⚠️ Xatolik yuz berdi. Iltimos, qaytadan urinib ko‘ring.')
# Main
if __name__ == '__main__':
    print("🚀 Bot ishga tushmoqda...")
    app = ApplicationBuilder().token(TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("download", download_command))

    # Messages
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run bot
    print("🤖 Polling...")
    app.run_polling(poll_interval=2)
    