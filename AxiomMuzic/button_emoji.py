"""Har button ko uske kaam ke hisaab se emoji deta hai.

Emoji badalna ho to RULES me badlo. Upar wali line pehle match hoti hai.
Premium version assets/premium_emoji.json se apne aap lagta hai.
"""
import re
import unicodedata

from pyrogram.types import InlineKeyboardButton

SMALL_CAPS = str.maketrans(
    "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡʏᴢꜱꜰ", "abcdefghijklmnopqrstuvwyzsf"
)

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
        original(self, add_emoji(text, data), *args, **kwargs)

    __init__.__signature__ = __import__("inspect").signature(original)
    InlineKeyboardButton.__init__ = __init__
