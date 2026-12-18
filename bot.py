import os, re, html, requests
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ["BOT_TOKEN"]
KEYBOARD = ReplyKeyboardMarkup(
    [["🤖 AI Jobs"], ["🎬 Video Editing Jobs"], ["🎨 Design Jobs"], ["🌍 Remote Jobs"]],
    resize_keyboard=True,
)
SEARCH = {
    "🤖 AI Jobs": "artificial intelligence",
    "🎬 Video Editing Jobs": "video editor",
    "🎨 Design Jobs": "designer",
    "🌍 Remote Jobs": "",
}

def clean(text):
    text = re.sub("<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()

def fetch_jobs(search=""):
    url = "https://remotive.com/api/remote-jobs"
    if search:
        url += "?search=" + requests.utils.quote(search)
    data = requests.get(url, timeout=20).json()
    return data.get("jobs", [])[:5]

async def send_jobs(update, context, search=""):
    await update.message.reply_text("Mama okka nimisham, real jobs theesthunna...")
    try:
        jobs = fetch_jobs(search)
    except Exception:
        await update.message.reply_text("Mama jobs ravatledhu, konchem sepu aagi malli try chey.", reply_markup=KEYBOARD)
        return
    if not jobs:
        await update.message.reply_text("Mama ee type lo ippudu jobs levu. Vere button nokku.", reply_markup=KEYBOARD)
        return
    context.user_data["jobs"] = jobs
    lines = ["Mama, ivi latest real remote jobs:\n"]
    for i, j in enumerate(jobs, 1):
        lines.append(f"{i}. {j.get('title')}\n🏢 {j.get('company_name')} | 🌍 {j.get('candidate_required_location')}\n💰 {j.get('salary') or 'Salary cheppaledhu'}\n")
    lines.append("Neeku nachina job number pampu. Example: 1\nAppudu full details Telgish lo explain chestha.")
    await update.message.reply_text("\n".join(lines), reply_markup=KEYBOARD)

def role_explain(job):
    t = (job.get("title") or "").lower()
    if "customer" in t or "support" in t:
        return "Ee pani lo customers ki help cheyali. Vallu call leda chat leda email lo problem cheptharu, nuvvu calm ga vini solution cheppali. English matladatam, computer use cheyatam important."
    if "video" in t or "editor" in t:
        return "Ee pani lo videos edit cheyali. Clips cut cheyatam, captions, music, effects add cheyatam lanti pani untundi. 【entity-Premiere Pro¦canonical_name=Premiere Pro】 leda 【entity-CapCut¦canonical_name=CapCut】 lanti editing skill kavali."
    if "design" in t:
        return "Ee pani lo designs create cheyali. Posters, social media posts, logos lanti vi cheyali. 【entity-Photoshop¦canonical_name=Photoshop】, 【entity-Figma¦canonical_name=Figma】 leda 【entity-Canva¦canonical_name=Canva】 skill unte manchidi."
    if "ai" in t or "data" in t:
        return "Ee pani AI leda data ki sambandhinchindi. Computer lo data check cheyatam, AI answers correct unnaya ledha chudatam lanti pani undochu."
    if "marketing" in t:
        return "Ee pani lo company product ni online lo promote cheyali. Social media, ads, content lanti pani untundi."
    if "developer" in t or "engineer" in t or "software" in t:
        return "Idhi software pani. Coding tho website leda app build cheyali. Programming language telisi undali."
    if "writer" in t or "content" in t:
        return "Ee pani lo content rayali. Articles, scripts, social media captions lanti vi English lo rayali."
    return "Ee job lo company ki kavalsina pani intlo nunchi cheyali. Kindha full details lo vallu em pani, em skills kavalo clear ga rasaru."

async def explain_job(update, context, job):
    context.user_data["last_job"] = job
    desc = clean(job.get("description"))[:2500]
    text = (
        f"📌 Job: {job.get('title')}\n"
        f"🏢 Company: {job.get('company_name')}\n"
        f"🌍 Location: {job.get('candidate_required_location')}\n"
        f"💰 Salary: {job.get('salary') or 'Salary cheppaledhu'}\n"
        f"🗓 Posted: {(job.get('publication_date') or '')[:10]}\n\n"
        f"Mama simple ga cheppalante:\n{role_explain(job)}\n\n"
        f"📝 Full details:\n{desc}\n\n"
        f"🔗 Apply link:\n{job.get('url')}\n\n"
        "Doubt unte adugu mama. Example: em work cheyali, salary entha, ela apply cheyali"
    )
    await update.message.reply_text(text[:4000], reply_markup=KEYBOARD)

async def answer_doubt(update, context, msg):
    job = context.user_data.get("last_job")
    if not job:
        await update.message.reply_text("Mama mundu oka job select chey. Number pampu, taruvatha doubt adugu, explain chestha.", reply_markup=KEYBOARD)
        return
    if any(w in msg for w in ["salary", "dabbu", "money", "pay"]):
        ans = f"Mama ee job salary: {job.get('salary') or 'company salary cheppaledhu'}.\nLocation: {job.get('candidate_required_location')}. Location match aithe ne apply chey, ledhante time waste avuthundi."
    elif any(w in msg for w in ["apply", "ela cheyali", "link"]):
        ans = f"Mama apply cheyadaniki ee link open chey:\n{job.get('url')}\n\nAkada Apply button untundi. Nee peru, email, resume pettalsi vasthundi. Evaraina dabbulu adigithe apply cheyaku, adhi fake ayye chance undi."
    elif any(w in msg for w in ["evaru", "eligible", "nenu cheyocha", "india"]):
        ans = f"Mama ee job location: {job.get('candidate_required_location')}.\nAkada India leda Worldwide ani unte manam apply cheyochu. USA matrame ani unte, India nunchi apply chesina select ayye chance takkuva."
    elif any(w in msg for w in ["skill", "em teliyali", "experience"]):
        ans = "Mama skills gurinchi full details lo rasaru. Simple ga cheppalante:\n" + role_explain(job)
    else:
        ans = (
            f"Mama ee job gurinchi simple ga:\n\n"
            f"📌 {job.get('title')} - {job.get('company_name')}\n\n"
            f"{role_explain(job)}\n\n"
            f"💰 Salary: {job.get('salary') or 'cheppaledhu'}\n"
            f"🌍 Location: {job.get('candidate_required_location')}\n\n"
            "Inka doubt unte adugu: salary entha, ela apply cheyali, evaru apply cheyochu"
        )
    await update.message.reply_text(ans, reply_markup=KEYBOARD)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Mama nenu Eshu bot ni 😎\nReal remote jobs theesi Telgish lo explain chestha.\n\nKindha button nokku, leda 'jobs pampu' ani pampu.",
        reply_markup=KEYBOARD,
    )

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (update.message.text or "").strip()
    low = msg.lower()

    if msg in SEARCH:
        await send_jobs(update, context, SEARCH[msg])
        return

    if msg.isdigit():
        jobs = context.user_data.get("jobs", [])
        n = int(msg)
        if 1 <= n <= len(jobs):
            await explain_job(update, context, jobs[n - 1])
        else:
            await update.message.reply_text("Mama mundu jobs theesuko, taruvatha number pampu.", reply_markup=KEYBOARD)
        return

    doubt_words = ["em work", "endhulo", "explain", "ardham", "salary", "ela apply", "apply ela",
                   "evaru", "eligible", "skill", "experience", "doubt", "ante enti", "em cheyali",
                   "nenu cheyocha", "india nunchi"]
    if any(w in low for w in doubt_words):
        await answer_doubt(update, context, low)
        return

    if any(w in low for w in ["ai job", "ai jobs"]):
        await send_jobs(update, context, SEARCH["🤖 AI Jobs"])
    elif any(w in low for w in ["video", "editing"]):
        await send_jobs(update, context, SEARCH["🎬 Video Editing Jobs"])
    elif "design" in low:
        await send_jobs(update, context, SEARCH["🎨 Design Jobs"])
    elif any(w in low for w in ["job", "jobs", "work pampu", "kotha"]):
        await send_jobs(update, context, "")
    else:
        await update.message.reply_text(
            "Mama naku ardham ayyela cheppu 😅\n'jobs pampu' ante kotha jobs istha.\nJob select chesaka 'em work cheyali' ani adigithe explain chestha.",
            reply_markup=KEYBOARD,
        )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
    print("Eshu bot start ayyindi")
    app.run_polling()

if __name__ == "__main__":
    main()
