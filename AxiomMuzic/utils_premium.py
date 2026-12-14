"""Adds Telegram premium (custom) emoji to everything the BOT sends.

Telegram only accepts them if the bot owner has Telegram Premium.
Disable with PREMIUM_EMOJI=False.
"""
import inspect
import json
import logging
import os
import re

import config

LOG = logging.getLogger(__name__)
_PATH = os.path.join(os.path.dirname(__file__), "assets", "premium_emoji.json")

# Symbols used by this repo -> emoji available in the pack.
# Both sides must have the same UTF-16 length so entity offsets stay valid.
REPLACE = str.maketrans({"❖": "✨", "🥀": "🌹", "🌺": "🌸"})

MAX_ENTITIES = 100  # Telegram limit per message

with open(_PATH, encoding="utf-8") as f:
    # Change the index in v[0] to pick another animation for an emoji.
    EMOJI = {k: int(v[0]) for k, v in json.load(f).items() if v}

# The lookarounds skip emoji that are part of a bigger ZWJ / skin-tone sequence.
PATTERN = re.compile(
    "(?<!\u200d)(?:"
    + "|".join(re.escape(k) for k in sorted(EMOJI, key=len, reverse=True))
    + ")\ufe0f?(?![\u200d\U0001F3FB-\U0001F3FF])"
)


def _u16(text):
    return len(text.encode("utf-16-le")) // 2


def decorate(message, entities, raw):
    """Return (message, entities) with custom emoji entities added."""
    message = message.translate(REPLACE)
    entities = list(entities or [])
    skip = (
        raw.types.MessageEntityCode,
        raw.types.MessageEntityPre,
        raw.types.MessageEntityCustomEmoji,
    )
    blocked = [(e.offset, e.offset + e.length) for e in entities if isinstance(e, skip)]
    for match in PATTERN.finditer(message):
        if len(entities) >= MAX_ENTITIES:
            break
        start = _u16(message[: match.start()])
        length = _u16(match.group())
        if any(start < end and start + length > begin for begin, end in blocked):
            continue
        entities.append(
            raw.types.MessageEntityCustomEmoji(
                offset=start,
                length=length,
                document_id=EMOJI[match.group().replace("\ufe0f", "")],
            )
        )
    entities.sort(key=lambda e: e.offset)
    return message, entities or None


def _patch_text():
    from pyrogram import raw
    from pyrogram.parser import Parser

    original = Parser.parse

    async def parse(self, *args, **kwargs):
        result = await original(self, *args, **kwargs)
        # Only the bot account; assistant (user) accounts are left untouched.
        if not getattr(self.client, "bot_token", None):
            return result
        try:
            message, entities = decorate(result["message"], result["entities"], raw)
            return {**result, "message": message, "entities": entities}
        except Exception as error:  # never block sending a message
            LOG.warning("Premium emoji skipped: %s", error)
            return result

    Parser.parse = parse


def _patch_buttons():
    from pyrogram.types import InlineKeyboardButton

    original = InlineKeyboardButton.__init__
    signature = inspect.signature(original)
    if "icon_custom_emoji_id" not in signature.parameters:
        LOG.warning("This pyrogram version has no button icons; text emoji only.")
        return

    def __init__(self, *args, **kwargs):
        bound = signature.bind(self, *args, **kwargs)
        text = bound.arguments.get("text")
        if text and not bound.arguments.get("icon_custom_emoji_id"):
            text = text.translate(REPLACE)
            match = PATTERN.match(text)
            label = text[match.end():].strip() if match else ""
            if label:
                bound.arguments["text"] = label
                bound.arguments["icon_custom_emoji_id"] = str(
                    EMOJI[match.group().replace("\ufe0f", "")]
                )
        original(*bound.args, **bound.kwargs)

    InlineKeyboardButton.__init__ = __init__


def install():
    if not config.PREMIUM_EMOJI:
        return
    for patch in (_patch_text, _patch_buttons):
        try:
            patch()
        except Exception as error:
            LOG.warning("Premium emoji %s failed: %s", patch.__name__, error)
