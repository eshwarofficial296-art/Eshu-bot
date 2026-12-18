import os, json, re, threading, asyncio
from html import unescape
from urllib.request import urlopen, Request
from urllib.parse import quote
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Eshu bot running")
    def log_message(self, *a):
        pass

def web():
    port = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), H).serve_forever()

def clean(text):
    text = re.sub("<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", unescape(text)).strip()

def fetch_jobs(search):
    url = "https://remotive.com/api/remote-jobs?search=" + quote(search)
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode())
    return data.get("jobs", [])[:8]

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🤖 AI Jobs", callback_data="cat:artificial intelligence")],
        [InlineKeyboardButton("🎬 Video Editing Jobs", callback_data="cat:video editor")],
        [InlineKeyboardButton("🎨 Design Jobs", callback_data="cat:designer")],
        [InlineKeyboardButton("💻 Remote Jobs", callback_data="cat:remote")],
    ])

async def show_jobs(update, context, search):
    msg = update.effective_message
    await msg.reply_text("Mama, ippude real job websites check chesthunna... konchem wait chey ⏳")
    try:
        jobs = await asyncio.to_thread(fetch_jobs, search)
    except Exception:
        await msg.reply_text("Ippudu website nundi jobs ravatledhu mama. Konchem sepu tarvatha malli adugu.", reply_markup=menu())
        return
    if not jobs:
        await msg.reply_text("Ee category lo ippudu kotha jobs levu mama. Vere category try chey.", reply_markup=menu())
        return
    context.user_data["jobs"] = jobs
    buttons = []
    for i, j in enumerate(jobs):
        title = (j.get("title") or "Job")[:45]
        buttons.append([InlineKeyboardButton(f"{i+1}. {title}", callback_data=f"job:{i}")])
    await msg.reply_text("Kotha real jobs vachayi mama 👇\nNuvvu video cheyyali anukunna job nokku, full details Telgish lo explain chestha.", reply_markup=InlineKeyboardMarkup(buttons))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Namaste mama 🙏 Nenu Eshu Bot.\nTiming em ledhu, nuvvu eppudu adigithe appudu kotha real jobs teesukostha.\nCategory nokku, leka 'AI jobs ivvu' ani type chey.", reply_markup=menu())

async def jobs_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ye jobs kavali mama?", reply_markup=menu())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data.startswith("cat:"):
        await show_jobs(update, context, q.data[4:])
        return
    if q.data.startswith("job:"):
        jobs = context.user_data.get("jobs", [])
        i = int(q.data[4:])
        if i >= len(jobs):
            await q.message.reply_text("Mama malli jobs adugu, list refresh chestha.", reply_markup=menu())
            return
        j = jobs[i]
        desc = clean(j.get("description"))[:900]
        text = (
            f"📌 Job: {j.get('title','')}\n"
            f"🏢 Company: {j.get('company_name','')}\n"
            f"🌍 Location: {j.get('candidate_required_location','Remote')}\n"
            f"💰 Salary: {j.get('salary') or 'Website lo ivvaledhu'}\n"
            f"🗓️ Posted: {(j.get('publication_date') or '')[:10]}\n\n"
            f"Mama simple ga cheppalante, ee company ki ee pani chese manishi kavali. "
            f"Kindha details chadivi, nee skills match aithe apply cheyochu. "
            f"Video lo viewers ki salary, location, apply link clear ga cheppu.\n\n"
            f"📝 Full details:\n{desc}\n\n"
            f"🔗 Apply link:\n{j.get('url','')}"
        )
        await q.message.reply_text(text[:4000], reply_markup=menu())

async def text_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    t = (update.message.text or "").lower()
    if "video" in t or "edit" in t:
        await show_jobs(update, context, "video editor")
    elif "ai" in t:
        await show_jobs(update, context, "artificial intelligence")
    elif "design" in t or "thumbnail" in t:
        await show_jobs(update, context, "designer")
    elif "job" in t or "details" in t or "ivvu" in t or "send" in t:
        await update.message.reply_text("Ye jobs kavali mama? Category nokku 👇", reply_markup=menu())
    else:
        await update.message.reply_text("Mama 'AI jobs ivvu' leka 'video editing jobs ivvu' ani adugu, ippude teesukostha.", reply_markup=menu())

def main():
    threading.Thread(target=web, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jobs", jobs_cmd))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_msg))
    print("Eshu bot started")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
