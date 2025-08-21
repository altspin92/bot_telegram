from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import os
import json
from datetime import datetime
import subprocess
import shutil

# === PATHS ===
DATA_FILE = "../posts.json"
INPUT_DIR = "../input"
REPO_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_DIR = "/var/www/botdemo.emanuelebeccaria.it"

# === CREA CARTELLE SE NON ESISTONO ===
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(WEB_DIR, exist_ok=True)

# === FUNZIONI BOT ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ciao! Inviami foto, video o testi per contribuire alla memoria.")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    timestamp = datetime.utcnow().isoformat()
    entry = {
        "type": "text",
        "content": text,
        "timestamp": timestamp
    }
    save_entry(entry)
    update_frontend()
    await update.message.reply_text("Testo ricevuto e salvato.")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]
    file = await photo.get_file()
    filename = f"{datetime.utcnow().timestamp()}_photo.jpg"
    filepath = os.path.join(INPUT_DIR, filename)
    await file.download_to_drive(filepath)
    entry = {
        "type": "photo",
        "file": filename,
        "timestamp": datetime.utcnow().isoformat()
    }
    save_entry(entry)
    update_frontend()
    await update.message.reply_text("Foto ricevuta e salvata.")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    video = update.message.video
    file = await video.get_file()
    filename = f"{datetime.utcnow().timestamp()}_video.mp4"
    filepath = os.path.join(INPUT_DIR, filename)
    await file.download_to_drive(filepath)
    entry = {
        "type": "video",
        "file": filename,
        "timestamp": datetime.utcnow().isoformat()
    }
    save_entry(entry)
    update_frontend()
    await update.message.reply_text("Video ricevuto e salvato.")

# === SALVATAGGIO E PUBBLICAZIONE ===
def save_entry(entry):
    with open(DATA_FILE, "r+", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = []
        data.append(entry)
        f.seek(0)
        json.dump(data, f, indent=4)
        f.truncate()

def update_frontend():
    try:
        # Copia il JSON
        shutil.copy(DATA_FILE, os.path.join(WEB_DIR, "posts.json"))
        # Copia tutti i media
        for filename in os.listdir(INPUT_DIR):
            src = os.path.join(INPUT_DIR, filename)
            dst = os.path.join(WEB_DIR, filename)
            shutil.copy(src, dst)
        print("✅ Frontend aggiornato.")
    except Exception as e:
        print("❌ Errore durante l'aggiornamento del frontend:", e)

# === AVVIO ===
if __name__ == "__main__":
    TOKEN = "INSERIRE TOKEN TELEGRAM"

    if not TOKEN:
        print("Errore: token mancante")
        exit(1)

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.VIDEO, handle_video))

    print("📡 Bot avviato e in ascolto...")
    app.run_polling()
