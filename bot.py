import logging
import json
import os
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ── Config ──────────────────────────────────────────────────────────────────
TOKEN =  8714723706:AAFKlz5EOAqfig8gJ3uQYJupqbzvhH95HHE # Replace with your token
DATA_FILE = "plots.json"

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)

# ── Data helpers ─────────────────────────────────────────────────────────────
def load_plots():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_plots(plots):
    with open(DATA_FILE, "w") as f:
        json.dump(plots, f, indent=2)

# ── Main menu keyboard ────────────────────────────────────────────────────────
MENU = ReplyKeyboardMarkup(
    [["➕ Add Plot", "🔍 Search Plot"],
     ["📋 All Plots", "✅ Mark Sold"],
     ["❌ Delete Plot", "📊 Summary"]],
    resize_keyboard=True
)

# ── /start ────────────────────────────────────────────────────────────────────
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏢 *KPK MARKETING & BUILDERS*\nPlot Inventory Bot\n\n"
        "Use the menu below or type commands:\n\n"
        "➕ *Add:* `ADD Sector A, 212, 10 Marla, 2cr, Ali Bros, 0300-1234567, notes`\n"
        "🔍 *Search:* `SEARCH Sector A` or `SEARCH 2cr` or `SEARCH 5 marla`\n"
        "📋 *All plots:* `ALL`\n"
        "✅ *Mark sold:* `SOLD <plot id>`\n"
        "❌ *Delete:* `DELETE <plot id>`\n"
        "📊 *Summary:* `SUMMARY`",
        parse_mode="Markdown",
        reply_markup=MENU
    )

