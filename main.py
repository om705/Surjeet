import os
import re
import sys
import asyncio
import yt_dlp
from pyrogram import Client, filters
from pyrogram.types import Message

# ========= CONFIG =========
API_ID = 22114233
API_HASH = "d7abcec5c967414fadb1d438fa05ebea"
BOT_TOKEN = "8742530998:AAFL24hIz5GzRHpJDwzGt9uaK4EXDClB0Ys"
OWNER_ID = 1403488629
CREDIT = "Surjeet Bot"
# ==========================

os.makedirs("downloads", exist_ok=True)

def safe_filename(name):
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    name = re.sub(r'\s+', " ", name).strip()
    return name


bot = Client(
    "yt-bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

processing = False
stop_requested = False


# ========= START =========
@bot.on_message(filters.command("start"))
async def start_handler(client, message):
    await message.reply_text(
        "🎵 YouTube Downloader Bot Ready\n\n"
        "Use /ytm to download audio\n"
        "Use /stop to cancel"
    )


# ========= STOP =========
@bot.on_message(filters.command("stop"))
async def stop_handler(client, message):
    global stop_requested
    stop_requested = True
    await message.reply_text("🚦 Stopping process...")


# ========= YTM =========
@bot.on_message(filters.command("ytm"))
async def ytm_handler(client, message: Message):
    global processing, stop_requested

    processing = True
    stop_requested = False

    ask = await message.reply_text("Send YouTube link(s)")

    input_msg: Message = await bot.listen(message.chat.id)

    links = []

    if input_msg.text:
        for line in input_msg.text.splitlines():
            if "http" in line:
                links.append(line.strip())

    else:
        await message.reply_text("❌ Invalid input")
        return

    await ask.delete()
    await input_msg.delete()

    if not links:
        await message.reply_text("❌ No valid links found")
        return

    count = 1

    for url in links:

        if stop_requested:
            await message.reply_text("🚦 Process stopped")
            break

        try:
            status = await message.reply_text(
                f"🎵 Downloading\n\n{str(count).zfill(3)}) {url}"
            )

            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': 'downloads/%(title)s.%(ext)s',
                'quiet': True
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                file_path = ydl.prepare_filename(info)

            title = safe_filename(info.get("title", "audio"))

            await status.delete()

            await bot.send_document(
                chat_id=message.chat.id,
                document=file_path,
                caption=f"🎵 {title}\n\n🔗 {url}\n\nExtracted By: {CREDIT}"
            )

            os.remove(file_path)
            count += 1

        except Exception as e:
            await message.reply_text(f"⚠️ Failed:\n{str(e)}")

    processing = False
    stop_requested = False


# ========= RESET =========
@bot.on_message(filters.command("reset") & filters.user(OWNER_ID))
async def reset_handler(client, message):
    await message.reply_text("🔄 Restarting...")
    os.execl(sys.executable, sys.executable, *sys.argv)


bot.run()
