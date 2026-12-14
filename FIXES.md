# AxiomScarlet – Debug Report

Har file ka path **project root (AxiomScarlet-main/)** ke hisaab se hai. Same path par purani file replace karo.

## DELETE karo
| File | Kyun |
|---|---|
| `AxiomMuzic/plugins/tools/boost.py` | BACKDOOR: `/asshole` command bot token, MongoDB URI, session string hidden IDs ko bhejta tha |

## REPLACE karo (file -> root cause)
| # | File | Root cause | Fix |
|---|---|---|---|
| 1 | `AxiomMuzic/plugins/tools/reload.py` | BACKDOOR: `/pussy` command 2 hardcoded user IDs ko BOT_TOKEN, MONGO_DB_URI, STRING_SESSION bhejta tha | Command + secret variables hata diye |
| 2 | `AxiomMuzic/utils/database.py` | `booster` list me hex-escape se chhupaye IDs (8043760062, 6919199044) | List hata di |
| 3 | `AxiomMuzic/plugins/tools/gadd.py` | `/aba` ko `booster` IDs chalate the | Sirf `OWNER_ID` |
| 4 | `AxiomMuzic/plugins/tools/group.py` | `/math` me `eval(user_text)`: koi bhi user server par code chala sakta tha (RCE). `/spg` Telethon-style, broken + leaked Google API key | Safe arithmetic evaluator, `/spg` hata diya |
| 5 | `AxiomMuzic/plugins/tools/whisper.py` | Hardcoded ID 6691393517 kisi ki bhi whisper khol sakta tha; `Unauthorized` undefined | ID hata di, except fix |
| 6 | `AxiomMuzic/plugins/sudo/maanav.py` | Hardcoded ID 8903474030 ko har group me ban/promote power | `SUDOERS` |
| 7 | `AxiomMuzic/__init__.py` | `git()` har start par upstream repo fetch + `git reset --hard` karta hai: aapke fixes overwrite + backdoor wapas | `git()` disable |
| 8 | `AxiomMuzic/__main__.py` | `from AxiomMuzic import BANNED_USERS` fail hota tha, isliye banned users kabhi block nahi hote the | `from config import BANNED_USERS` |
| 9 | `AxiomMuzic/core/call.py` | `put_queue`, `InlineKeyboardButton`, `get_thumb` undefined; `_` use hone se pehle assign hota tha (autoplay hamesha toot-ta tha); invalid `_["..."]` key; `user_id=` me username | Imports, `_` upar, `gen_thumb`, `url=` button |
| 10 | `AxiomMuzic/misc.py` | `db` sirf `dbb()` ke andar bana tha; `if is_heroku:` hamesha True | `db = {}` module level, `is_heroku()` |
| 11 | `AxiomMuzic/core/userbot.py` | Assistant 2-5 `self.one.join_chat` use karte the | Sahi client |
| 12 | `AxiomMuzic/utils/decorators/language.py` | `app`, `SUPPORT_CHAT` undefined (maintenance mode me crash) | Imports |
| 13 | `AxiomMuzic/utils/errors.py` | `ANNIEBIN` undefined | `AxiomBin` |
| 14 | `AxiomMuzic/utils/inline/play.py` | `InlineKeyboardMarkup` import nahi | Import |
| 15 | `AxiomMuzic/utils/Maanav_ban.py` | `SUDO_USERS` undefined | `SUDOERS` |
| 16 | `AxiomMuzic/utils/maanavdb.py` | Typo `SUDORES` | `SUDOERS` |
| 17 | `AxiomMuzic/plugins/admins/callback.py` | `config` import nahi | `import config` |
| 18 | `AxiomMuzic/plugins/bot/help.py` | `enums` undefined | Import |
| 19 | `AxiomMuzic/plugins/bot/settings.py` | `SUDOERS` undefined | Import |
| 20 | `AxiomMuzic/plugins/tools/assistant.py` | `LOGGER` undefined, `LOGGER.error` galat | Import + `LOGGER(__name__)` |
| 21 | `AxiomMuzic/plugins/admins/unbanall.py` | Hardcoded `BOT_ID` (kisi aur ka bot) | `app.id` |
| 22 | `AxiomMuzic/mongo/afkdb.py`, `AxiomMuzic/plugins/tools/welcome.py` | Unused hex-obfuscated `PROCESS` list/import | Hata diya |
| 23 | `config.py` | Env missing ho to cryptic `TypeError` | Clear error message |
| 24 | `requirements.txt` | 3 pyrogram forks ek saath (conflict), `asyncio` PyPI package (Python break karta hai), `bard`, duplicates, `httpx` unpinned (youtube-search-python toot-ta hai) | Clean list, ek fork (`pyrotgfork`), `httpx<0.28` |

## Ye abhi bhi aapko karna hai
1. Pehle se deploy kiya tha to **BOT_TOKEN (BotFather /revoke), MongoDB password, STRING_SESSION (naya generate)** badlo: backdoor se leak ho chuke ho sakte hain.
2. Env var `UPSTREAM_REPO` apne repo ka set karo (default original author ka hai).
3. Hardcoded keys env me daalo: `config.py` (Spotify), `plugins/bot/groupsearch.py` (Google), `plugins/misc/movie.py` (TMDB), `plugins/tools/phone.py`, `plugins/tools/downloader.py`.
