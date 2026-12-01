"""
SpendStory Telegram bot — send a statement PDF, get the dashboard summary
back as a chat message. Zero install for the user: no app, no browser tab,
just Telegram.

Requires a bot token from @BotFather (env TELEGRAM_BOT_TOKEN). Not
live-tested in this session — no token was available — but every piece
that doesn't require a live token (formatting, the SpendStory API client)
is unit-tested, and the client was smoke-tested against the real deployed
SpendStory API.
"""
from __future__ import annotations

import logging
import os

from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, CommandHandler, filters

from .client import analyse
from .formatting import format_summary, format_error, needs_password

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("spendstory-bot")

# In-memory only, per chat — holds a pending PDF while we wait for its
# password. Cleared immediately after use or on /cancel. Never written to disk.
_pending_pdfs: dict[int, bytes] = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "👋 Send me a bank statement PDF and I'll analyse it — spending, "
        "categories, unusual payments. Nothing is stored; it's the same "
        "privacy-first engine as spendpattern-616665622891.asia-south1.run.app."
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    _pending_pdfs.pop(update.effective_chat.id, None)
    await update.message.reply_text("Cancelled.")


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    doc = update.message.document
    if not doc or not (doc.file_name or "").lower().endswith(".pdf"):
        await update.message.reply_text("Please send a PDF file — your bank statement.")
        return

    await update.message.reply_text("📖 Reading your statement…")
    file = await context.bot.get_file(doc.file_id)
    pdf_bytes = bytes(await file.download_as_bytearray())

    await _analyse_and_reply(update, pdf_bytes, password="")


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Any plain text after a PDF was sent is treated as its password."""
    chat_id = update.effective_chat.id
    pdf_bytes = _pending_pdfs.get(chat_id)
    if not pdf_bytes:
        await update.message.reply_text("Send me a bank statement PDF to get started.")
        return
    password = update.message.text.strip()
    await _analyse_and_reply(update, pdf_bytes, password=password)


async def _analyse_and_reply(update: Update, pdf_bytes: bytes, password: str) -> None:
    chat_id = update.effective_chat.id
    ok, data = await analyse(pdf_bytes, password)

    if ok:
        _pending_pdfs.pop(chat_id, None)
        await update.message.reply_markdown(format_summary(data))
        return

    detail = data.get("detail", "Something went wrong.")
    if needs_password(detail):
        _pending_pdfs[chat_id] = pdf_bytes  # keep only while we wait for the password
        await update.message.reply_text(f"🔒 {detail}\nReply with the PDF's password.")
    else:
        _pending_pdfs.pop(chat_id, None)
        await update.message.reply_text(format_error(detail))


def build_app() -> Application:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(MessageHandler(filters.Document.PDF, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    return app


def main() -> None:
    build_app().run_polling()


if __name__ == "__main__":
    main()
