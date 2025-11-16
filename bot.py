import os
import replicate
from telegram import Update, LabeledPrice, InputFile
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
    PreCheckoutQueryHandler
)

# === ENVIRONMENT VARIABLES ===
BOT_TOKEN = os.getenv("BOT_TOKEN")             # Telegram Bot Token
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")   # Replicate API Token

# Replicate initialisieren
replicate.Client(api_token=REPLICATE_API_TOKEN)

# === START ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Willkommen beim KI Fashion Bot!\n\n"
        "✨ Lade ein Foto hoch, und ich kann Kleidung ändern, Farben anpassen, Outfits austauschen.\n"
        "💫 Nutze /buy um mir Sterne (XTR) zu schicken und KI-Bearbeitungen freizuschalten."
    )

# === BEZAHLUNG — INVOICE SENDEN ===
async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    title = "KI Fashion Credits"
    description = "Freischaltung für Bildbearbeitung"
    payload = "fashion_payment"
    provider_token = ""       # Telegram-Stars => bleibt leer
    currency = "XTR"          # Telegram Sterne
    prices = [LabeledPrice("Fashion-KI", 150)]  # 150 Stars

    await update.message.reply_invoice(
        title=title,
        description=description,
        payload=payload,
        provider_token=provider_token,
        currency=currency,
        prices=prices
    )

# === PAYCHECK ===
async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)

async def successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎉 Danke für deine Zahlung! Du hast jetzt Zugang zur KI-Bildbearbeitung.\n\n"
        "➡ Lade ein Foto hoch und schreibe dazu, was geändert werden soll."
    )

# === BILDBEARBEITUNG ===
async def image_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user

    await update.message.reply_text("🧠 KI bearbeitet dein Bild… einen Moment bitte.")

    photo_file = await update.message.photo[-1].get_file()
    file_path = f"{user.id}_input.jpg"
    await photo_file.download_to_drive(file_path)

    prompt = update.message.caption if update.message.caption else "change clothes"

    try:
        output = replicate.run(
            "zsxkib/stable-diffusion-xl-base:latest",
            input={
                "image": open(file_path, "rb"),
                "prompt": prompt,
                "num_inference_steps": 50
            }
        )

        image_url = output[0]

        await update.message.reply_photo(image_url, caption="✨ Fertig! Hier ist deine KI-Version.")

    except Exception as e:
        await update.message.reply_text(f"❌ Fehler bei der Bildbearbeitung: {e}")

# === HAUPT-PROGRAMM ===
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("buy", buy))

    app.add_handler(PreCheckoutQueryHandler(precheckout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))

    app.add_handler(MessageHandler(filters.PHOTO, image_received))

    print("Bot läuft…")
    app.run_polling()

if __name__ == "__main__":
    main()
