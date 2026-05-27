"""
S.T. Bio Bot — ALC O'quv Markazi
Python 3.14 bilan ishlaydigan versiya
"""

import json
import os
import asyncio
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8884785694:AAFUpueXGUnACxe-XmjVyR_pyZjDkV-X_T0"
DATA_FILE = "students_data.json"

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# ── MA'LUMOT YUKLASH ──────────────────────────────────────
def load_data():
    if not os.path.exists(DATA_FILE):
        return None
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return None

def load_links():
    if not os.path.exists("parent_links.json"):
        return {}
    try:
        with open("parent_links.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_links(links):
    with open("parent_links.json", "w", encoding="utf-8") as f:
        json.dump(links, f, ensure_ascii=False, indent=2)

def get_student(chat_id, data):
    if not data:
        return None
    links = load_links()
    sid = links.get(str(chat_id))
    if not sid:
        return None
    for s in data.get("students", []):
        if str(s["id"]) == str(sid):
            return s
    return None

def stars(n):
    return "★" * int(n) + "☆" * (5 - int(n))

def grade(pct):
    if pct >= 86: return "🟢 Ajoyib"
    if pct >= 70: return "🟡 Yaxshi"
    if pct >= 50: return "🟠 Qoniqarli"
    return "🔴 Qoniqarsiz"

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👤 Farzandim natijasi", callback_data="child")],
        [InlineKeyboardButton("🏆 Sinf reytingi", callback_data="rating")],
        [InlineKeyboardButton("📋 Sessiyalar tarixi", callback_data="history")],
        [InlineKeyboardButton("🔗 Farzandimni bog'lash", callback_data="link")],
    ])

def back_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back")]])

# ── HANDLERLAR ────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    info = ""
    teacher_line = ""
    if data:
        try:
            dt = datetime.fromisoformat(data["exported"][:19])
            info = f"\n📅 Oxirgi yangilanish: {dt.strftime('%d.%m.%Y %H:%M')}"
        except:
            pass
        teacher = data.get("teacher", "")
        if teacher:
            teacher_line = f"\n👨‍🏫 O'qituvchi: <b>{teacher}</b>"
    await update.message.reply_text(
        f"Assalomu alaykum! 👋\n\n"
        f"🌿 <b>S.T. Bio Bot — ALC O'quv Markazi</b>\n"
        f"Farzandingizning biologiya natijalari{info}"
        f"{teacher_line}\n\n"
        f"Pastdagi menyudan foydalaning:",
        reply_markup=main_keyboard(),
        parse_mode="HTML"
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    cid = q.from_user.id
    data = load_data()

    if q.data == "back":
        await q.edit_message_text(
            "🌿 <b>S.T. Bio Bot — ALC O'quv Markazi</b>\n\nMenyudan tanlang:",
            reply_markup=main_keyboard(),
            parse_mode="HTML"
        )

    elif q.data == "child":
        stu = get_student(cid, data)
        if not stu:
            await q.edit_message_text(
                "❗ Siz hali farzandingizni bog'lamagansiz.\n\n"
                "\"🔗 Farzandimni bog'lash\" tugmasini bosing.",
                reply_markup=back_keyboard()
            )
            return
        last = stu["history"][0] if stu.get("history") else None
        last_txt = ""
        if last:
            last_txt = (
                f"\n\n📅 <b>So'nggi sessiya:</b>\n"
                f"   📚 {last['topic']}\n"
                f"   📊 Natija: <b>{last['pct']}%</b>\n"
                f"   ✅ To'g'ri: {last['ok']} ta  ❌ Noto'g'ri: {last['no']} ta\n"
                f"   📆 Sana: {last['date']}"
            )
        teacher = data.get("teacher", "") if data else ""
        teacher_line = f"\n\n👨‍🏫 O'qituvchi: <b>{teacher}</b>" if teacher else ""
        text = (
            f"👤 <b>{stu['name']}</b>\n\n"
            f"🏆 Sinfdagi o'rni: <b>{stu['rank']}-chi</b>\n"
            f"📈 O'rtacha ball: <b>{stu['avg']}%</b>\n"
            f"⭐ Reyting: {stars(stu['stars'])}\n"
            f"📚 Jami sessiyalar: {stu['sessions']} ta\n"
            f"{grade(stu['avg'])}"
            f"{last_txt}"
            f"{teacher_line}"
        )
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("📋 Barcha sessiyalar", callback_data="history")],
            [InlineKeyboardButton("🔙 Orqaga", callback_data="back")]
        ])
        await q.edit_message_text(text, reply_markup=kb, parse_mode="HTML")

    elif q.data == "rating":
        if not data or not data.get("students"):
            await q.edit_message_text("❗ Ma'lumotlar topilmadi.", reply_markup=back_keyboard())
            return
        medals = {1:"🥇", 2:"🥈", 3:"🥉"}
        stu_me = get_student(cid, data)
        lines = [f"🏆 <b>Sinf reytingi</b>\n"]
        for s in data["students"][:15]:
            m = medals.get(s["rank"], f"{s['rank']}.")
            me = " ◀ sizning farzandingiz" if stu_me and s["id"] == stu_me["id"] else ""
            lines.append(f"{m} <b>{s['name']}</b> — {s['avg']}% {stars(s['stars'])}{me}")
        if len(data["students"]) > 15:
            lines.append(f"\n...va yana {len(data['students'])-15} ta o'quvchi")
        lines.append(f"\n👥 Jami: {data['totalStudents']} ta o'quvchi")
        teacher = data.get("teacher", "")
        if teacher:
            lines.append(f"\n👨‍🏫 O'qituvchi: <b>{teacher}</b>")
        await q.edit_message_text("\n".join(lines), reply_markup=back_keyboard(), parse_mode="HTML")

    elif q.data == "history":
        stu = get_student(cid, data)
        if not stu:
            await q.edit_message_text(
                "❗ Avval farzandingizni bog'lang.",
                reply_markup=back_keyboard()
            )
            return
        sessions = stu.get("history", [])
        if not sessions:
            await q.edit_message_text("📋 Hali sessiya o'tkazilmagan.", reply_markup=back_keyboard())
            return
        lines = [f"📋 <b>{stu['name']} — sessiyalar</b>\n"]
        for i, h in enumerate(sessions[:8], 1):
            e = "🟢" if h["pct"]>=86 else "🟡" if h["pct"]>=70 else "🟠" if h["pct"]>=50 else "🔴"
            lines.append(f"{i}. {e} <b>{h['topic']}</b> — {h['pct']}%\n   ✅{h['ok']} ❌{h['no']} · {h['date']}")
        teacher = data.get("teacher", "") if data else ""
        if teacher:
            lines.append(f"\n👨‍🏫 O'qituvchi: <b>{teacher}</b>")
        await q.edit_message_text("\n".join(lines), reply_markup=back_keyboard(), parse_mode="HTML")

    elif q.data == "link":
        context.user_data["linking"] = True
        await q.edit_message_text(
            "📝 <b>Farzandingizni bog'lash</b>\n\n"
            "Farzandingizning to'liq ism-familiyasini yozing:\n"
            "<i>Masalan: Aziza Karimova</i>",
            parse_mode="HTML"
        )

