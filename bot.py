import random
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "8615325477:AAHmkw5qj92bgf1uNnOFbZPWOozglqrbJmo"

# ================= QUESTIONS =================
questions = [
    # GRAMMAR
    {"question": "If I ____ you, I would study harder.", "options": ["am", "was", "were", "be"], "answer": 2, "category": "Grammar"},
    {"question": "She ____ to school every day.", "options": ["go", "goes", "going", "gone"], "answer": 1, "category": "Grammar"},
    {"question": "By next year, I ____ university.", "options": ["finish", "will finish", "will have finished", "finished"], "answer": 2, "category": "Grammar"},
    {"question": "Hardly ____ when it started raining.", "options": ["I arrived", "had I arrived", "I had arrived", "arrived I"], "answer": 1, "category": "Grammar"},
    {"question": "I wish I ____ more time.", "options": ["have", "had", "will have", "having"], "answer": 1, "category": "Grammar"},

    # VOCABULARY
    {"question": "What does 'abundant' mean?", "options": ["rare", "plenty", "empty", "small"], "answer": 1, "category": "Vocabulary"},
    {"question": "Synonym of 'rapid'?", "options": ["slow", "fast", "weak", "late"], "answer": 1, "category": "Vocabulary"},
    {"question": "Antonym of 'expand'?", "options": ["grow", "increase", "shrink", "develop"], "answer": 2, "category": "Vocabulary"},
]

# 50+ qilish uchun ko‘paytiramiz
questions = questions * 8  # 56 ta savol

# ================= USER DATA =================
user_data = {}

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q_list = questions.copy()
    random.shuffle(q_list)

    user_data[update.effective_user.id] = {
        "q": 0,
        "score": 0,
        "questions": q_list,
        "start_time": asyncio.get_event_loop().time()
    }

    await send_question(update, context)

# ================= SEND QUESTION =================
async def send_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        user_id = update.callback_query.from_user.id
        send = update.callback_query.message.reply_text
    else:
        user_id = update.effective_user.id
        send = update.message.reply_text

    data = user_data[user_id]

    if data["q"] >= len(data["questions"]):
        return await show_result(update, context)

    q = data["questions"][data["q"]]

    buttons = [
        [InlineKeyboardButton(opt, callback_data=str(i))]
        for i, opt in enumerate(q["options"])
    ]

    await send(
        f"📚 Category: {q['category']}\n\n❓ {q['question']}",
        reply_markup=InlineKeyboardMarkup(buttons)
    )

# ================= ANSWER =================
async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = user_data[user_id]
    q = data["questions"][data["q"]]

    if int(query.data) == q["answer"]:
        data["score"] += 1
        text = "✅ Correct!"
    else:
        text = f"❌ Wrong!\nCorrect answer: {q['options'][q['answer']]}"

    data["q"] += 1

    await query.edit_message_text(text)

    # TIMER (2 sekund pauza)
    await asyncio.sleep(2)

    await send_question(update, context)

# ================= RESULT =================
async def show_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        user_id = update.callback_query.from_user.id
        send = update.callback_query.message.reply_text
    else:
        user_id = update.effective_user.id
        send = update.message.reply_text

    data = user_data[user_id]

    total = len(data["questions"])
    score = data["score"]
    percent = int((score / total) * 100)

    # LEVEL
    if percent >= 85:
        level = "🔥 ADVANCED"
    elif percent >= 60:
        level = "⚡ INTERMEDIATE"
    else:
        level = "🌱 BEGINNER"

    await send(
        f"🎉 Quiz Finished!\n\n"
        f"Score: {score}/{total}\n"
        f"Result: {percent}%\n"
        f"Level: {level}"
    )

# ================= APP =================
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(handle_answer))

app.run_polling()