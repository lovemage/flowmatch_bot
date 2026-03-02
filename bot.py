import logging
import os
from typing import Final

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("flowmatch_bot")

BOT_USERNAME: Final[str] = "@flowmatch_tw_bot"


def build_chat_id_message(update: Update) -> str:
    chat = update.effective_chat
    user = update.effective_user

    if chat is None:
        return "Cannot detect chat context."

    lines = [
        f"Your Telegram Chat ID: {chat.id}",
        "Copy this ID into your Flowmatch notification settings.",
    ]

    if user is not None:
        lines.append(f"Your Telegram User ID: {user.id}")

    lines.append(f"Chat type: {chat.type}")
    return "\n".join(lines)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    intro = (
        "Welcome to Flowmatch Telegram helper bot.\n"
        "Use /chatid to query your Chat ID instantly."
    )
    await update.message.reply_text(f"{intro}\n\n{build_chat_id_message(update)}")


async def chatid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    await update.message.reply_text(build_chat_id_message(update))


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    await update.message.reply_text(
        "Available commands:\n"
        "/start - Start bot and get your Chat ID\n"
        "/chatid - Show your Chat ID\n"
        "/help - Show command list"
    )


async def fallback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    await update.message.reply_text("Please use /chatid to get your Chat ID.")


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Missing TELEGRAM_BOT_TOKEN environment variable")

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("chatid", chatid))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback))

    logger.info("Starting Flowmatch bot in long polling mode")
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
