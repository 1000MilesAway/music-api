import logging
from html import escape
from uuid import uuid4
import requests

from telegram import InlineQueryResultArticle, InputTextMessageContent, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes, InlineQueryHandler, filters, MessageHandler


# Настройка логгирования
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Конфигурация бота
TOKEN = '***REMOVED***'
API_URL = 'http://127.0.0.1:8000'
HTTPS_LINK_REGEX = r'https?://\S+'

TEXT = {
    "yandex": "Ссылка на яндекс музыку",
    "spotify": "Ссылка на Spotify",
    "deezer": "Ссылка на Deezer",
    "youtube": "Ссылка на YouTube Music",
}

def send_to_api(link):
    """Отправляет ссылку в ваш API"""
    try:
        response = requests.post(f"{API_URL}/tracks/find", json={'url': link})
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logger.error(f"Ошибка при отправке в API: {e}")
        return False


async def handle_https_message(update, context):
    """Callback function to handle messages containing HTTPS links."""
    message_text = update.message.text
    urls = send_to_api(message_text)

    print(urls)
    for k, v in urls.items():
        text = f"{TEXT[k]}\n{v}"
        await context.bot.send_message(chat_id=update.effective_chat.id, text=text)



def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    update.message.reply_text("Hi!")


def main() -> None:
    """Run the bot."""
    # Create the Application and pass it your bot's token.
    application = Application.builder().token(TOKEN).build()

    # on different commands - answer in Telegram
    application.add_handler(CommandHandler("start", start))

    # on inline queries - show corresponding inline results
    application.add_handler(MessageHandler(filters.Regex(HTTPS_LINK_REGEX), handle_https_message))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()