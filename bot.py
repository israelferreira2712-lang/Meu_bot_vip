
import os
from telegram import Update, LabeledPrice
from telegram.ext import (
    Application,
    CommandHandler,
    PreCheckoutQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.environ["BOT_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
RENDER_URL = os.environ["RENDER_EXTERNAL_URL"]
WEBHOOK_PATH = "telegram"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bem-vindo ao Grupo VIP!\n\n"
        "Use /comprar para adquirir seu acesso."
    )

async def comprar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_invoice(
        chat_id=update.effective_chat.id,
        title="Acesso permanente VIP",
        description="Pagamento único para entrar no grupo VIP.",
        payload="acesso_vip",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice("Acesso VIP", 500)],
    )

async def pre_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)

async def pagamento_confirmado(update: Update, context: ContextTypes.DEFAULT_TYPE):
    payment = update.message.successful_payment

    if payment.invoice_payload != "acesso_vip":
        return

    invite = await context.bot.create_chat_invite_link(
        chat_id=GROUP_ID,
        member_limit=1,
        name="Acesso VIP pago",
    )

    await update.message.reply_text(
        "Pagamento confirmado! ⭐\n\n"
        "Seu acesso ao grupo VIP está liberado:\n"
        f"{invite.invite_link}"
    )

async def preco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("O acesso custa 500 Telegram Stars.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("comprar", comprar))
    app.add_handler(CommandHandler("preco", preco))
    app.add_handler(PreCheckoutQueryHandler(pre_checkout))
    app.add_handler(MessageHandler(
        filters.SUCCESSFUL_PAYMENT, pagamento_confirmado
    ))

    app.run_webhook(
        listen="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        url_path=WEBHOOK_PATH,
        webhook_url=f"{RENDER_URL}/{WEBHOOK_PATH}",
        secret_token=WEBHOOK_SECRET,
        allowed_updates=Update.ALL_TYPES,
    )


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
