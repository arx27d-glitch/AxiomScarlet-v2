"""Har button ko uske kaam ke hisaab se emoji deta hai.

Emoji badalna ho to RULES me badlo. Upar wali line pehle match hoti hai.
Premium version assets/premium_emoji.json se apne aap lagta hai.
"""
import json
import os
import re
import unicodedata

from pyrogram.types import InlineKeyboardButton

import config

PACK = os.path.join(os.path.dirname(__file__), "assets", "premium_emoji.json")

SMALL_CAPS = str.maketrans(
    "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡʏᴢꜱꜰ", "abcdefghijklmnopqrstuvwyzsf"
)

# Player controls ke premium emoji IDs. /emojiid se ID nikal kar yahan paste karo.
# Khaali chhoda to normal emoji dikhega.
PLAYER_ICONS = {
    "▶️": "5807414083388971488",
    "⏸️": "5807945302124012062",
    "⏭️": "5248995135781363257",
    "⏹️": "5807842691060341877",  # khaali ho to premium_emoji.json wala ⏹ lagega
}


def control_button(emoji, **kwargs):
    icon = PLAYER_ICONS.get(emoji)
    if not icon and emoji == "⏹️":
        with open(PACK, encoding="utf-8") as f:
            icon = (json.load(f).get("⏹") or [""])[0]
    if icon and config.PREMIUM_EMOJI:
        # "ㅤ" = invisible label, taaki button par sirf icon dikhe
        return InlineKeyboardButton("ㅤ", icon_custom_emoji_id=str(icon), **kwargs)
    return InlineKeyboardButton(emoji, **kwargs)


# Sirf symbol wale buttons
SYMBOLS = {
    "▷": "▶️", "II": "⏸", "‣‣I": "⏭", "▢": "⏹",
    "◁": "◀️", "«": "⬅️", "»": "➡️", "‹": "⬅️", "›": "➡️",
}

# (keywords, emoji) : label ya callback_data me dhoonda jata hai
RULES = [
    ("close|forceclose|cancel", "❌"),
    ("back", "⬅️"),
    ("next", "➡️"),
    ("resume", "▶️"), ("pause", "⏸"), ("skip", "⏭"), ("stop|end", "⏹"),
    ("replay|loop|shuffle", "💫"),
    ("speed|slow", "⚡"),
    ("seek|time|timer", "⏰"),
    ("thumb", "📷"),
    ("unmute", "🔔"), ("mute", "🔇"),
    ("video|vplay", "🎥"),
    ("audio|music|song|stream|play|playlist|playlists|queue|queued|track", "🎵"),
    ("live", "🔥"),
    ("download", "⏬"), ("upload", "⏫"),
    ("delete|remove|clear", "💣"),
    ("add|startgroup", "✨"),
    ("unban|approve|accept|yes|verify|done|enable", "✅"),
    ("ban|block|kick|deny|reject|no|disable", "🚫"),
    ("pin|unpin", "📌"),
    ("lang|language", "🌐"),
    ("mood", "🌈"),
    ("setting|settings|mode", "⚙️"),
    ("auth|admin|admins|sudo", "👑"),
    ("owner|dev|developer", "👑"),
    ("support|chat|group|whisper|message", "💬"),
    ("channel|update|updates|news", "🔔"),
    ("repo|source|github|link|url|paste|telegraph", "🔗"),
    ("help|commands|cmd", "❓"),
    ("ping|stats|system|bot", "🧠"),
    ("user|users|profile|info|id", "👤"),
    ("password|private", "🔒"),
    ("top|global", "🔝"),
    ("font|fonts|style", "🔤"),
    ("sticker|pack", "🎁"),
    ("game|couple", "🎮"),
]
RULES = [(re.compile(rf"(?<![a-z])(?:{k})(?![a-z])"), e) for k, e in RULES]

HAS_EMOJI = re.compile("[\U0001F000-\U0001FAFF✅❌⚡❤♥✨⭐❓‼⚠⛔⏫⏬⏰⏹⏸⏭▶◀⬅➡⚙☺↗✝❄☀✈]")


def _plain(text):
    return unicodedata.normalize("NFKC", str(text)).lower().translate(SMALL_CAPS)


def add_emoji(text, data=""):
    if not text:
        return text
    if text.strip() in SYMBOLS:
        return SYMBOLS[text.strip()]
    if HAS_EMOJI.search(text):
        return text
    # progress bar ko chhod do
    if "┊" in text:
        return text
    # pehle label, phir callback_data
    for source in (_plain(text), _plain(data).replace("_", " ")):
        for pattern, emoji in RULES:
            if pattern.search(source):
                return f"{emoji} {text}"
    return f"✨ {text}"


def install():
    original = InlineKeyboardButton.__init__

    def __init__(self, text, *args, **kwargs):
        data = kwargs.get("callback_data") or (args[0] if args else "") or kwargs.get("url") or ""
        if not kwargs.get("icon_custom_emoji_id"):
            text = add_emoji(text, data)
        original(self, text, *args, **kwargs)

    __init__.__signature__ = __import__("inspect").signature(original)
    InlineKeyboardButton.__init__ = __init__
