from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = "8215186656:AAGrJGve_i8jQ-X6SXMH5iZ_o4AxsxEq4Fg"
ADMIN_ID = 5699716003
file_counter = 1

# ========= المواد =========
materials_structure = {
    "الفرقة الأولى": {
        "الفصل الدراسي الأول": [
            "أساسيات تمريض نظري 1", "أساسيات تمريض عملي 1", "أخلاقيات مهنة", "ميكروبيولوجي",
            "إنجليزي 1", "حقوق الإنسان", "تشريح نظري", "تشريح عملي", "علم وظائف الأعضاء", "كيمياء حيوية وتغذية"
        ],
        "الفصل الدراسي الثاني": [
            "أساسيات تمريض نظري 2", "أساسيات تمريض عملي 2", "تقييم صحي نظري", "تقييم صحي عملي",
            "أساسيات جودة", "تثقيف", "مهارات تواصل", "رعاية"
        ]
    },
    "الفرقة الثانية": {
        "الفصل الدراسي الأول": [
            "تمريض بالغين عملي 1", "تمريض بالغين نظري 1", "تغذية تطبيقية", "أمراض الباطنة",
            "علم الباثولوجي", "مهارات التواصل في التمريض", "نشأة", "لغة عربية", "إنجليزي 2"
        ],
        "الفصل الدراسي الثاني": [
            "تمريض بالغين عملي 2", "تمريض بالغين نظري 2", "جراحة عامة", "معلوماتية",
            "البحث العلمي", "حالات حرجة والطوارئ", "مهارات التدريس", "مشروعات زراعية"
        ]
    },
    "الفرقة الثالثة": {
        "الفصل الدراسي الأول": [
            "تمريض النسا والتوليد", "طب النسا والتوليد", "الضغوط النفسية والتكيف", "الممارسة المبنية على الدليل",
            "طب بديل", "أخلاقيات البحث العلمي", "تمريض الأطفال", "ثقافة الفنون السمعية", "إنجليزي 3"
        ],
        "الفصل الدراسي الثاني": [
            "نسا وتوليد عملي", "إحصاء", "تمريض الأطفال عملي", "طب الأطفال", "جراحة الأطفال"
        ]
    }
}

# ========= تخزين الملفات =========
materials_files = {
    year: {
        term: {subject: [] for subject in materials_structure[year][term]}
        for term in materials_structure[year]
    }
    for year in materials_structure
}

# ========= /start =========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    msg = "👑 انت Admin، تقدر ترفع وتمسح الملفات" if user_id == ADMIN_ID else "👋 مرحبا، تقدر بس تشوف الملفات"
    await update.message.reply_text(msg)

    keyboard = [[InlineKeyboardButton(f"📚 {year}", callback_data=f"year_{year}")] for year in materials_structure]
    await update.message.reply_text("اختر الفرقة:", reply_markup=InlineKeyboardMarkup(keyboard))

# ========= اختيار الفصل الدراسي =========
async def handle_year(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    year = query.data.split("_")[1]
    context.user_data["year"] = year

    terms = materials_structure[year]
    keyboard = [[InlineKeyboardButton(f"📘 {term}", callback_data=f"term_{term}")] for term in terms]
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_start")])
    await query.edit_message_text("اختر الفصل الدراسي:", reply_markup=InlineKeyboardMarkup(keyboard))

# ========= اختيار المادة =========
async def handle_term(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    term = query.data.split("_")[1]
    year = context.user_data.get("year")
    context.user_data["term"] = term

    subjects = materials_structure[year][term]
    keyboard = [[InlineKeyboardButton(f"📗 {subject}", callback_data=f"subject_{subject}")] for subject in subjects]
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_year")])
    await query.edit_message_text("اختر المادة:", reply_markup=InlineKeyboardMarkup(keyboard))

# ========= عرض الملفات =========
async def handle_subject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    subject = query.data.split("_")[1]
    year = context.user_data["year"]
    term = context.user_data["term"]
    context.user_data["subject"] = subject

    files = materials_files[year][term][subject]
    keyboard = [[InlineKeyboardButton(f"📄 {f['name']}", callback_data=f"open_{f['id']}")] for f in files]

    if query.from_user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("➕ رفع ملف", callback_data="upload")])
        keyboard.append([InlineKeyboardButton("🗑️ حذف ملف", callback_data="delete")])

    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_term")])
    await query.edit_message_text(f"📚 الملفات الخاصة بمادة {subject}:", reply_markup=InlineKeyboardMarkup(keyboard))

