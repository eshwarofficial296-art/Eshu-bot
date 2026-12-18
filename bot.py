import os, random, threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Eshu Bot Running")
    def log_message(self, *a): pass

def web():
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()

JOBS = [
 {"cat":"editing","title":"Video Editing Remote Job","salary":"Rs.25,000 - 40,000/month","skills":"Premiere Pro / CapCut, Reels editing","link":"https://weworkremotely.com","work":"Roju 2-3 reels edit cheyali, intlo nunchi work"},
 {"cat":"ai","title":"AI Video Creator Job","salary":"Rs.20,000 - 35,000/month","skills":"ChatGPT, AI video tools","link":"https://remoteok.com","work":"AI tho short videos create cheyali"},
 {"cat":"editing","title":"Thumbnail Designer Job","salary":"Rs.500 - 1000 per thumbnail","skills":"Photoshop / Canva","link":"https://remotive.com","work":"YouTube channels ki thumbnails design cheyali"},
 {"cat":"ai","title":"AI Content Writer Job","salary":"Rs.15,000 - 30,000/month","skills":"Telgish/English, ChatGPT","link":"https://weworkremotely.com","work":"Scripts, captions rayali"},
]

def job_text(j):
    return f"🔥 {j['title']}\n\nMama, ee job chala manchidi, intlo nunchi cheyochu.\n\n💰 Salary: {j['salary']}\n🛠 Skills kavali: {j['skills']}\n📌 Work enti ante: {j['work']}\n🔗 Apply link: {j['link']}\n\n🎬 YouTube video lo ela cheppali ante:\nFriends, ee job ki laptop unte chalu, experience lekapoyina try cheyochu. Link description lo isthunna, direct ga apply cheyandi.\n\nInka details kavala? 'apply ela cheyali' ani type chey mama."

def menu():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔥 Today's Jobs", callback_data="today")],[InlineKeyboardButton("🎬 Video Editing Jobs", callback_data="editing"), InlineKeyboardButton("🤖 AI Jobs", callback_data="ai")]])

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi mama, nenu Eshu Bot 😎\nRoju morning 7 AM ki kottha job pampistha.\nEppudaina /jobs ani kottu, nenu ventane jobs istha.", reply_markup=menu())

async def send_jobs(update, cat=None):
    jobs = [j for j in JOBS if not cat or j["cat"]==cat] or JOBS
    msg = update.message or update.callback_query.message
    await msg.reply_text(job_text(random.choice(jobs)), reply_markup=menu())

async def jobs_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await send_jobs(update)

async def button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    await send_jobs(update, None if q.data=="today" else q.data)

async def text_reply(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if "apply" in update.message.text.lower():
        await update.message.reply_text("Apply cheyadam easy mama:\n1. Link open chey\n2. Apply button nokku\n3. Nee peru, email, nee pani sample pampu\n4. Vallu reply isthe interview untundi.\n\nVideo lo kuda ide step by step cheppu.", reply_markup=menu())
    else:
        await send_jobs(update)

if __name__ == "__main__":
    threading.Thread(target=web, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jobs", jobs_cmd))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_reply))
    print("Eshu Bot start aindi...")
    app.run_polling()
