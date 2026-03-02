import asyncio
import json
import logging
import os
import re
import urllib.error
import urllib.request
from typing import Final

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("flowmatch_bot")

BOT_USERNAME: Final[str] = "@flowmatch_tw_bot"
BIND_CODE_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9_-]{4,64}$")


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


def build_welcome_message(update: Update) -> str:
    chat = update.effective_chat
    user = update.effective_user
    chat_id = str(chat.id) if chat is not None else "N/A"
    user_id = str(user.id) if user is not None else "N/A"

    return (
        "【中文】\n"
        "歡迎使用 Flowmatch Bot。\n"
        f"你的 Chat ID：{chat_id}\n"
        f"你的 User ID：{user_id}\n"
        "摘要：\n"
        "1. 查詢 Chat ID\n"
        "2. 透過 /bind <code> 綁定 Flowmatch 帳號\n"
        "簡單教學：\n"
        "1) 輸入 /chatid 取得 Chat ID\n"
        "2) 在 Flowmatch 取得綁定碼 code\n"
        "3) 輸入 /bind <code> 完成綁定\n"
        "\n"
        "[English]\n"
        "Welcome to Flowmatch Bot.\n"
        f"Your Chat ID: {chat_id}\n"
        f"Your User ID: {user_id}\n"
        "Summary:\n"
        "1. Query your Chat ID\n"
        "2. Bind your Flowmatch account via /bind <code>\n"
        "Quick guide:\n"
        "1) Use /chatid to get your Chat ID\n"
        "2) Get your bind code from Flowmatch\n"
        "3) Send /bind <code> to complete binding\n"
        "\n"
        "【日本語】\n"
        "Flowmatch Bot へようこそ。\n"
        f"あなたの Chat ID: {chat_id}\n"
        f"あなたの User ID: {user_id}\n"
        "概要:\n"
        "1. Chat ID を確認\n"
        "2. /bind <code> で Flowmatch アカウント連携\n"
        "簡単な使い方:\n"
        "1) /chatid で Chat ID を取得\n"
        "2) Flowmatch で連携コードを取得\n"
        "3) /bind <code> を送信して連携完了"
    )


def extract_api_message(body_text: str) -> str:
    try:
        payload = json.loads(body_text)
    except json.JSONDecodeError:
        return body_text.strip()[:300]

    if isinstance(payload, dict):
        for key in ("message", "error", "detail"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()[:300]

    return body_text.strip()[:300]


def post_bind_request(
    bind_url: str,
    bind_token: str,
    code: str,
    chat_id: str,
    user_id: str,
    username: str | None,
) -> tuple[int, str]:
    request_body = json.dumps(
        {
            "code": code,
            "telegramChatId": chat_id,
            "telegramUserId": user_id,
            "telegramUsername": username,
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        bind_url,
        data=request_body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    if bind_token:
        request.add_header("Authorization", f"Bearer {bind_token}")

    with urllib.request.urlopen(request, timeout=12) as response:
        status = response.getcode()
        body = response.read().decode("utf-8", errors="replace")
    return status, body


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    await update.message.reply_text(build_welcome_message(update))


async def chatid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    await update.message.reply_text(build_chat_id_message(update))


async def bind(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return

    chat = update.effective_chat
    user = update.effective_user
    if chat is None or user is None:
        await update.message.reply_text("Unable to detect your Telegram account context.")
        return

    if not context.args:
        await update.message.reply_text(
            "Usage:\n"
            "/bind <code>\n\n"
            "Example: /bind ABCD1234"
        )
        return

    code = context.args[0].strip()
    if not BIND_CODE_PATTERN.fullmatch(code):
        await update.message.reply_text(
            "Invalid code format. Please check your bind code and try again."
        )
        return

    bind_url = os.getenv("FLOWMATCH_BIND_API_URL", "").strip()
    bind_token = os.getenv("FLOWMATCH_BIND_API_TOKEN", "").strip()

    if not bind_url:
        await update.message.reply_text(
            "Binding API is not configured yet.\n"
            "Please contact Flowmatch support, or use /chatid and paste the Chat ID manually."
        )
        return

    await update.message.reply_text("Binding in progress...")

    try:
        status, body = await asyncio.to_thread(
            post_bind_request,
            bind_url,
            bind_token,
            code,
            str(chat.id),
            str(user.id),
            user.username,
        )
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        api_message = extract_api_message(error_body)
        await update.message.reply_text(
            f"Bind failed ({exc.code}). {api_message or 'Please verify code and try again.'}"
        )
        return
    except urllib.error.URLError:
        await update.message.reply_text("Bind failed: cannot reach Flowmatch API. Please try again later.")
        return
    except Exception:
        logger.exception("Unexpected bind error")
        await update.message.reply_text("Bind failed due to an unexpected error. Please try again later.")
        return

    if 200 <= status < 300:
        api_message = extract_api_message(body)
        await update.message.reply_text(
            "Bind completed successfully.\n"
            f"Chat ID: {chat.id}\n"
            f"Result: {api_message or 'Success'}"
        )
        return

    api_message = extract_api_message(body)
    await update.message.reply_text(
        f"Bind failed ({status}). {api_message or 'Please verify code and try again.'}"
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    await update.message.reply_text(
        "Available commands:\n"
        "/start - Multilingual welcome + summary + quick guide\n"
        "/chatid - Show your Chat ID\n"
        "/bind <code> - Bind your Flowmatch account\n"
        "/help - Show command list"
    )


async def fallback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message is None:
        return

    await update.message.reply_text("Please use /chatid or /bind <code>.")


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Missing TELEGRAM_BOT_TOKEN environment variable")

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("chatid", chatid))
    application.add_handler(CommandHandler("bind", bind))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback))

    logger.info("Starting %s in long polling mode", BOT_USERNAME)
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
