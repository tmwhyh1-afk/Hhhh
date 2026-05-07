from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

import pandas as pd
import pdfplumber
import os

TOKEN = "8792686474:AAFmWTm7If7pDpHy0_8M3cJT1YvlyO5RZjI"

ADMIN_ID = 5951518400

user_files = {}


def read_pdf(file_path):

    lines = []

    with pdfplumber.open(file_path) as pdf:

        for page in pdf.pages:

            text = page.extract_text()

            if text:

                for line in text.split("\n"):

                    line = line.strip()

                    if line:
                        lines.append(line)

    return lines


def read_excel(file_path):

    lines = []

    excel = pd.ExcelFile(file_path)

    for sheet in excel.sheet_names:

        df = excel.parse(sheet)

        for _, row in df.iterrows():

            values = []

            for value in row.tolist():

                if str(value) != "nan":

                    values.append(str(value))

            text = " | ".join(values)

            if text.strip():
                lines.append(text)

    return lines


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        return

    await update.message.reply_text(
        "ارسل ملفين للمقارنة"
    )


async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        return

    user_id = update.effective_user.id

    if user_id not in user_files:
        user_files[user_id] = []

    document = update.message.document

    os.makedirs("downloads", exist_ok=True)

    file = await context.bot.get_file(document.file_id)

    file_path = f"downloads/{document.file_name}"

    await file.download_to_drive(file_path)

    user_files[user_id].append(file_path)

    await update.message.reply_text(
        f"تم رفع {document.file_name}"
    )

    if len(user_files[user_id]) == 2:

        file1 = user_files[user_id][0]
        file2 = user_files[user_id][1]

        if file1.endswith(".pdf"):
            data1 = read_pdf(file1)
        else:
            data1 = read_excel(file1)

        if file2.endswith(".pdf"):
            data2 = read_pdf(file2)
        else:
            data2 = read_excel(file2)

        diff = list(set(data2) - set(data1))

        if len(diff) == 0:

            await update.message.reply_text(
                "لا يوجد اختلاف"
            )

        else:

            await update.message.reply_text(
                "الاختلافات:"
            )

            for item in diff:

                await update.message.reply_text(item)

        user_files[user_id] = []


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))

app.add_handler(
    MessageHandler(
        filters.Document.ALL,
        handle_file
    )
)

print("BOT STARTED")

app.run_polling()