async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("linking"):
        await update.message.reply_text(
            "Menyudan foydalaning 👇",
            reply_markup=main_keyboard()
        )
        return

    name = update.message.text.strip()
    cid = update.effective_user.id
    data = load_data()

    if not data:
        await update.message.reply_text(
            "❗ Ma'lumotlar topilmadi.\n"
            "O'qituvchi JSON faylni yangilashi kerak."
        )
        return

    found = None
    for s in data.get("students", []):
        if name.lower() in s["name"].lower() or s["name"].lower() in name.lower():
            found = s
            break

    if not found:
        await update.message.reply_text(
            f"❗ <b>{name}</b> isimli o'quvchi topilmadi.\n\n"
            "To'liq ism-familiyani to'g'ri yozing.\n"
            "Masalan: Aziza Karimova",
            parse_mode="HTML"
        )
        return

    links = load_links()
    links[str(cid)] = str(found["id"])
    save_links(links)
    context.user_data["linking"] = False

    teacher = data.get("teacher", "") if data else ""
    teacher_line = f"\n👨‍🏫 O'qituvchi: <b>{teacher}</b>" if teacher else ""
    await update.message.reply_text(
        f"✅ <b>Muvaffaqiyatli bog'landi!</b>\n\n"
        f"👤 Farzandingiz: <b>{found['name']}</b>\n"
        f"📈 O'rtacha ball: <b>{found['avg']}%</b>\n"
        f"🏆 Sinfdagi o'rni: <b>{found['rank']}-chi</b>"
        f"{teacher_line}\n\n"
        f"Endi natijalarni ko'rishingiz mumkin 👇",
        reply_markup=main_keyboard(),
        parse_mode="HTML"
    )

# ── ISHGA TUSHIRISH ───────────────────────────────────────
def main():
    print("=" * 45)
    print("  S.T. Bio Bot ishga tushmoqda...")
    print("=" * 45)

    if not os.path.exists(DATA_FILE):
        print(f"⚠️  '{DATA_FILE}' fayli topilmadi!")
        print("   HTML ilovadan JSON yuklab oling.")
    else:
        print(f"✅ '{DATA_FILE}' fayli topildi.")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message))

    print("✅ Bot muvaffaqiyatli ishga tushdi!")
    print("   Telegramda @sizning_bot ga /start yuboring")
    print("   To'xtatish: Ctrl+C")
    print("=" * 45)

    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
