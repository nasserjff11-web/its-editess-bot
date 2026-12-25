
import os
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
CHANNEL = "@ItsEditess"
DB = "songs.json"


def load_songs():
    if os.path.exists(DB):
        with open(DB, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_songs(songs):
    with open(DB, "w", encoding="utf-8") as f:
        json.dump(songs, f, ensure_ascii=False)


async def is_member(bot, user_id):
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception:
        return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(
        "عضویت در کانال", url="https://t.me/ItsEditess"
    )], [InlineKeyboardButton(
        "بررسی عضویت", callback_data="check"
    )]]

    await update.message.reply_text(
        "🎵 به ربات دانلود موزیک It's editess خوش آمدید!\n\n"
        "برای دانلود آهنگ ابتدا عضو کانال شوید.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if await is_member(context.bot, query.from_user.id):
        await query.message.reply_text(
            "✅ عضویت شما تأیید شد!\n\n"
            "حالا کد آهنگ موردنظر را ارسال کنید."
        )
    else:
        await query.message.reply_text(
            "❌ هنوز عضو کانال نشده‌اید."
        )


async def receive_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if user.id != ADMIN_ID:
        return

    caption = message.caption or ""
    parts = caption.split()

    if len(parts) != 2 or parts[0] != "/add":
        await message.reply_text("کپشن فایل باید مثل این باشد:\n/add 16")
        return

    code = parts[1]
    songs = load_songs()
    songs[code] = message.audio.file_id
    save_songs(songs)

    await message.reply_text(f"✅ آهنگ با کد {code} ذخیره شد.")


async def delete_song(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text("مثال: /delete 16")
        return

    code = context.args[0]
    songs = load_songs()

    if code in songs:
        del songs[code]
        save_songs(songs)
        await update.message.reply_text("✅ آهنگ حذف شد.")
    else:
        await update.message.reply_text("این کد وجود ندارد.")


async def list_songs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    songs = load_songs()
    codes = "\n".join(songs.keys()) or "هنوز آهنگی ثبت نشده."

    await update.message.reply_text("🎵 کد آهنگ‌ها:\n" + codes)


async def receive_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not await is_member(context.bot, user_id):
        await update.message.reply_text(
            "❌ ابتدا عضو کانال @ItsEditess شوید و دوباره کد را بفرستید."
        )
        return

    code = update.message.text.strip()
    songs = load_songs()

    if code in songs:
        await update.message.reply_audio(
            audio=songs[code],
            caption=f"🎵 دانلود موزیک با موفقیت انجام شد!\n"
                    f"کد موزیک: {code}\n"
                    f"❤️ It's editess"
        )
    else:
        await update.message.reply_text(
            "❌ این کد موزیک پیدا نشد."
        )


def main():
    if not TOKEN or not ADMIN_ID:
        raise RuntimeError("BOT_TOKEN و ADMIN_ID باید تنظیم شوند.")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check, pattern="^check$"))
    app.add_handler(CommandHandler("delete", delete_song))
    app.add_handler(CommandHandler("list", list_songs))
    app.add_handler(MessageHandler(filters.AUDIO, receive_audio))
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, receive_code
    ))

    print("It's editess bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