# ── Add plot ──────────────────────────────────────────────────────────────────
async def add_plot(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    # Remove the ADD prefix
    raw = text[3:].strip() if text.upper().startswith("ADD") else text.strip()

    parts = [p.strip() for p in raw.split(",")]
    if len(parts) < 4:
        await update.message.reply_text(
            "⚠️ Please use this format:\n"
            "`ADD Sector, Plot No, Size, Price, Dealer, Contact, Notes`\n\n"
            "Example:\n`ADD Sector A, 212, 10 Marla, 2cr, Ali Bros, 0300-1234567, Corner plot`",
            parse_mode="Markdown"
        )
        return

    plots = load_plots()
    plot_id = len(plots) + 1

    plot = {
        "id": plot_id,
        "sector": parts[0] if len(parts) > 0 else "",
        "plot_no": parts[1] if len(parts) > 1 else "",
        "size": parts[2] if len(parts) > 2 else "",
        "price": parts[3] if len(parts) > 3 else "",
        "dealer": parts[4] if len(parts) > 4 else "",
        "contact": parts[5] if len(parts) > 5 else "",
        "notes": parts[6] if len(parts) > 6 else "",
        "status": "available",
        "date": datetime.now().strftime("%d-%m-%Y")
    }

    plots.append(plot)
    save_plots(plots)

    await update.message.reply_text(
        f"✅ *Plot Added!*\n\n"
        f"🆔 ID: `{plot_id}`\n"
        f"📍 Sector: {plot['sector']}\n"
        f"🔢 Plot No: {plot['plot_no']}\n"
        f"📐 Size: {plot['size']}\n"
        f"💰 Price: {plot['price']}\n"
        f"👤 Dealer: {plot['dealer']}\n"
        f"📞 Contact: {plot['contact']}\n"
        f"📝 Notes: {plot['notes']}\n"
        f"📅 Date: {plot['date']}",
        parse_mode="Markdown",
        reply_markup=MENU
    )

# ── Format a plot card ────────────────────────────────────────────────────────
def format_plot(p):
    status_emoji = "🟢" if p["status"] == "available" else ("🔴" if p["status"] == "sold" else "🟡")
    return (
        f"{status_emoji} *ID {p['id']} — {p['sector']}*\n"
        f"   Plot No: {p['plot_no']} | Size: {p['size']} | Price: {p['price']}\n"
        f"   Dealer: {p['dealer']} | 📞 {p['contact']}\n"
        f"   Notes: {p['notes'] or '—'} | Date: {p['date']}\n"
    )

# ── Search ────────────────────────────────────────────────────────────────────
async def search_plot(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    query = text[6:].strip().lower() if text.upper().startswith("SEARCH") else text.strip().lower()

    if not query:
        await update.message.reply_text("Please type what to search.\nExample: `SEARCH Sector A` or `SEARCH 2cr`", parse_mode="Markdown")
        return

    plots = load_plots()
    results = [p for p in plots if
        query in p["sector"].lower() or
        query in p["plot_no"].lower() or
        query in p["size"].lower() or
        query in p["price"].lower() or
        query in p["dealer"].lower() or
        query in p["notes"].lower()
    ]

    if not results:
        await update.message.reply_text(f"❌ No plots found for *{query}*", parse_mode="Markdown")
        return

    msg = f"🔍 *Found {len(results)} plot(s) for \"{query}\":*\n\n"
    for p in results:
        msg += format_plot(p) + "\n"

    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU)

# ── All plots ─────────────────────────────────────────────────────────────────
async def all_plots(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    plots = load_plots()
    if not plots:
        await update.message.reply_text("📭 No plots in inventory yet.\nUse ➕ Add Plot to get started!", reply_markup=MENU)
        return

    available = [p for p in plots if p["status"] == "available"]
    hold = [p for p in plots if p["status"] == "hold"]
    sold = [p for p in plots if p["status"] == "sold"]

    msg = f"📋 *All Plots ({len(plots)} total)*\n\n"

    if available:
        msg += "🟢 *Available:*\n"
        for p in available:
            msg += format_plot(p) + "\n"

    if hold:
        msg += "🟡 *On Hold:*\n"
        for p in hold:
            msg += format_plot(p) + "\n"

    if sold:
        msg += "🔴 *Sold:*\n"
        for p in sold:
            msg += format_plot(p) + "\n"

    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU)

# ── Mark sold ─────────────────────────────────────────────────────────────────
async def mark_sold(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    parts = text.split()

    if len(parts) < 2:
        await update.message.reply_text("Please provide plot ID.\nExample: `SOLD 5`", parse_mode="Markdown")
        return

    try:
        plot_id = int(parts[1])
    except ValueError:
        await update.message.reply_text("❌ Invalid ID. Example: `SOLD 5`", parse_mode="Markdown")
        return

    plots = load_plots()
    found = False
    for p in plots:
        if p["id"] == plot_id:
            p["status"] = "sold"
            found = True
            break

    if not found:
        await update.message.reply_text(f"❌ No plot found with ID {plot_id}")
        return

    save_plots(plots)
    await update.message.reply_text(f"✅ Plot ID {plot_id} marked as *Sold*!", parse_mode="Markdown", reply_markup=MENU)

# ── Delete plot ───────────────────────────────────────────────────────────────
async def delete_plot(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    parts = text.split()

    if len(parts) < 2:
        await update.message.reply_text("Please provide plot ID.\nExample: `DELETE 5`", parse_mode="Markdown")
        return

    try:
        plot_id = int(parts[1])
    except ValueError:
        await update.message.reply_text("❌ Invalid ID. Example: `DELETE 5`", parse_mode="Markdown")
        return

    plots = load_plots()
    new_plots = [p for p in plots if p["id"] != plot_id]

    if len(new_plots) == len(plots):
        await update.message.reply_text(f"❌ No plot found with ID {plot_id}")
        return

    save_plots(new_plots)
    await update.message.reply_text(f"🗑️ Plot ID {plot_id} deleted.", reply_markup=MENU)

# ── Summary ───────────────────────────────────────────────────────────────────
async def summary(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    plots = load_plots()
    total = len(plots)
    available = sum(1 for p in plots if p["status"] == "available")
    hold = sum(1 for p in plots if p["status"] == "hold")
    sold = sum(1 for p in plots if p["status"] == "sold")

    await update.message.reply_text(
        f"📊 *KPK MARKETING & BUILDERS*\nInventory Summary\n\n"
        f"📦 Total Plots: {total}\n"
        f"🟢 Available: {available}\n"
        f"🟡 On Hold: {hold}\n"
        f"🔴 Sold: {sold}",
        parse_mode="Markdown",
        reply_markup=MENU
    )

# ── Message router ────────────────────────────────────────────────────────────
async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.upper().strip()

    if text.startswith("ADD") or text == "➕ ADD PLOT":
        if text == "➕ ADD PLOT":
            await update.message.reply_text(
                "Send plot details in this format:\n\n"
                "`ADD Sector, Plot No, Size, Price, Dealer, Contact, Notes`\n\n"
                "Example:\n`ADD Sector A, 212, 10 Marla, 2cr, Ali Bros, 0300-1234567, Corner plot`",
                parse_mode="Markdown"
            )
        else:
            await add_plot(update, ctx)
    elif text.startswith("SEARCH") or text == "🔍 SEARCH PLOT":
        if text == "🔍 SEARCH PLOT":
            await update.message.reply_text("Type what to search:\n`SEARCH Sector A` or `SEARCH 2cr`", parse_mode="Markdown")
        else:
            await search_plot(update, ctx)
    elif text in ("ALL", "ALL PLOTS", "📋 ALL PLOTS"):
        await all_plots(update, ctx)
    elif text.startswith("SOLD") or text == "✅ MARK SOLD":
        if text == "✅ MARK SOLD":
            await update.message.reply_text("Send the plot ID:\n`SOLD 5`", parse_mode="Markdown")
        else:
            await mark_sold(update, ctx)
    elif text.startswith("DELETE") or text == "❌ DELETE PLOT":
        if text == "❌ DELETE PLOT":
            await update.message.reply_text("Send the plot ID:\n`DELETE 5`", parse_mode="Markdown")
        else:
            await delete_plot(update, ctx)
    elif text in ("SUMMARY", "📊 SUMMARY"):
        await summary(update, ctx)
    else:
        # Smart search — treat any unknown message as a search
        await search_plot(update, ctx)

# ── Run ───────────────────────────────────────────────────────────────────────
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ KPK Marketing & Builders bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
