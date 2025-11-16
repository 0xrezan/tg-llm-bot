import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from openai import OpenAI
import os
import re
import json
import tiktoken
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)

API_KEY = os.getenv("API")
BOT_TOKEN = os.getenv("BOT_TOKEN")
ALLOWED_USER_ID_STR = os.getenv("ID")

if not API_KEY:
    raise ValueError("API is not set in environment variables!")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in environment variables!")
if not ALLOWED_USER_ID_STR:
    raise ValueError("ID is not set in environment variables!")

try:
    ALLOWED_USER_ID = int(ALLOWED_USER_ID_STR)
except ValueError:
    raise ValueError(f"Invalid user ID in ID: {ALLOWED_USER_ID_STR}")

client = OpenAI(api_key=API_KEY)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

TOKEN_USAGE_FILE = "token_usage.json"
IMAGE_TOKEN_USAGE_FILE = "image_token_usage.json"
DAILY_LIMIT = 2_500_000
WARNING_LIMIT = 2_400_000
IMAGE_TOKEN_LIMIT = 240_000

@dp.message(F.from_user.id != ALLOWED_USER_ID)
async def block_unauthorized(message: Message):
    await message.reply("⛔ Access denied.")

user_histories = {}

def trim_history(history, max_pairs=4):
    max_messages = max_pairs * 2
    return history[-max_messages:]

def load_token_usage():
    if not os.path.exists(TOKEN_USAGE_FILE):
        return 0
    try:
        with open(TOKEN_USAGE_FILE, "r") as f:
            return json.load(f).get("used", 0)
    except (json.JSONDecodeError, IOError) as e:
        logging.error(f"Error loading token usage: {e}")
        return 0

def save_token_usage(used_tokens):
    try:
        with open(TOKEN_USAGE_FILE, "w") as f:
            json.dump({"used": used_tokens}, f)
    except IOError as e:
        logging.error(f"Error saving token usage: {e}")

def count_tokens(messages):
    encoding = tiktoken.get_encoding("cl100k_base")
    total_tokens = 0
    for msg in messages:
        total_tokens += 4
        for key, value in msg.items():
            total_tokens += len(encoding.encode(str(value)))
    total_tokens += 2
    return total_tokens

def escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
    )

def format_and_split_html(text: str, max_length=4000):
    blocks = re.split(r"```(?:[a-zA-Z0-9]*)?\n?", text)
    parts = []
    current_part = ""

    def flush():
        nonlocal current_part
        if current_part.strip():
            parts.append(current_part.strip())
        current_part = ""

    for i, block in enumerate(blocks):
        is_code = (i % 2 == 1)
        escaped = escape_html(block.strip())

        block = f"<pre>{escaped}</pre>" if is_code else escaped
        block_len = len(block)

        if block_len > max_length:
            lines = block.split('\n')
            buffer = []

            for line in lines:
                buffer.append(line)
                joined = '\n'.join(buffer)

                if len(joined) > max_length:
                    parts.append('\n'.join(buffer[:-1]).strip())
                    buffer = [buffer[-1]]

            if buffer:
                parts.append('\n'.join(buffer).strip())
            continue

        if len(current_part) + block_len > max_length:
            flush()

        if current_part:
            current_part += '\n' + block
        else:
            current_part = block

    flush()
    return parts

@dp.message(F.content_type == "text", F.from_user.id == ALLOWED_USER_ID)
async def handle_message(message: Message):
    chat_id = message.chat.id
    user_text = message.text

    if chat_id not in user_histories:
        user_histories[chat_id] = []

    history = user_histories[chat_id]
    history.append({"role": "user", "content": user_text})
    history = trim_history(history)
    user_histories[chat_id] = history

    used_tokens = load_token_usage()

    try:
        messages = [{"role": "system", "content": "You are a helpful assistant in IT and crypto, always point out errors."}] + history

        for msg in messages:
            if not isinstance(msg.get("content"), str):
                msg["content"] = ""

        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=messages,
            max_tokens=2048,
            temperature=0.7,
        )
        assistant_reply = response.choices[0].message.content.strip()
        
        # Use actual token usage from API response
        tokens_used = response.usage.total_tokens
        new_total = used_tokens + tokens_used
        
        if used_tokens < WARNING_LIMIT <= new_total:
            await message.reply("⚠️ Warning! More than 2,400,000 tokens used today.")

        save_token_usage(new_total)

        history.append({"role": "assistant", "content": assistant_reply})
        user_histories[chat_id] = trim_history(history)

        formatted_parts = format_and_split_html(assistant_reply)

        for part in formatted_parts:
            if part.strip():
                await message.reply(part, parse_mode="HTML")

    except Exception as e:
        logging.error(f"OpenAI error: {e}")
        await message.reply("⚠️ An error occurred while accessing OpenAI API.")

def load_image_token_usage():
    if not os.path.exists(IMAGE_TOKEN_USAGE_FILE):
        return 0
    try:
        with open(IMAGE_TOKEN_USAGE_FILE, "r") as f:
            return json.load(f).get("used", 0)
    except (json.JSONDecodeError, IOError) as e:
        logging.error(f"Error loading image token usage: {e}")
        return 0

def save_image_token_usage(used_tokens):
    try:
        with open(IMAGE_TOKEN_USAGE_FILE, "w") as f:
            json.dump({"used": used_tokens}, f)
    except IOError as e:
        logging.error(f"Error saving image token usage: {e}")

@dp.message(F.photo, F.from_user.id == ALLOWED_USER_ID)
async def handle_image_message(message: Message):
    import base64
    from io import BytesIO
    
    used_tokens = load_image_token_usage()
    if used_tokens >= IMAGE_TOKEN_LIMIT:
        await message.reply("🛑 Image analysis token limit exceeded.")
        return

    image = message.photo[-1]
    file = await bot.get_file(image.file_id)
    image_data = await bot.download_file(file.file_path)

    image_buffer = BytesIO()
    image_buffer.write(image_data.read())
    image_base64 = base64.b64encode(image_buffer.getvalue()).decode("utf-8")
    data_url = f"data:image/jpeg;base64,{image_base64}"

    try:
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": data_url}},
                    {"type": "text", "text": "Analyze the image."}
                ]
            }
        ]

        response = client.chat.completions.create(
            model="gpt-5.1",
            messages=messages,
            max_tokens=1024,
        )

        result = response.choices[0].message.content.strip()
        tokens_used = response.usage.total_tokens
        used_tokens += tokens_used
        save_image_token_usage(used_tokens)

        if used_tokens >= IMAGE_TOKEN_LIMIT:
            await message.reply("⚠️ Warning! More than 240,000 tokens used for images.")

        await message.reply(f"📷 {result}\n\n🧮 Tokens used: {tokens_used}")

    except Exception as e:
        logging.error(f"Image processing error: {e}")
        await message.reply("⚠️ Error processing image.")

async def main():
    logging.info("Bot started")
    await dp.start_polling(bot, skip_updates=True)

if __name__ == "__main__":
    asyncio.run(main())