# ========= فتح ملف =========
async def open_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    file_id = int(query.data.split("_")[1])
    year = context.user_data["year"]
    term = context.user_data["term"]
    subject = context.user_data["subject"]

    file = next((f for f in materials_files[year][term][subject] if f["id"] == file_id), None)
    if file:
        await query.message.reply_document(file["file_id"], caption=f"📄 {file['name']}")

# ========= رفع ملف =========
async def prepare_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_ID:
        await query.edit_message_text("❌ انت مش مسموح لك ترفع ملفات.")
        return
    context.user_data["uploading"] = True
    await query.edit_message_text("📤 ابعت الملف دلوقتي علشان نرفعه")

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global file_counter
    if update.message.from_user.id != ADMIN_ID or not context.user_data.get("uploading"):
        await update.message.reply_text("❌ مش مسموح أو مفيش مادة محددة.")
        return

    year = context.user_data["year"]
    term = context.user_data["term"]
    subject = context.user_data["subject"]
    doc = update.message.document

    materials_files[year][term][subject].append({
        "id": file_counter,
        "name": doc.file_name,
        "file_id": doc.file_id
    })
    file_counter += 1
    context.user_data["uploading"] = False
    await update.message.reply_text(f"✅ تم رفع الملف لمادة {subject} بنجاح!")

# ========= حذف ملف =========
async def prepare_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_ID:
        await query.edit_message_text("❌ انت مش مسموح لك تحذف ملفات.")
        return

    year = context.user_data["year"]
    term = context.user_data["term"]
    subject = context.user_data["subject"]
    files = materials_files[year][term][subject]

    if not files:
        await query.edit_message_text("⚠️ مفيش ملفات في المادة دي.")
        return

    keyboard = [[InlineKeyboardButton(f"🗑️ {f['name']}", callback_data=f"del_{f['id']}")] for f in files]
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="subject_back")])
    await query.edit_message_text("اختر الملف اللي عايز تحذفه:", reply_markup=InlineKeyboardMarkup(keyboard))

async def confirm_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    file_id = int(query.data.split("_")[1])
    year = context.user_data["year"]
    term = context.user_data["term"]
    subject = context.user_data["subject"]

    materials_files[year][term][subject] = [
        f for f in materials_files[year][term][subject] if f["id"] != file_id
    ]
    await query.edit_message_text("✅ الملف اتحذف بنجاح!")

    # ========= أزرار الرجوع =========
async def go_back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "back_start":
        keyboard = [[InlineKeyboardButton(f"📚 {year}", callback_data=f"year_{year}")] for year in materials_structure]
        await query.edit_message_text("اختر الفرقة:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "back_year":
        year = context.user_data.get("year")
        terms = materials_structure[year]
        keyboard = [[InlineKeyboardButton(f"📘 {term}", callback_data=f"term_{term}")] for term in terms]
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_start")])
        await query.edit_message_text("اختر الفصل الدراسي:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "back_term":
        year = context.user_data.get("year")
        term = context.user_data.get("term")
        subjects = materials_structure[year][term]
        keyboard = [[InlineKeyboardButton(f"📗 {subject}", callback_data=f"subject_{subject}")] for subject in subjects]
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_year")])
        await query.edit_message_text("اختر المادة:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "subject_back":
        await handle_subject(update, context)

# ========= تشغيل البوت =========
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_year, pattern="^year_"))
    app.add_handler(CallbackQueryHandler(handle_term, pattern="^term_"))
    app.add_handler(CallbackQueryHandler(handle_subject, pattern="^subject_"))
    app.add_handler(CallbackQueryHandler(open_file, pattern="^open_"))
    app.add_handler(CallbackQueryHandler(prepare_upload, pattern="^upload$"))
    app.add_handler(CallbackQueryHandler(prepare_delete, pattern="^delete$"))
    app.add_handler(CallbackQueryHandler(confirm_delete, pattern="^del_"))
    app.add_handler(CallbackQueryHandler(go_back, pattern="^back_"))
    app.add_handler(CallbackQueryHandler(go_back, pattern="^subject_back$"))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))

    print("🤖 البوت شغال دلوقتي...")
    app.run_polling()

if __name__ == "__main__":
    main()
