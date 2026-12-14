from pyrogram import filters
from pyrogram.enums import MessageEntityType

from AxiomMuzic import app
from AxiomMuzic.misc import SUDOERS


@app.on_message(filters.command("emojiid") & SUDOERS)
async def emoji_id(_, message):
    target = message.reply_to_message or message
    text = target.text or target.caption or ""
    entities = target.entities or target.caption_entities or []
    # Telegram offsets UTF-16 me hote hain
    raw = str(text).encode("utf-16-le")
    lines = [
        f"{raw[e.offset * 2:(e.offset + e.length) * 2].decode('utf-16-le')} : <code>{e.custom_emoji_id}</code>"
        for e in entities
        if e.type == MessageEntityType.CUSTOM_EMOJI
    ]
    await message.reply_text(
        "\n".join(lines) or "Premium emoji wale message par reply karke /emojiid bhejo."
    )
