# ============================================================================
#  MI TEAM IMO SMS Bot - Golden & Silver Fire Edition
#  Powered by MI TEAM | Owner: SHAHID
# ============================================================================
BOT_WATERMARK = "MI TEAM IMO SMS | Golden & Silver Edition | Owner: SHAHID"
BOT_OWNER_NAME = "SHAHID"

import asyncio
import html
import io
import json
import os
import random
import re
import sqlite3
import string
import time
from datetime import datetime, timedelta

import httpx
import pyotp
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    Update,
)

try:
    from telegram import CopyTextButton
except Exception:
    CopyTextButton = None

from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ==================== CONFIG SECTION ====================

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9259495005:AAGyAGu5GEf_2LELcOxQcJ38wN-IGdig6Gw")
API_KEY = os.environ.get("API_KEY", "MIAHSMS_BCBC4F704326143849BBAC23")
BASE_URL = "https://miahsms.com/bot"

# ==================== ADMINS / GROUP ID / TELEGRAM LINKS ====================
ADMINS = [6985943036]
OTP_GROUP_ID = -1003826060902

SUPPORT_LINK = "https://t.me/Miteam_official786_bd"
DEVELOPER_LINK = "https://t.me/Miteam_official786_bd"
CHANNEL_LINK = "https://t.me/Miteam_official786_bd"
OTP_GROUP_LINK = "https://t.me/Otp_Mi_Team"
RANGE_GROUP_LINK = "https://t.me/Miteam_official786_bd"
PANEL_BOT_LINK = "https://t.me/vip_fast_otp_bot"

# ==================== DATABASE CONSTANTS ====================
DATABASE_FILE = "miahsms_database.db"
USER_DATA_FILE = "users"
PAID_SMS_FILE = "paid_sms"
STATS_FILE = "user_stats"
REFERRAL_DATA_FILE = "referral_data"
BANNED_USERS_FILE = "banned_users"
WITHDRAW_DATA_FILE = "withdraw_requests"
DATA_RANGE_FILE = "datarange"
ACTIVITY_LOGS_FILE = "activity_logs.json"
SITE_SETTINGS_FILE = "site_settings"
NUMBER_HISTORY_FILE = "number_history"
PROMO_CODES_FILE = "promo_codes"

# ==================== STYLISH BOLD FONT & GOLDEN/SILVER HELPERS ====================

def to_bold_sans(text: str) -> str:
    """ইংরেজি অক্ষর ও সংখ্যাকে স্টাইলিশ বোল্ড ফন্টে রূপান্তর করে"""
    out = []
    for ch in str(text):
        if "A" <= ch <= "Z":
            out.append(chr(0x1D5D4 + (ord(ch) - ord("A"))))
        elif "a" <= ch <= "z":
            out.append(chr(0x1D5EE + (ord(ch) - ord("a"))))
        elif "0" <= ch <= "9":
            out.append(chr(0x1D7EC + (ord(ch) - ord("0"))))
        else:
            out.append(ch)
    return "".join(out)


def style_bold_msg(text: str) -> str:
    """মেসেজের প্রতিটি লাইনকে স্টাইলিশ বোল্ড ফন্টে সাজায়"""
    lines = str(text).split("\n")
    styled_lines = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            styled_lines.append("")
        elif set(stripped) <= set("━═─✦✧•·| "):
            styled_lines.append(f"<b>{html.escape(line)}</b>")
        else:
            styled_lines.append(f"<b>{html.escape(to_bold_sans(line))}</b>")
    return "\n".join(styled_lines)


def gold_btn(text: str, **kwargs) -> InlineKeyboardButton:
    """গোল্ডেন স্টাইল ইনলাইন বাটন"""
    return InlineKeyboardButton(f"🟡✨ {to_bold_sans(text)}", **kwargs)


def silver_btn(text: str, **kwargs) -> InlineKeyboardButton:
    """সিলভার স্টাইল ইনলাইন বাটন"""
    return InlineKeyboardButton(f"⚪🥈 {to_bold_sans(text)}", **kwargs)


# ==================== WELCOME MESSAGE CONFIGURATION ====================
WELCOME_MESSAGE = """🟡👑 <b>ＭＩ ＴＥＡＭ · ＩＭＯ ＬＩＶＥ ＢＯＴ</b> 👑🟡
━━━━━━━━━━━━━━━━━━━━━━
⚪ <b>ＥＸＣＬＵＳＩＶＥ ＩＭＯ ＶＩＲＴＵＡＬ ＮＵＭＢＥＲ &amp; ＯＴＰ</b>
🟡 <b>ＰＯＷＥＲＥＤ ＢＹ ＭＩ ＴＥＡＭ</b> | 👑 <b>ＯＷＮＥＲ: ＳＨＡＨＩＤ</b>
━━━━━━━━━━━━━━━━━━━━━━
⚪ <b>ＮＯ ＬＯＧＩＮ ＯＲ ＲＥＧＩＳＴＲＡＴＩＯＮ ＮＥＥＤＥＤ</b>
🟡 <b>ＩＮＳＴＡＮＴ ＩＭＯ ＮＵＭＢＥＲ &amp; ＳＴＹＬＩＳＨ ＯＴＰ ＣＡＲＤ</b>
⚪ <b>ＦＡＳＴ ＢＡＬＡＮＣＥ &amp; ＳＭＯＯＴＨ ＷＩＴＨＤＲＡＷ</b>
🟡 <b>ＷＯＲＬＤＷＩＤＥ ＩＭＯ ＲＡＮＧＥＳ</b>
━━━━━━━━━━━━━━━━━━━━━━
🔥 <b>ＴＡＰ Ａ ＢＵＴＴＯＮ ＢＥＬＯＷ ＴＯ ＳＴＡＲＴ</b> 👇"""

MENU_PROMPT_MESSAGE = """━━━━━━━━━━━━━━━━━━━━━━
🟡 <b>ＳＥＬＥＣＴ ＡＮ ＯＰＴＩＯＮ ＦＲＯＭ ＴＨＥ ＭＥＮＵ ＢＥＬＯＷ</b> ⚪
━━━━━━━━━━━━━━━━━━━━━━"""

WELCOME_MESSAGE_BN = """🟡👑 <b>ＭＩ ＴＥＡＭ · ইমো ওটিপি বট</b> 👑🟡
━━━━━━━━━━━━━━━━━━━━━━
⚪ <b>এক্সক্লুসিভ ইমো ভার্চুয়াল নাম্বার ও ওটিপি</b>
🟡 <b>পাওয়ার্ড বাই ＭＩ ＴＥＡＭ</b> | 👑 <b>ওনার: ＳＨＡＨＩＤ</b>
━━━━━━━━━━━━━━━━━━━━━━
⚪ <b>কোনো লগইন বা রেজিস্ট্রেশন লাগবে না</b>
🟡 <b>সাথে সাথে ইমো নাম্বার ও স্টাইলিশ ওটিপি কার্ড</b>
⚪ <b>সহজ ব্যালেন্স ও দ্রুত উইথড্র সুবিধা</b>
🟡 <b>বিশ্বব্যাপী ইমো রেঞ্জ</b>
━━━━━━━━━━━━━━━━━━━━━━
🔥 <b>শুরু করুন এখনই! নিচের বাটন থেকে বেছে নিন</b> 👇"""

MENU_PROMPT_MESSAGE_BN = """━━━━━━━━━━━━━━━━━━━━━━
🟡 <b>নিচের মেনু থেকে আপনার প্রয়োজনীয় অপশন বেছে নিন</b> ⚪
━━━━━━━━━━━━━━━━━━━━━━"""


def is_imo_service_name(sid: str) -> bool:
    """শুধু IMO সার্ভিস শনাক্ত করে"""
    s = str(sid or "").strip().lower()
    return "imo" in s


def filter_only_imo_services(services):
    """অন্য সব অ্যাপ/সার্ভিস বাদ দিয়ে শুধু IMO সার্ভিস রাখে"""
    disabled = set(get_disabled_services())
    filtered = []
    for svc in (services or []):
        sid = str(svc.get("sid", "")).strip()
        if sid in disabled:
            continue
        if is_imo_service_name(sid):
            filtered.append(svc)
    return filtered


async def get_user_avatar_file_id(bot, uid: int):
    """ইউজারের লেটেস্ট টেলিগ্রাম প্রোফাইল ছবির file_id নিয়ে আসে"""
    try:
        photos = await bot.get_user_profile_photos(user_id=int(uid), limit=1)
        if photos and photos.total_count > 0 and photos.photos:
            return photos.photos[0][-1].file_id
    except Exception:
        pass
    return None


async def send_styled_otp_card(
    bot,
    chat_id,
    target_uid,
    flag: str,
    country_name: str,
    clean_num: str,
    otp_code: str,
    full_sms: str,
    range_info: str = "",
    elapsed_sec=None,
    reward_text: str = "",
    reply_markup=None,
    is_group: bool = False,
):
    """ইউজারের ছবি সহ স্টাইলিশ বোল্ড ফন্টে IMO OTP কার্ড পাঠায়"""
    styled_otp = to_bold_sans(otp_code) if otp_code and otp_code != "N/A" else "N/A"
    safe_otp = html.escape(str(otp_code))
    safe_styled_otp = html.escape(styled_otp)
    safe_sms = html.escape(to_bold_sans(str(full_sms)))
    safe_range = html.escape(to_bold_sans(str(range_info or "IMO-LIVE")))
    display_num = f"+{mask_number(clean_num)}" if is_group else f"+{clean_num}"

    speed_line = f"\n⚡ <b>ＳＰＥＥＤ:</b> <code>{elapsed_sec}s</code>" if elapsed_sec is not None else ""
    user_line = f"\n👤 <b>ＵＳＥＲ:</b> {format_user_identity(target_uid)}" if is_group else ""
    reward_line = f"\n\n{reward_text}" if reward_text else ""

    card_text = (
        f"🟡💎 <b>ＭＩ ＴＥＡＭ · ＩＭＯ ＬＩＶＥ ＯＴＰ</b> 💎⚪{speed_line}\n"
        f"╔══════════════════════════╗\n"
        f"║  🟡 <b>ＡＰＰ:</b> <code>IMO</code>\n"
        f"║  {flag} <b>ＣＯＵＮＴＲＹ:</b> <code>{html.escape(to_bold_sans(country_name))}</code>\n"
        f"║  ⚪ <b>ＲＡＮＧＥ:</b> <code>{safe_range}</code>\n"
        f"║  🟡 <b>ＮＵＭＢＥＲ:</b> <code>{display_num}</code>\n"
        f"╚══════════════════════════╝{user_line}\n\n"
        f"🔐 <b>ＯＴＰ ＣＯＤＥ:</b> <b>{safe_styled_otp}</b>  (<code>{safe_otp}</code>)\n"
        f"<blockquote>📩 <b>ＳＭＳ:</b>\n<b>{safe_sms}</b></blockquote>"
        f"{reward_line}"
    )

    photo_id = await get_user_avatar_file_id(bot, target_uid)
    if photo_id:
        try:
            await bot.send_photo(
                chat_id=chat_id,
                photo=photo_id,
                caption=card_text,
                parse_mode="HTML",
                reply_markup=reply_markup,
            )
            return
        except Exception:
            pass

    await bot.send_message(
        chat_id=chat_id,
        text=card_text,
        parse_mode="HTML",
        reply_markup=reply_markup,
        disable_web_page_preview=True,
    )


def build_imo_number_card(flag: str, country_name: str, range_text: str, num: str, otp=None, sms=None):
    """গোল্ড ও সিলভার ফ্রেমে স্টাইলিশ বোল্ড IMO নাম্বার কার্ড"""
    otp_part = ""
    if otp:
        otp_part = f"\n🔐 <b>ＩＮＳＴＡＮＴ ＯＴＰ:</b> <b>{html.escape(to_bold_sans(otp))}</b> (<code>{html.escape(str(otp))}</code>)"
    sms_part = f"\n<blockquote>📩 <b>{html.escape(to_bold_sans(str(sms)))}</b></blockquote>" if sms else ""

    return (
        f"🟡⚡ <b>ＭＩ ＴＥＡＭ · ＩＭＯ ＮＵＭＢＥＲ ＲＥＡＤＹ</b> ⚡⚪\n"
        f"┏━━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🟡 <b>ＳＥＲＶＩＣＥ:</b> <code>IMO ONLY</code>\n"
        f"┃  {flag} <b>ＣＯＵＮＴＲＹ:</b> <code>{html.escape(to_bold_sans(country_name))}</code>\n"
        f"┃  ⚪ <b>ＲＡＮＧＥ:</b> <code>{html.escape(to_bold_sans(str(range_text)))}</code>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📞 <b>ＮＵＭＢＥＲ:</b> <code>+{html.escape(str(num))}</code>"
        f"{otp_part}{sms_part}\n\n"
        f"⏳ <b>ＷＡＩＴＩＮＧ ＦＯＲ ＬＩＶＥ ＩＭＯ ＯＴＰ...</b>"
    )


# ==================== MULTI-LANGUAGE CONFIGURATION ====================
DEFAULT_LANG = "en"

TEXTS = {
    "en": {
        "welcome": WELCOME_MESSAGE,
        "menu_prompt": MENU_PROMPT_MESSAGE,
        "btn_get_number": "🟡 𝗚𝗘𝗧 𝗜𝗠𝗢 𝗡𝗨𝗠𝗕𝗘𝗥",
        "btn_hot_ranges": "⚪ 𝗛𝗢𝗧 𝗜𝗠𝗢 𝗥𝗔𝗡𝗚𝗘𝗦",
        "btn_search_otp": "🟡 𝗦𝗘𝗔𝗥𝗖𝗛 𝗢𝗧𝗣",
        "btn_2fa": "⚪ 𝗚𝗘𝗧 𝟮𝗙𝗔",
        "btn_balance": "🟡 𝗕𝗔𝗟𝗔𝗡𝗖𝗘",
        "btn_my_numbers": "⚪ 𝗠𝗬 𝗡𝗨𝗠𝗕𝗘𝗥𝗦",
        "btn_my_withdraws": "🟡 𝗠𝗬 𝗪𝗜𝗧𝗛𝗗𝗥𝗔𝗪𝗦",
        "btn_promo": "⚪ 𝗣𝗥𝗢𝗠𝗢 𝗖𝗢𝗗𝗘",
        "btn_refer": "🟡 𝗥𝗘𝗙𝗘𝗥 𝗔𝗡𝗗 𝗘𝗔𝗥𝗡",
        "btn_profile": "⚪ 𝗣𝗥𝗢𝗙𝗜𝗟𝗘",
        "btn_leaderboard": "🟡 𝗟𝗘𝗔𝗗𝗘𝗥𝗕𝗢𝗔𝗥𝗗",
        "btn_support": "⚪ 𝗦𝗨𝗣𝗣𝗢𝗥𝗧",
        "btn_traffic": "🟡 𝗜𝗠𝗢 𝗧𝗥𝗔𝗙𝗙𝗜𝗖",
        "btn_admin_panel": "👑 𝗔𝗗𝗠𝗜𝗡 𝗣𝗔𝗡𝗘𝗟 👑",
        "banned": "🚫 <b>ＹＯＵ ＡＲＥ ＢＡＮＮＥＤ</b> 🚫",
        "maintenance": "🛠️ <b>ＢＯＴ ＵＮＤＥＲ ＭＡＩＮＴＥＮＡＮＣＥ</b>\n\n<blockquote>⚙️ <b>ＳＹＳＴＥＭ ＩＳ ＢＥＩＮＧ ＵＰＧＲＡＤＥＤ ＢＹ ＭＩ ＴＥＡＭ.</b>\n⏳ <b>ＰＬＥＡＳＥ ＴＲＹ ＡＧＡＩＮ ＳＨＯＲＴＬＹ!</b></blockquote>",
        "support_text": "💬 <b>ＳＵＰＰＯＲＴ &amp; ＬＩＮＫＳ</b> 🎧\n\n<b>ＴＡＰ Ａ ＢＵＴＴＯＮ ＢＥＬＯＷ ＴＯ ＣＯＮＮＥＣＴ</b> 📩",
        "btn_support_inline": "SUPPORT",
        "btn_developer": "DEVELOPER",
        "btn_active_range": "ACTIVE IMO RANGE",
        "search_otp_prompt": "🔍 <b>ＥＮＴＥＲ ＴＨＥ ＩＭＯ ＮＵＭＢＥＲ ＴＯ ＳＥＡＲＣＨ ＯＴＰ:</b>",
        "balance_title": "💰 <b>ＹＯＵＲ ＣＵＲＲＥＮＴ ＢＡＬＡＮＣＥ</b>",
        "balance_total": "ＴＯＴＡＬ",
        "btn_withdraw": "WITHDRAW",
        "profile_title": "👤 <b>ＹＯＵＲ ＰＲＯＦＩＬＥ</b>",
        "profile_name": "Ｎａｍｅ",
        "profile_username": "ＵＳＥＲＮＡＭＥ",
        "profile_id": "ＴＥＬＥＧＲＡＭ ＩＤ",
        "profile_balance": "ＢＡＬＡＮＣＥ",
        "profile_success_rate": "ＳＵＣＣＥＳＳ ＲＡＴＥ",
        "profile_today": "ＴＯＤＡＹ",
        "profile_7d": "ＬＡＳＴ ７ ＤＡＹＳ",
        "profile_all": "ＡＬＬ ＴＩＭＥ",
        "profile_numbers": "ＮＵＭＢＥＲＳ",
        "profile_otps": "ＯＴＰＳ",
        "no_username": "Ｎｏ ｕｓｅｒｎａｍｅ",
        "btn_language": "LANGUAGE",
        "lang_select_prompt": "🌐 <b>ＳＥＬＥＣＴ ＬＡＮＧＵＡＧＥ</b>\n\n<b>ＣＨＯＯＳＥ ＹＯＵＲ ＰＲＥＦＥＲＲＥＤ ＬＡＮＧＵＡＧＥ ＢＥＬＯＷ:</b>",
        "btn_lang_en": "English",
        "btn_lang_bn": "বাংলা",
        "lang_changed": "✅ <b>ＬＡＮＧＵＡＧＥ ＣＨＡＮＧＥＤ ＴＯ ＥＮＧＬＩＳＨ.</b>",
    },
    "bn": {
        "welcome": WELCOME_MESSAGE_BN,
        "menu_prompt": MENU_PROMPT_MESSAGE_BN,
        "btn_get_number": "🟡 ইমো নাম্বার নিন",
        "btn_hot_ranges": "⚪ হট ইমো রেঞ্জ",
        "btn_search_otp": "🟡 ওটিপি খুঁজুন",
        "btn_2fa": "⚪ 2FA কোড",
        "btn_balance": "🟡 ব্যালেন্স",
        "btn_my_numbers": "⚪ আমার নাম্বার",
        "btn_my_withdraws": "🟡 উইথড্র হিস্ট্রি",
        "btn_promo": "⚪ প্রোমো কোড",
        "btn_refer": "🟡 রেফার ও আয়",
        "btn_profile": "⚪ প্রোফাইল",
        "btn_leaderboard": "🟡 লিডারবোর্ড",
        "btn_support": "⚪ সাপোর্ট",
        "btn_traffic": "🟡 ইমো ট্রাফিক",
        "btn_admin_panel": "👑 অ্যাডমিন প্যানেল 👑",
        "banned": "🚫 <b>আপনাকে ব্যান করা হয়েছে</b> 🚫",
        "maintenance": "🛠️ <b>বট মেইনটেন্যান্সে আছে</b>\n\n<blockquote>⚙️ <b>ＭＩ ＴＥＡＭ সিস্টেম আপডেট করছে।</b>\n⏳ <b>কিছুক্ষণ পর আবার চেষ্টা করুন!</b></blockquote>",
        "support_text": "💬 <b>সাপোর্ট ও প্রয়োজনীয় লিংক</b> 🎧\n\n<b>যোগাযোগ করতে নিচের বাটনে চাপুন</b> 📩",
        "btn_support_inline": "সাপোর্ট",
        "btn_developer": "ডেভেলপার",
        "btn_active_range": "লাইভ ইমো রেঞ্জ",
        "search_otp_prompt": "🔍 <b>যে ইমো নাম্বারের ওটিপি খুঁজবেন সেটি লিখুন:</b>",
        "balance_title": "💰 <b>আপনার বর্তমান ব্যালেন্স</b>",
        "balance_total": "মোট",
        "btn_withdraw": "উইথড্র",
        "profile_title": "👤 <b>আপনার প্রোফাইল</b>",
        "profile_name": "নাম",
        "profile_username": "ইউজারনেম",
        "profile_id": "টেলিগ্রাম আইডি",
        "profile_balance": "ব্যালেন্স",
        "profile_success_rate": "সাকসেস রেট",
        "profile_today": "আজকের",
        "profile_7d": "গত ৭ দিন",
        "profile_all": "সর্বমোট",
        "profile_numbers": "নাম্বার",
        "profile_otps": "ওটিপি",
        "no_username": "ইউজারনেম নেই",
        "btn_language": "ভাষা",
        "lang_select_prompt": "🌐 <b>ভাষা নির্বাচন করুন</b>\n\n<b>আপনার পছন্দের ভাষা বেছে নিন:</b>",
        "btn_lang_en": "English",
        "btn_lang_bn": "বাংলা",
        "lang_changed": "✅ <b>ভাষা বাংলা করা হয়েছে।</b>",
    },
}


# ==================== MATRIX START ANIMATION ====================

async def play_matrix_start_animation(update: Update):
    """MI TEAM OWNER SHAHID গোল্ড-সিলভার ম্যাট্রিক্স স্টার্ট অ্যানিমেশন"""
    frames = [
        (
            "<code>🟡010110 MI TEAM IMO 101101⚪\n"
            "110010 OWNER: SHAHID 01\n"
            "001101 IGNITING ENGINE... 10</code>"
        ),
        (
            "<code>🟡▓▒░ ＭＩ ＴＥＡＭ · ＩＭＯ ░▒▓⚪\n"
            "▓▒░ ＯＷＮＥＲ : ＳＨＡＨＩＤ ░▒▓\n"
            "101011 GOLD &amp; SILVER LOCKED... ✨</code>"
        ),
        (
            "╔══════════════════════╗\n"
            "║  🟡 <b>ＭＩ ＴＥＡＭ ＩＭＯ</b> ⚪  ║\n"
            "║  👑 <b>ＯＷＮＥＲ: ＳＨＡＨＩＤ</b>   ║\n"
            "╚══════════════════════╝\n"
            "<code>[██████████] 100% READY</code>"
        ),
    ]
    msg = None
    try:
        msg = await update.message.reply_text(frames[0], parse_mode="HTML")
        for frame in frames[1:]:
            await asyncio.sleep(0.35)
            await msg.edit_text(frame, parse_mode="HTML")
        await asyncio.sleep(0.25)
        await msg.delete()
    except Exception:
        pass


# ==================== COOLDOWN / SPAM GUARD ====================

_last_action_ts = {}
ACTION_COOLDOWN_SEC = 1.2


def is_rate_limited(uid: int) -> bool:
    if is_admin(uid):
        return False
    now = time.monotonic()
    prev = _last_action_ts.get(uid, 0.0)
    if now - prev < ACTION_COOLDOWN_SEC:
        return True
    _last_action_ts[uid] = now
    return False


# ==================== OTP RATE & REFER CONFIGURATION ====================
DEFAULT_OTP_RATE = 0.50
DEFAULT_REFERRAL_BONUS = 0.50
DEFAULT_REF_COMMISSION = 0.01


def get_otp_rate():
    settings = load_data(SITE_SETTINGS_FILE)
    try:
        rate = float(settings.get("otp_rate", DEFAULT_OTP_RATE))
        return rate if rate > 0 else DEFAULT_OTP_RATE
    except (TypeError, ValueError):
        return DEFAULT_OTP_RATE


def set_otp_rate(rate):
    settings = load_data(SITE_SETTINGS_FILE)
    settings["otp_rate"] = float(rate)
    save_data(settings, SITE_SETTINGS_FILE)


def _ref_setting(key, default):
    try:
        v = float(load_data(SITE_SETTINGS_FILE).get(key, default))
        return v if v >= 0 else default
    except (TypeError, ValueError):
        return default


def set_ref_setting(key, value):
    settings = load_data(SITE_SETTINGS_FILE)
    settings[key] = float(value)
    save_data(settings, SITE_SETTINGS_FILE)


def get_referral_bonus():
    return _ref_setting("referral_bonus", DEFAULT_REFERRAL_BONUS)


def get_ref_commission():
    return _ref_setting("ref_commission", DEFAULT_REF_COMMISSION)


def is_ref_commission_on():
    return get_switch("ref_commission", False)


def calc_ref_commission():
    return round(get_ref_commission(), 4)


def is_maintenance_on():
    return get_switch("maintenance_mode", False)


def set_maintenance_on(enabled: bool):
    set_switch("maintenance_mode", bool(enabled))


# ==================== SERVICE & BUTTON TOGGLES ====================
def get_disabled_services():
    _get_db_connection()
    return [n[4:] for n, s in _SWITCH_CACHE.items() if n.startswith("svc_") and s == "OFF"]


def is_service_enabled(sid):
    return get_switch("svc_" + str(sid), True)


def set_service_enabled(sid, enabled):
    set_switch("svc_" + str(sid), enabled)


DEFAULT_BUTTON_FLAGS = {
    "btn_hot_ranges": True,
    "btn_search_otp": True,
    "btn_2fa": True,
    "btn_my_numbers": True,
    "btn_my_withdraws": True,
    "btn_promo": True,
    "btn_leaderboard": True,
    "btn_profile": True,
    "btn_support": True,
    "btn_traffic": True,
}

BUTTON_FLAG_LABELS = {
    "btn_hot_ranges": "HOT IMO RANGES",
    "btn_search_otp": "SEARCH OTP",
    "btn_2fa": "GET 2FA",
    "btn_my_numbers": "MY NUMBERS",
    "btn_my_withdraws": "MY WITHDRAWS",
    "btn_promo": "PROMO CODE",
    "btn_leaderboard": "LEADERBOARD",
    "btn_profile": "PROFILE",
    "btn_support": "SUPPORT",
    "btn_traffic": "IMO TRAFFIC",
}


def get_button_flags():
    return {k: get_switch(k, d) for k, d in DEFAULT_BUTTON_FLAGS.items()}


def is_button_enabled(key):
    return get_switch(key, DEFAULT_BUTTON_FLAGS.get(key, True))


def set_button_enabled(key, enabled):
    set_switch(key, enabled)


def is_old_number_delete_on():
    return get_switch("old_number_delete", False)


def set_old_number_delete(enabled):
    set_switch("old_number_delete", enabled)


def is_number_template_v2_on():
    return get_switch("number_template_v2", True)


def set_number_template_v2(enabled):
    set_switch("number_template_v2", enabled)


def build_number_text_v2(flag, num=None, otp=None, sms=None, range_text="", country_name=""):
    if range_text or country_name:
        return build_imo_number_card(
            flag=flag,
            country_name=country_name or "IMO Country",
            range_text=range_text or "IMO-RANGE",
            num=num or "",
            otp=otp,
            sms=sms,
        )
    text = f"🟡{flag} <b>ＭＩ ＴＥＡＭ · ＩＭＯ ＮＵＭＢＥＲ</b>"
    if num:
        text += f"\n<code>+{html.escape(str(num))}</code>"
    if otp:
        text += f"\n🔐 <b>{html.escape(to_bold_sans(otp))}</b> (<code>{html.escape(str(otp))}</code>)"
    if sms:
        text += f"\n📩 <b>{html.escape(to_bold_sans(str(sms)))}</b>"
    return text


def build_otp_keyboard_v2(otp):
    otp = str(otp or "").strip()
    if CopyTextButton is None or not otp or otp == "N/A":
        return None
    return InlineKeyboardMarkup([
        [gold_btn(f"COPY OTP: {otp}", copy_text=CopyTextButton(text=otp))]
    ])


def build_number_keyboard(num=None, v2=False, flag="", sid=""):
    new_btn = gold_btn("NEW IMO NUMBER", callback_data="same_range")
    grp_btn = silver_btn("OTP GROUP", url=OTP_GROUP_LINK)
    if not v2:
        return InlineKeyboardMarkup([[new_btn], [grp_btn]])

    rows = []
    if sid:
        rows.append([gold_btn(f"{sid} ONLY", callback_data="noop_svc")])
    if num:
        label = f"{flag} +{num}".strip()
        if CopyTextButton is not None:
            rows.append([silver_btn(f"COPY {label}", copy_text=CopyTextButton(text=f"+{num}"))])
        else:
            rows.append([silver_btn(f"COPY {label}", callback_data=f"copy_text_+{num}")])
    rows.append([gold_btn("CHANGE COUNTRY", callback_data="change_country")])
    rows.append([new_btn, grp_btn])
    return InlineKeyboardMarkup(rows)


# ==================== WITHDRAW CONFIGURATION ====================
DEFAULT_MIN_WITHDRAW = 50
BDT_TO_USD_RATE = 125
MAX_WITHDRAW = 10000

DEFAULT_PAYMENT_FLAGS = {
    "pm_bkash": True,
    "pm_nagad": True,
    "pm_rocket": True,
    "pm_binance": True,
}

PAYMENT_METHOD_LABELS = {
    "pm_bkash": "🟡 BKASH",
    "pm_nagad": "⚪ NAGAD",
    "pm_rocket": "🟡 ROCKET",
    "pm_binance": "⚪ BINANCE",
}

PAYMENT_METHOD_NAMES = {
    "pm_bkash": "BKASH",
    "pm_nagad": "NAGAD",
    "pm_rocket": "ROCKET",
    "pm_binance": "BINANCE",
}


def get_payment_flags():
    return {k: get_switch(k, d) for k, d in DEFAULT_PAYMENT_FLAGS.items()}


def is_payment_method_enabled(key):
    return get_switch(key, DEFAULT_PAYMENT_FLAGS.get(key, True))


def set_payment_method_enabled(key, enabled):
    set_switch(key, enabled)


def get_min_withdraw_map():
    settings = load_data(SITE_SETTINGS_FILE)
    raw = settings.get("min_withdraw")
    raw = raw if isinstance(raw, dict) else {}
    result = {}
    for key in PAYMENT_METHOD_LABELS:
        try:
            amount = float(raw.get(key, DEFAULT_MIN_WITHDRAW))
            result[key] = amount if amount > 0 else DEFAULT_MIN_WITHDRAW
        except (TypeError, ValueError):
            result[key] = DEFAULT_MIN_WITHDRAW
    return result


def get_min_withdraw(key=None):
    amounts = get_min_withdraw_map()
    if key is None:
        enabled = [amounts[k] for k in amounts if is_payment_method_enabled(k)]
        return min(enabled) if enabled else DEFAULT_MIN_WITHDRAW
    return amounts.get(key, DEFAULT_MIN_WITHDRAW)


def set_min_withdraw(key, amount):
    settings = load_data(SITE_SETTINGS_FILE)
    raw = settings.get("min_withdraw")
    raw = dict(raw) if isinstance(raw, dict) else {}
    raw[key] = float(amount)
    settings["min_withdraw"] = raw
    save_data(settings, SITE_SETTINGS_FILE)


request_queue = None
balance_lock = None
otp_credit_lock = None


def _get_queue() -> asyncio.Queue:
    global request_queue
    if request_queue is None:
        request_queue = asyncio.Queue()
    return request_queue


def _get_balance_lock() -> asyncio.Lock:
    global balance_lock
    if balance_lock is None:
        balance_lock = asyncio.Lock()
    return balance_lock


def _get_otp_lock() -> asyncio.Lock:
    global otp_credit_lock
    if otp_credit_lock is None:
        otp_credit_lock = asyncio.Lock()
    return otp_credit_lock


client_async = httpx.AsyncClient(
    timeout=httpx.Timeout(connect=5.0, read=10.0, write=5.0, pool=5.0),
    headers={"X-API-Key": API_KEY},
    limits=httpx.Limits(max_connections=20, max_keepalive_connections=5),
)

active_numbers = {}
last_range = {}
last_service = {}
CHECK_INTERVAL = 3.0
IDLE_CHECK_INTERVAL = 8.0

# ==================== LIVEACCESS CACHE ====================
_liveaccess_cache = {"services": []}
LIVEACCESS_REFRESH_INTERVAL = 60


async def _do_liveaccess_fetch():
    global _liveaccess_cache
    try:
        r = await client_async.get(f"{BASE_URL}/api/liveaccess")
        data = r.json()
        if data.get("status") == "ok":
            svcs = data.get("services", [])
            if svcs:
                _liveaccess_cache["services"] = svcs
                print(f"[liveaccess] cache updated — {len(svcs)} service(s)")
    except Exception as e:
        print(f"[liveaccess] fetch error: {e}")


async def liveaccess_refresh_loop():
    while True:
        await _do_liveaccess_fetch()
        await asyncio.sleep(LIVEACCESS_REFRESH_INTERVAL)


def get_cached_services():
    return filter_only_imo_services(_liveaccess_cache["services"])


def is_admin(user_id):
    return user_id in ADMINS


# ==================== UNIFIED SQLITE DATABASE ====================
_DB_SECTION_DEFAULTS = {
    BANNED_USERS_FILE: [],
    NUMBER_HISTORY_FILE: {},
    PROMO_CODES_FILE: {},
}

_DB_CONN = None
_DB_CACHE = {}
_SWITCH_CACHE = {}


def get_switch(name, default=False):
    _get_db_connection()
    state = _SWITCH_CACHE.get(name)
    if state is None:
        return bool(default)
    return state == "ON"


def set_switch(name, on):
    conn = _get_db_connection()
    state = "ON" if on else "OFF"
    if _SWITCH_CACHE.get(name) == state:
        return
    conn.execute(
        "INSERT INTO switches (name, state) VALUES (?, ?) "
        "ON CONFLICT(name) DO UPDATE SET state = excluded.state",
        (name, state),
    )
    conn.commit()
    _SWITCH_CACHE[name] = state


def _migrate_switches(conn):
    for name, state in conn.execute("SELECT name, state FROM switches"):
        _SWITCH_CACHE[name] = state

    def put(name, on):
        if name not in _SWITCH_CACHE:
            set_switch(name, on)

    settings = load_data(SITE_SETTINGS_FILE)
    changed = False
    for key in ("button_flags", "payment_flags"):
        old = settings.pop(key, None)
        changed = True if old is not None else changed
        if isinstance(old, dict):
            for k, v in old.items():
                put(k, bool(v))
    old = settings.pop("disabled_services", None)
    changed = True if old is not None else changed
    if isinstance(old, list):
        for sid in old:
            put("svc_" + str(sid), False)
    for key in ("old_number_delete", "number_template_v2", "maintenance_mode"):
        if key in settings:
            put(key, bool(settings.pop(key)))
            changed = True
    if changed:
        save_data(settings, SITE_SETTINGS_FILE)

    for k, d in DEFAULT_BUTTON_FLAGS.items():
        put(k, d)
    for k, d in DEFAULT_PAYMENT_FLAGS.items():
        put(k, d)
    put("old_number_delete", False)
    put("number_template_v2", True)
    put("maintenance_mode", False)


def _get_db_connection():
    global _DB_CONN
    if _DB_CONN is None:
        conn = sqlite3.connect(DATABASE_FILE, timeout=15.0, check_same_thread=False)
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
            conn.execute("PRAGMA synchronous=FULL")
        except Exception:
            pass
        conn.execute(
            "CREATE TABLE IF NOT EXISTS sections ("
            "  section TEXT PRIMARY KEY,"
            "  data TEXT NOT NULL"
            ")"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS switches ("
            "  name TEXT PRIMARY KEY,"
            "  state TEXT NOT NULL CHECK (state IN ('ON','OFF'))"
            ")"
        )
        conn.commit()
        _DB_CONN = conn
        _migrate_switches(conn)
        try:
            if os.path.exists(ACTIVITY_LOGS_FILE):
                os.remove(ACTIVITY_LOGS_FILE)
        except OSError:
            pass
    return _DB_CONN


def load_data(section=USER_DATA_FILE):
    if section == ACTIVITY_LOGS_FILE:
        return []

    default = _DB_SECTION_DEFAULTS.get(section, {})
    text = _DB_CACHE.get(section)
    if text is None:
        conn = _get_db_connection()
        row = conn.execute("SELECT data FROM sections WHERE section = ?", (section,)).fetchone()
        if row is None:
            return default
        text = row[0]
        _DB_CACHE[section] = text
    try:
        value = json.loads(text)
    except Exception:
        return default
    return value if isinstance(value, type(default)) else default


def save_data(data, section=USER_DATA_FILE):
    text = json.dumps(data)
    if _DB_CACHE.get(section) == text:
        return
    conn = _get_db_connection()
    conn.execute(
        "INSERT INTO sections (section, data) VALUES (?, ?) "
        "ON CONFLICT(section) DO UPDATE SET data = excluded.data",
        (section, text),
    )
    conn.commit()
    _DB_CACHE[section] = text


# ==================== NUMBER HISTORY & PROMO HELPERS ====================

def record_user_number_history(uid, number, range_text, otp=None):
    uid_str = str(uid)
    clean = normalize_number(number)
    hist = load_data(NUMBER_HISTORY_FILE)
    items = hist.get(uid_str, [])
    updated = False
    for item in items:
        if item.get("number") == clean:
            if otp:
                item["otp"] = str(otp)
                item["status"] = "OTP Received"
            updated = True
            break
    if not updated:
        items.insert(0, {
            "number": clean,
            "range": range_text,
            "otp": str(otp) if otp else None,
            "status": "OTP Received" if otp else "Waiting",
            "time": datetime.now().strftime("%d/%m %H:%M"),
        })
    hist[uid_str] = items[:20]
    save_data(hist, NUMBER_HISTORY_FILE)


def get_user_number_history(uid):
    hist = load_data(NUMBER_HISTORY_FILE)
    return hist.get(str(uid), [])


def create_promo_code(code: str, reward: float, max_uses: int = 50):
    code_u = code.strip().upper()
    promos = load_data(PROMO_CODES_FILE)
    promos[code_u] = {
        "reward": round(float(reward), 2),
        "max_uses": int(max_uses),
        "used_by": [],
    }
    save_data(promos, PROMO_CODES_FILE)
    return promos[code_u]


async def redeem_promo_code(uid: int, code: str):
    code_u = code.strip().upper()
    uid_str = str(uid)
    async with _get_balance_lock():
        promos = load_data(PROMO_CODES_FILE)
        p = promos.get(code_u)
        if not p:
            return False, "❌ <b>ＩＮＶＡＬＩＤ ＰＲＯＭＯ ＣＯＤＥ!</b>"
        if uid_str in p.get("used_by", []):
            return False, "⚠️ <b>ＹＯＵ ＨＡＶＥ ＡＬＲＥＡＤＹ ＲＥＤＥＥＭＥＤ ＴＨＩＳ ＰＲＯＭＯ ＣＯＤＥ!</b>"
        if len(p.get("used_by", [])) >= int(p.get("max_uses", 0)):
            return False, "❌ <b>ＴＨＩＳ ＰＲＯＭＯ ＣＯＤＥ ＵＳＡＧＥ ＬＩＭＩＴ ＨＡＳ ＢＥＥＮ ＲＥＡＣＨＥＤ!</b>"
        p.setdefault("used_by", []).append(uid_str)
        save_data(promos, PROMO_CODES_FILE)
        reward = float(p["reward"])
    new_bal = await update_db_balance(uid, reward)
    return True, (
        f"✅ <b>ＰＲＯＭＯ</b> <code>{html.escape(code_u)}</code> <b>ＲＥＤＥＥＭＥＤ!</b>\n"
        f"💰 <b>ＡＤＤＥＤ:</b> <b>{format_balance(reward)} BDT</b>\n"
        f"💵 <b>ＢＡＬＡＮＣＥ:</b> <b>{format_balance(new_bal)} BDT</b>"
    )


# ==================== WITHDRAW & BAN & REFERRAL HELPERS ====================

def load_withdraw_requests():
    return load_data(WITHDRAW_DATA_FILE)


def save_withdraw_requests(data):
    save_data(data, WITHDRAW_DATA_FILE)


def generate_payment_id():
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=20))


def load_banned_users():
    return load_data(BANNED_USERS_FILE)


def save_banned_users(banned_list):
    save_data(banned_list, BANNED_USERS_FILE)


def is_user_banned(uid):
    banned_list = load_banned_users()
    return str(uid) in banned_list


def ban_user(uid):
    banned_list = load_banned_users()
    uid_str = str(uid)
    if uid_str not in banned_list:
        banned_list.append(uid_str)
        save_banned_users(banned_list)
        return True
    return False


def unban_user(uid):
    banned_list = load_banned_users()
    uid_str = str(uid)
    if uid_str in banned_list:
        banned_list.remove(uid_str)
        save_banned_users(banned_list)
        return True
    return False


def load_referral_data():
    return load_data(REFERRAL_DATA_FILE)


def save_referral_data(data):
    save_data(data, REFERRAL_DATA_FILE)


def update_referral_count(uid, count):
    referral_data = load_referral_data()
    uid_str = str(uid)
    if uid_str not in referral_data:
        referral_data[uid_str] = {"referral_count": 0}
    referral_data[uid_str]["referral_count"] = count
    save_referral_data(referral_data)


def add_referral_earning(uid, amount):
    rd = load_referral_data()
    e = rd.setdefault(str(uid), {"referral_count": 0})
    e["earned"] = round(float(e.get("earned", 0.0)) + float(amount), 4)
    save_referral_data(rd)


def get_referral_count(uid):
    referral_data = load_referral_data()
    uid_str = str(uid)
    return referral_data.get(uid_str, {}).get("referral_count", 0)


def load_range_db():
    return load_data(DATA_RANGE_FILE)


def save_range_db(data):
    save_data(data, DATA_RANGE_FILE)


def save_number_range_info(uid, number, range_text):
    db = load_range_db()
    flag, name = get_country_info(number)
    db[normalize_number(number)] = {
        "user_id": str(uid),
        "number": f"+{normalize_number(number)}",
        "range": range_text,
        "country": f"{flag} {name}",
    }
    save_range_db(db)


def format_user_identity(uid):
    uid_str = str(uid)
    rec = load_data(USER_DATA_FILE).get(uid_str, {})
    raw_name = (rec.get("full_name") or "").strip()
    raw_uname = (rec.get("username") or "").strip().lstrip("@")
    if raw_name:
        safe_name = html.escape(to_bold_sans(raw_name))
    elif raw_uname:
        safe_name = f"@{html.escape(to_bold_sans(raw_uname))}"
    else:
        safe_name = f"<b>ＵＳＥＲ {html.escape(uid_str)}</b>"
    uname_part = f" (@{html.escape(to_bold_sans(raw_uname))})" if raw_uname else ""
    return f"<b>{safe_name}</b>{uname_part} — <code>{html.escape(uid_str)}</code>"


# ==================== COUNTRY MAPPING ====================

def get_country_info(number):
    number = str(number).strip()
    country_map = {
        "2376": ("🇨🇲", "Cameroon"),
        "2250": ("🇨🇮", "Ivory Coast"),
        "2613": ("🇲🇬", "Madagascar"),
        "4077": ("🇷🇴", "Romania"),
        "237": ("🇨🇲", "Cameroon"),
        "225": ("🇨🇮", "Ivory Coast"),
        "261": ("🇲🇬", "Madagascar"),
        "20": ("🇪🇬", "Egypt"),
        "27": ("🇿🇦", "South Africa"),
        "234": ("🇳🇬", "Nigeria"),
        "254": ("🇰🇪", "Kenya"),
        "233": ("🇬🇭", "Ghana"),
        "212": ("🇲🇦", "Morocco"),
        "213": ("🇩🇿", "Algeria"),
        "216": ("🇹🇳", "Tunisia"),
        "218": ("🇱🇾", "Libya"),
        "249": ("🇸🇩", "Sudan"),
        "251": ("🇪🇹", "Ethiopia"),
        "252": ("🇸🇴", "Somalia"),
        "253": ("🇩🇯", "Djibouti"),
        "255": ("🇹🇿", "Tanzania"),
        "256": ("🇺🇬", "Uganda"),
        "257": ("🇧🇮", "Burundi"),
        "258": ("🇲🇿", "Mozambique"),
        "260": ("🇿🇲", "Zambia"),
        "263": ("🇿🇼", "Zimbabwe"),
        "264": ("🇳🇦", "Namibia"),
        "265": ("🇲🇼", "Malawi"),
        "266": ("🇱🇸", "Lesotho"),
        "267": ("🇧🇼", "Botswana"),
        "268": ("🇸🇿", "Swaziland"),
        "269": ("🇰🇲", "Comoros"),
        "220": ("🇬🇲", "Gambia"),
        "221": ("🇸🇳", "Senegal"),
        "222": ("🇲🇷", "Mauritania"),
        "223": ("🇲🇱", "Mali"),
        "224": ("🇬🇳", "Guinea"),
        "226": ("🇧🇫", "Burkina Faso"),
        "227": ("🇳🇪", "Niger"),
        "228": ("🇹🇬", "Togo"),
        "229": ("🇧🇯", "Benin"),
        "230": ("🇲🇺", "Mauritius"),
        "231": ("🇱🇷", "Liberia"),
        "232": ("🇸🇱", "Sierra Leone"),
        "235": ("🇹🇩", "Chad"),
        "236": ("🇨🇫", "Central African Republic"),
        "238": ("🇨🇻", "Cape Verde"),
        "239": ("🇸🇹", "Sao Tome and Principe"),
        "240": ("🇬🇶", "Equatorial Guinea"),
        "241": ("🇬🇦", "Gabon"),
        "242": ("🇨🇬", "Congo"),
        "243": ("🇨🇩", "DR Congo"),
        "244": ("🇦🇴", "Angola"),
        "245": ("🇬🇼", "Guinea-Bissau"),
        "247": ("🇸🇭", "Saint Helena"),
        "248": ("🇸🇨", "Seychelles"),
        "250": ("🇷🇼", "Rwanda"),
        "290": ("🇸🇭", "Saint Helena"),
        "291": ("🇪🇷", "Eritrea"),
        "40": ("🇷🇴", "Romania"),
        "44": ("🇬🇧", "United Kingdom"),
        "33": ("🇫🇷", "France"),
        "49": ("🇩🇪", "Germany"),
        "39": ("🇮🇹", "Italy"),
        "34": ("🇪🇸", "Spain"),
        "31": ("🇳🇱", "Netherlands"),
        "32": ("🇧🇪", "Belgium"),
        "41": ("🇨🇭", "Switzerland"),
        "43": ("🇦🇹", "Austria"),
        "46": ("🇸🇪", "Sweden"),
        "47": ("🇳🇴", "Norway"),
        "45": ("🇩🇰", "Denmark"),
        "358": ("🇫🇮", "Finland"),
        "351": ("🇵🇹", "Portugal"),
        "353": ("🇮🇪", "Ireland"),
        "36": ("🇭🇺", "Hungary"),
        "48": ("🇵🇱", "Poland"),
        "380": ("🇺🇦", "Ukraine"),
        "370": ("🇱🇹", "Lithuania"),
        "371": ("🇱🇻", "Latvia"),
        "372": ("🇪🇪", "Estonia"),
        "373": ("🇲🇩", "Moldova"),
        "374": ("🇦🇲", "Armenia"),
        "375": ("🇧🇾", "Belarus"),
        "376": ("🇦🇩", "Andorra"),
        "377": ("🇲🇨", "Monaco"),
        "381": ("🇷🇸", "Serbia"),
        "382": ("🇲🇪", "Montenegro"),
        "385": ("🇭🇷", "Croatia"),
        "386": ("🇸🇮", "Slovenia"),
        "387": ("🇧🇦", "Bosnia and Herzegovina"),
        "389": ("🇲🇰", "North Macedonia"),
        "350": ("🇬🇮", "Gibraltar"),
        "352": ("🇱🇺", "Luxembourg"),
        "354": ("🇮🇸", "Iceland"),
        "355": ("🇦🇱", "Albania"),
        "356": ("🇲🇹", "Malta"),
        "357": ("🇨🇾", "Cyprus"),
        "359": ("🇧🇬", "Bulgaria"),
        "421": ("🇸🇰", "Slovakia"),
        "420": ("🇨🇿", "Czech Republic"),
        "298": ("🇫🇴", "Faroe Islands"),
        "299": ("🇬🇱", "Greenland"),
        "1": ("🇺🇸", "United States"),
        "7": ("🇷🇺", "Russia"),
        "91": ("🇮🇳", "India"),
        "92": ("🇵🇰", "Pakistan"),
        "880": ("🇧🇩", "Bangladesh"),
        "86": ("🇨🇳", "China"),
        "81": ("🇯🇵", "Japan"),
        "82": ("🇰🇷", "South Korea"),
        "84": ("🇻🇳", "Vietnam"),
        "66": ("🇹🇭", "Thailand"),
        "62": ("🇮🇩", "Indonesia"),
        "60": ("🇲🇾", "Malaysia"),
        "65": ("🇸🇬", "Singapore"),
        "63": ("🇵🇭", "Philippines"),
        "95": ("🇲🇲", "Myanmar"),
        "94": ("🇱🇰", "Sri Lanka"),
        "977": ("🇳🇵", "Nepal"),
        "93": ("🇦🇫", "Afghanistan"),
        "98": ("🇮🇷", "Iran"),
        "90": ("🇹🇷", "Turkey"),
        "964": ("🇮🇶", "Iraq"),
        "963": ("🇸🇾", "Syria"),
        "961": ("🇱🇧", "Lebanon"),
        "962": ("🇯🇴", "Jordan"),
        "965": ("🇰🇼", "Kuwait"),
        "966": ("🇸🇦", "Saudi Arabia"),
        "967": ("🇾🇪", "Yemen"),
        "968": ("🇴🇲", "Oman"),
        "971": ("🇦🇪", "United Arab Emirates"),
        "972": ("🇮🇱", "Israel"),
        "973": ("🇧🇭", "Bahrain"),
        "974": ("🇶🇦", "Qatar"),
        "994": ("🇦🇿", "Azerbaijan"),
        "995": ("🇬🇪", "Georgia"),
        "996": ("🇰🇬", "Kyrgyzstan"),
        "992": ("🇹🇯", "Tajikistan"),
        "993": ("🇹🇲", "Turkmenistan"),
        "998": ("🇺🇿", "Uzbekistan"),
        "855": ("🇰🇭", "Cambodia"),
        "856": ("🇱🇦", "Laos"),
        "976": ("🇲🇳", "Mongolia"),
        "850": ("🇰🇵", "North Korea"),
        "55": ("🇧🇷", "Brazil"),
        "52": ("🇲🇽", "Mexico"),
        "54": ("🇦🇷", "Argentina"),
        "57": ("🇨🇴", "Colombia"),
        "51": ("🇵🇪", "Peru"),
        "58": ("🇻🇪", "Venezuela"),
        "56": ("🇨🇱", "Chile"),
        "593": ("🇪🇨", "Ecuador"),
        "591": ("🇧🇴", "Bolivia"),
        "595": ("🇵🇾", "Paraguay"),
        "598": ("🇺🇾", "Uruguay"),
        "502": ("🇬🇹", "Guatemala"),
        "503": ("🇸🇻", "El Salvador"),
        "504": ("🇭🇳", "Honduras"),
        "506": ("🇨🇷", "Costa Rica"),
        "507": ("🇵🇦", "Panama"),
        "509": ("🇭🇹", "Haiti"),
        "501": ("🇧🇿", "Belize"),
        "61": ("🇦🇺", "Australia"),
        "64": ("🇳🇿", "New Zealand"),
        "675": ("🇵🇬", "Papua New Guinea"),
        "679": ("🇫🇯", "Fiji"),
        "1246": ("🇧🇧", "Barbados"),
        "1876": ("🇯🇲", "Jamaica"),
        "53": ("🇨🇺", "Cuba"),
        "592": ("🇬🇾", "Guyana"),
    }

    clean_num = re.sub(r"\D", "", str(number))
    for prefix in sorted(country_map.keys(), key=len, reverse=True):
        if clean_num.startswith(prefix):
            return country_map[prefix]
    return ("🌍", "Unknown")


# ==================== SERVICE DETECTION (IMO ONLY) ====================

def detect_service(full_sms):
    return "IMO"


# ==================== LANGUAGE HELPERS ====================

def get_user_lang(uid):
    user_data = get_user(uid)
    lang = user_data.get("lang", DEFAULT_LANG)
    return lang if lang in TEXTS else DEFAULT_LANG


async def set_user_lang(uid, lang):
    if lang not in TEXTS:
        lang = DEFAULT_LANG
    uid = str(uid)
    async with _get_balance_lock():
        data = load_data()
        if uid not in data:
            data[uid] = {"user_id": uid, "balance": 0.0, "total_numbers": 0, "referral_count": 0}
        data[uid]["lang"] = lang
        save_data(data)


def tr(uid, key):
    lang = get_user_lang(uid)
    return TEXTS.get(lang, TEXTS["en"]).get(key, TEXTS["en"].get(key, ""))


def is_menu_btn(text, key):
    return text in (TEXTS["en"].get(key), TEXTS["bn"].get(key))


# ==================== KEYBOARDS ====================

def main_keyboard(user_id):
    keyboard = [
        [KeyboardButton(text=tr(user_id, "btn_get_number"))]
    ]

    optional_buttons = []
    if is_button_enabled("btn_hot_ranges"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_hot_ranges")))
    if is_button_enabled("btn_search_otp"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_search_otp")))
    if is_button_enabled("btn_2fa"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_2fa")))

    optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_balance")))
    if is_button_enabled("btn_my_numbers"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_my_numbers")))
    if is_button_enabled("btn_my_withdraws"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_my_withdraws")))
    if is_button_enabled("btn_promo"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_promo")))

    optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_refer")))

    if is_button_enabled("btn_profile"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_profile")))
    if is_button_enabled("btn_leaderboard"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_leaderboard")))
    if is_button_enabled("btn_support"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_support")))
    if is_button_enabled("btn_traffic"):
        optional_buttons.append(KeyboardButton(text=tr(user_id, "btn_traffic")))

    for i in range(0, len(optional_buttons), 2):
        keyboard.append(optional_buttons[i:i + 2])

    if is_admin(user_id):
        keyboard.append([KeyboardButton(text=tr(user_id, "btn_admin_panel"))])

    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, is_persistent=True)


def cancel_keyboard():
    return ReplyKeyboardMarkup([[KeyboardButton(f"❌ {to_bold_sans('CANCEL')}")]], resize_keyboard=True, is_persistent=True)


def admin_main_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("🟡 USER MANAGEMENT"), KeyboardButton("⚪ PAYMENT SETUP")],
        [KeyboardButton("🟡 SYSTEM CONFIGURATION"), KeyboardButton("⚪ PROMO CODES")],
        [KeyboardButton("🟡 DB BACKUP"), KeyboardButton("⚪ GROUP DIGEST")],
        [KeyboardButton("🔙 BACK TO MAIN")],
    ], resize_keyboard=True, is_persistent=True)


def user_management_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("🟡 BROADCAST"), KeyboardButton("⚪ ALL USER ID")],
        [KeyboardButton("🟡 USER INSPECT"), KeyboardButton("⚪ ALL USER BALANCE")],
        [KeyboardButton("🟡 BAN USER LIST"), KeyboardButton("🔙 BACK TO ADMIN")],
    ], resize_keyboard=True, is_persistent=True)


def system_config_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("🟡 TODAY ALL STATUS"), KeyboardButton("⚪ USER STATUS CHECK")],
        [KeyboardButton("🟡 PENDING WITHDRAWS"), KeyboardButton("⚪ MAINTENANCE MODE")],
        [KeyboardButton("🟡 BAN USER"), KeyboardButton("⚪ UNBAN USER")],
        [KeyboardButton("🟡 BAN USER LIST"), KeyboardButton("⚪ OTP RATE")],
        [KeyboardButton("🟡 REMOVE BALANCE"), KeyboardButton("⚪ ADD BALANCE")],
        [KeyboardButton("🟡 MANAGE SERVICES"), KeyboardButton("⚪ MANAGE BUTTONS")],
        [KeyboardButton("🟡 NUMBER MANAGE"), KeyboardButton("⚪ REFER CONTROL")],
        [KeyboardButton("🔙 BACK TO ADMIN")],
    ], resize_keyboard=True, is_persistent=True)


def withdraw_method_keyboard():
    flags = get_payment_flags()
    buttons = [
        KeyboardButton(PAYMENT_METHOD_LABELS[key])
        for key in ("pm_bkash", "pm_nagad", "pm_rocket", "pm_binance")
        if flags.get(key, True)
    ]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([KeyboardButton(f"❌ {to_bold_sans('CANCEL')}")])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, is_persistent=True)


# ==================== HELPER FUNCTIONS ====================

def format_balance(balance):
    return f"{float(balance):.2f}"


def extract_otp(text):
    if not text or text == "No Content":
        return "N/A"
    spaced_otp = re.search(r"\b(\d{3}\s\d{3})\b", str(text))
    if spaced_otp:
        return spaced_otp.group(1).replace(" ", "")
    match = re.search(r"\b(\d{4,8})\b", str(text))
    return match.group(1) if match else "N/A"


def normalize_number(num):
    return re.sub(r"\D", "", str(num))


def mask_number(num):
    if len(num) > 6:
        return f"{num[:4]}****{num[-6:]}"
    return num


def get_date_reset_time():
    now = datetime.now()
    return datetime(now.year, now.month, now.day, 0, 0, 0)


def is_valid_bangladesh_number(number):
    number = re.sub(r"\D", "", str(number))
    return len(number) == 11 and number.startswith("01")


def is_valid_binance_id(binance_id):
    binance_id = re.sub(r"\D", "", str(binance_id))
    return 6 <= len(binance_id) <= 15


def is_range_request(param):
    return "X" in str(param).upper()


def is_referral_request(param):
    return str(param).isdigit()


def _guard_user_access(uid: int) -> bool:
    if not is_admin(uid) and is_user_banned(uid):
        return False
    return True


# ==================== USER & BALANCE FUNCTIONS ====================

def get_user(uid):
    uid = str(uid)
    data = load_data()
    if uid not in data:
        data[uid] = {"user_id": uid, "balance": 0.0, "total_numbers": 0, "referral_count": 0}
        save_data(data)
    return data[uid]


async def update_db_balance(uid, amount):
    uid = str(uid)
    async with _get_balance_lock():
        data = load_data()
        if uid not in data:
            data[uid] = {"user_id": uid, "balance": 0.0, "total_numbers": 0, "referral_count": 0}
        data[uid]["balance"] = round(float(data[uid].get("balance", 0.0)) + float(amount), 2)
        save_data(data)
        return data[uid]["balance"]


async def try_deduct_balance(uid, amount):
    uid = str(uid)
    async with _get_balance_lock():
        data = load_data()
        if uid not in data:
            data[uid] = {"user_id": uid, "balance": 0.0, "total_numbers": 0, "referral_count": 0}
        current = float(data[uid].get("balance", 0.0))
        if current < amount:
            return None
        data[uid]["balance"] = round(current - float(amount), 2)
        save_data(data)
        return data[uid]["balance"]


async def credit_otp_if_new(sms_key, uid, otp_code=None):
    uid = str(uid)
    async with _get_otp_lock():
        paid_data = load_data(PAID_SMS_FILE)
        if sms_key in paid_data:
            return False
        paid_data[sms_key] = {"uid": uid, "otp": otp_code}
        save_data(paid_data, PAID_SMS_FILE)
    await update_db_balance(uid, get_otp_rate())
    add_otp_received(uid)
    try:
        if is_ref_commission_on():
            ref = load_data(USER_DATA_FILE).get(uid, {}).get("referred_by")
            comm = calc_ref_commission()
            if ref and comm > 0 and not is_user_banned(ref):
                await update_db_balance(ref, comm)
                add_referral_earning(ref, comm)
    except Exception as e:
        print(f"Referral commission error: {e}")
    return True


def get_all_users():
    data = load_data(USER_DATA_FILE)
    return list(data.keys()) if data else []


def user_exists(uid):
    data = load_data(USER_DATA_FILE)
    return str(uid) in data


# ==================== STATS FUNCTIONS ====================

def load_stats():
    return load_data(STATS_FILE)


def save_stats(stats):
    save_data(stats, STATS_FILE)


def add_number_taken(uid, count=1):
    uid = str(uid)
    stats = load_stats()
    if uid not in stats:
        stats[uid] = {"numbers_taken": [], "otps_received": []}
    now = datetime.now().isoformat()
    for _ in range(count):
        stats[uid]["numbers_taken"].append(now)
    save_stats(stats)


def add_otp_received(uid):
    uid = str(uid)
    stats = load_stats()
    if uid not in stats:
        stats[uid] = {"numbers_taken": [], "otps_received": []}
    stats[uid]["otps_received"].append(datetime.now().isoformat())
    save_stats(stats)


def get_user_stats(uid):
    uid = str(uid)
    stats = load_stats()
    user_stats = stats.get(uid, {"numbers_taken": [], "otps_received": []})

    now = datetime.now()
    today_midnight = get_date_reset_time()
    last_7d = now - timedelta(days=7)

    numbers_taken = user_stats.get("numbers_taken", [])
    otps_received = user_stats.get("otps_received", [])

    today_numbers = sum(1 for t in numbers_taken if datetime.fromisoformat(t) >= today_midnight)
    today_otps = sum(1 for t in otps_received if datetime.fromisoformat(t) >= today_midnight)
    last7d_numbers = sum(1 for t in numbers_taken if datetime.fromisoformat(t) > last_7d)
    last7d_otps = sum(1 for t in otps_received if datetime.fromisoformat(t) > last_7d)

    return {
        "total_numbers": len(numbers_taken),
        "total_otps": len(otps_received),
        "today_numbers": today_numbers,
        "today_otps": today_otps,
        "last7d_numbers": last7d_numbers,
        "last7d_otps": last7d_otps,
    }


def get_global_system_stats():
    stats = load_stats()
    now = datetime.now()
    today_midnight = datetime(now.year, now.month, now.day)
    last_7d = now - timedelta(days=7)
    total_n = total_o = today_n = today_o = seven_n = seven_o = 0
    for uid in stats:
        u = stats[uid]
        n_list = u.get("numbers_taken", [])
        o_list = u.get("otps_received", [])
        total_n += len(n_list)
        total_o += len(o_list)
        for t in n_list:
            dt = datetime.fromisoformat(t)
            if dt >= today_midnight:
                today_n += 1
            if dt >= last_7d:
                seven_n += 1
        for t in o_list:
            dt = datetime.fromisoformat(t)
            if dt >= today_midnight:
                today_o += 1
            if dt >= last_7d:
                seven_o += 1
    return today_n, today_o, seven_n, seven_o, total_n, total_o


# ==================== HOT RANGES & DIGEST ====================

async def fetch_recent_otps():
    try:
        r = await client_async.get(f"{BASE_URL}/api/success-otp-info")
        return (r.json().get("data") or {}).get("otps") or []
    except Exception:
        return []


async def get_hot_ranges(limit: int = 8):
    otps = await fetch_recent_otps()
    known = {}
    for svc in get_cached_services():
        for rng in svc.get("ranges", []):
            pre = re.sub(r"\D", "", re.sub(r"[xX]+$", "", str(rng)))
            if pre:
                known[pre] = str(rng)
    prefixes = sorted(known, key=len, reverse=True)

    counts = {}
    for o in otps:
        num = normalize_number(o.get("number", ""))
        if not num:
            continue
        rng = next((known[pre] for pre in prefixes if num.startswith(pre)), None)
        if not rng:
            rng = (num[:-3] if len(num) > 3 else num) + "XXX"
        counts[rng] = counts.get(rng, 0) + 1

    return sorted(counts.items(), key=lambda x: -x[1])[:limit]


async def show_hot_ranges(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    hot = await get_hot_ranges(8)
    if not hot:
        await update.message.reply_text(
            "🟡 <b>ＨＯＴ ＩＭＯ ＲＡＮＧＥＳ</b>\n\n<blockquote>⏳ <b>ＮＯ ＨＯＴ ＩＭＯ ＯＴＰ ＲＡＮＧＥＳ ＤＥＴＥＣＴＥＤ ＲＩＧＨＴ ＮＯＷ.</b></blockquote>",
            parse_mode="HTML",
            reply_markup=main_keyboard(uid),
        )
        return

    rows = []
    lines = []
    for idx, (rng, cnt) in enumerate(hot, 1):
        flag, cname = get_country_info(re.sub(r"\D", "", re.sub(r"[xX]+$", "", rng)))
        lines.append(f"<b>{idx}. {flag} <code>{html.escape(to_bold_sans(rng))}</code> ({html.escape(to_bold_sans(cname))}) — 🔥 {cnt} ＯＴＰｓ</b>")
        btn_fn = gold_btn if idx % 2 == 1 else silver_btn
        rows.append([btn_fn(f"{flag} {rng} ({cnt} OTP)", callback_data=f"hotrng_{idx-1}")])

    context.user_data["hot_range_list"] = [r for r, _ in hot]
    rows.append([gold_btn("SEARCH IMO RANGE", callback_data="search_range_code")])

    await update.message.reply_text(
        "🟡💎 <b>ＬＩＶＥ ＨＯＴ ＩＭＯ ＲＡＮＧＥＳ · ＭＩ ＴＥＡＭ</b> 💎⚪\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "<blockquote>" + "\n".join(lines) + "</blockquote>\n\n"
        "⚡ <b>ＴＡＰ Ａ ＲＡＮＧＥ ＢＥＬＯＷ ＴＯ ＧＲＡＢ ＡＮ ＩＭＯ ＮＵＭＢＥＲ ＩＮＳＴＡＮＴＬＹ!</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(rows),
    )


async def send_group_digest(bot):
    t_n, t_o, _, _, _, _ = get_global_system_stats()
    hot = await get_hot_ranges(5)
    hot_lines = []
    for i, (rng, cnt) in enumerate(hot, 1):
        flag, cname = get_country_info(re.sub(r"\D", "", re.sub(r"[xX]+$", "", rng)))
        hot_lines.append(f"<b>{i}. {flag} <code>{html.escape(to_bold_sans(rng))}</code> ({html.escape(to_bold_sans(cname))}) — {cnt} ＯＴＰ</b>")
    hot_block = "\n".join(hot_lines) if hot_lines else "<b>ＮＯ ＬＩＶＥ ＩＭＯ ＲＡＮＧＥ ＳＴＡＴＳ ＹＥＴ.</b>"

    msg = (
        "🟡📊 <b>ＭＩ ＴＥＡＭ · ＬＩＶＥ ＩＭＯ ＯＴＰ ＤＩＧＥＳＴ</b> 📊⚪\n"
        "👑 <b>ＯＷＮＥＲ: ＳＨＡＨＩＤ</b> | 🟡 <b>ＡＰＰ: ＩＭＯ ＯＮＬＹ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"📱 <b>ＴＯＤＡＹ ＩＭＯ ＮＵＭＢＥＲＳ:</b> <code>{t_n}</code>\n"
        f"🔐 <b>ＴＯＤＡＹ ＩＭＯ ＯＴＰＳ:</b> <code>{t_o}</code>\n\n"
        f"🔥 <b>ＴＯＰ ＨＯＴ ＩＭＯ ＲＡＮＧＥＳ:</b>\n"
        f"<blockquote>{hot_block}</blockquote>\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    kb = InlineKeyboardMarkup([[
        gold_btn("GET IMO NUMBER", url=PANEL_BOT_LINK),
        silver_btn("CHANNEL", url=CHANNEL_LINK),
    ]])
    await bot.send_message(OTP_GROUP_ID, msg, parse_mode="HTML", reply_markup=kb)


# ==================== LEADERBOARD ====================

async def remember_user_name(user):
    try:
        uid_str = str(user.id)
        full = (user.full_name or "").strip()
        uname = user.username or ""
        async with _get_balance_lock():
            data = load_data(USER_DATA_FILE)
            rec = data.get(uid_str)
            if rec is None:
                data[uid_str] = {
                    "user_id": uid_str,
                    "balance": 0.0,
                    "total_numbers": 0,
                    "referral_count": 0,
                    "full_name": full,
                    "username": uname,
                }
                save_data(data)
            elif rec.get("full_name") != full or rec.get("username") != uname:
                rec["full_name"] = full
                rec["username"] = uname
                save_data(data)
    except Exception as e:
        print(f"remember_user_name error: {e}")


async def leaderboard_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    stats_data = load_stats()
    today_midnight = get_date_reset_time()
    user_data_all = load_data(USER_DATA_FILE)

    user_today_counts = []
    for uid_str, user_stats in stats_data.items():
        otps_received = user_stats.get("otps_received", [])
        today_count = 0
        for ts in otps_received:
            try:
                if datetime.fromisoformat(ts) >= today_midnight:
                    today_count += 1
            except Exception:
                continue
        if today_count > 0:
            name = (user_data_all.get(uid_str, {}).get("full_name") or "").strip()
            if not name:
                name = (user_data_all.get(uid_str, {}).get("username") or "").strip()
            if not name:
                name = f"User {uid_str}"
            user_today_counts.append((uid_str, today_count, html.escape(to_bold_sans(name[:25]))))

    user_today_counts.sort(key=lambda x: x[1], reverse=True)
    top10 = user_today_counts[:10]

    if not top10:
        msg = (
            "<b>🟡🏆 ＴＯＰ １０ ＩＭＯ ＯＴＰ ＬＥＡＤＥＲＢＯＡＲＤ · ＭＩ ＴＥＡＭ 🏆⚪</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "<b>❌ ＮＯ ＯＮＥ ＨＡＳ ＲＥＣＥＩＶＥＤ ＡＮ ＩＭＯ ＯＴＰ ＴＯＤＡＹ ＹＥＴ.</b>\n"
        )
    else:
        msg = "<b>🟡🏆 ＴＯＰ １０ ＩＭＯ ＯＴＰ ＲＥＣＥＩＶＥＲＳ (ＴＯＤＡＹ) 🏆⚪</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        for idx, (_uid_str, count, name) in enumerate(top10, 1):
            badge = medals.get(idx, f"{idx}️⃣")
            msg += f"{badge} <b>{name}</b> — 🔐 <code>{count}</code> <b>ＯＴＰｓ</b>\n"
        msg += "\n━━━━━━━━━━━━━━━━━━━━\n<b>📊 ＲＥＳＥＴＳ ＤＡＩＬＹ ＡＴ １２:００ ＡＭ</b>"

    await update.message.reply_text(msg, parse_mode="HTML", reply_markup=main_keyboard(uid))


# ==================== TRAFFIC SECTION (IMO ONLY) ====================

async def traffic_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    otps = await fetch_recent_otps()
    known = {}
    for svc in get_cached_services():
        for rng in svc.get("ranges", []):
            pre = re.sub(r"\D", "", re.sub(r"[xX]+$", "", str(rng)))
            if pre:
                known[pre] = str(rng)
    prefixes = sorted(known, key=len, reverse=True)

    rng_counts = {}
    for o in otps:
        num = normalize_number(o.get("number", ""))
        if not num:
            continue
        rng = next((known[pre] for pre in prefixes if num.startswith(pre)), None)
        if not rng:
            rng = (num[:-3] if len(num) > 3 else num) + "XXX"
        rng_counts[rng] = rng_counts.get(rng, 0) + 1

    top_ranges = sorted(rng_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    if not top_ranges:
        msg = "<b>🟡🚦 ＩＭＯ ＴＲＡＦＦＩＣ · ＭＩ ＴＥＡＭ 🚦⚪</b>\n━━━━━━━━━━━━━━━━━━━━\n\n<b>❌ ＮＯ ＩＭＯ ＴＲＡＦＦＩＣ ＤＡＴＡ ＡＶＡＩＬＡＢＬＥ ＲＩＧＨＴ ＮＯＷ.</b>\n"
    else:
        best = top_ranges[0][1]
        lines = []
        for idx, (rng, count) in enumerate(top_ranges, 1):
            flag, cname = get_country_info(re.sub(r"\D", "", re.sub(r"[xX]+$", "", rng)))
            filled = max(1, round(5 * count / best))
            bar = "▰" * filled + "▱" * (5 - filled)
            lines.append(f"<b>{idx}. {flag} <code>{html.escape(to_bold_sans(rng))}</code> ({html.escape(to_bold_sans(cname))}) · 🔐 {count} {bar}</b>")

        msg = (
            "<b>🟡🚦 ＬＩＶＥ ＩＭＯ ＲＡＮＧＥ ＴＲＡＦＦＩＣ · ＭＩ ＴＥＡＭ 🚦⚪</b>\n"
            "<b>🟡 ＥＸＣＬＵＳＩＶＥ ＩＭＯ ＬＩＶＥ ＦＥＥＤ ⚪</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "<blockquote>" + "\n".join(lines) + "</blockquote>\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n<b>🕒 ＬＩＶＥ ＩＭＯ ＦＥＥＤ</b>"
        )

    await update.message.reply_text(msg, parse_mode="HTML", reply_markup=main_keyboard(uid))


# ==================== 2FA CODE GENERATOR ====================

def generate_2fa_code(secret_key):
    try:
        clean_secret = secret_key.replace(" ", "").strip()
        totp = pyotp.TOTP(clean_secret)
        return totp.now(), clean_secret
    except Exception:
        return None, None


async def get_2fa_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return
    context.user_data["mode"] = "get_2fa"
    await update.message.reply_text(
        "⚡ <b>ＧＥＴ ２ＦＡ ＣＯＤＥ</b> ⚡\n\n<blockquote>🔑 <b>ＥＮＴＥＲ ＹＯＵＲ ２ＦＡ ＳＥＣＲＥＴ ＫＥＹ:</b></blockquote>",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )


async def process_2fa_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    secret_key = update.message.text.strip()
    context.user_data["mode"] = None

    otp_code, clean_key = generate_2fa_code(secret_key)
    if otp_code is None:
        await update.message.reply_text(
            "❌ <b>ＩＮＶＡＬＩＤ ２ＦＡ ＳＥＣＲＥＴ ＫＥＹ</b>\n\n<b>⚠️ ＰＬＥＡＳＥ ＳＥＮＤ Ａ ＶＡＬＩＤ ＢＡＳＥ３２ ＫＥＹ.</b>",
            parse_mode="HTML",
            reply_markup=main_keyboard(uid),
        )
        return

    now = datetime.now()
    final_msg = (
        "✅ <b>２ＦＡ ＣＯＤＥ ＧＥＮＥＲＡＴＥＤ!</b>\n\n"
        f"<blockquote>🔑 <b>ＫＥＹ:</b> <code>{html.escape(clean_key)}</code></blockquote>\n"
        f"<blockquote>🔢 <b>ＣＯＤＥ:</b> <b>{html.escape(to_bold_sans(otp_code))}</b> (<code>{otp_code}</code>)</blockquote>\n"
        f"<blockquote>⏳ <b>ＥＸＰＩＲＥＳ ＩＮ: ３０ ＳＥＣＯＮＤＳ</b></blockquote>\n"
        f"<b>📅 {now.strftime('%d %B, %Y')} | {now.strftime('%I:%M %p')}</b>"
    )
    await update.message.reply_text(final_msg, parse_mode="HTML", reply_markup=main_keyboard(uid))


# ==================== GET NUMBER — IMO ONLY SELECTION ====================

def _build_services_keyboard(services):
    buttons = []
    for i, svc in enumerate(services):
        sid = svc.get("sid", "IMO")
        count = len(svc.get("ranges", []))
        btn_fn = gold_btn if i % 2 == 0 else silver_btn
        buttons.append(
            btn_fn(f"{sid} · {count} Ranges", callback_data=f"svc_{i}")
        )
    rows = [buttons[j:j + 2] for j in range(0, len(buttons), 2)]
    rows.append([
        gold_btn("CUSTOM IMO RANGE", callback_data="custom_range"),
        silver_btn("SEARCH RANGE", callback_data="search_range_code"),
    ])
    return InlineKeyboardMarkup(rows)


def _build_countries_keyboard(ranges, service_idx):
    btns = []
    seen = {}
    for i, r in enumerate(ranges[:24]):
        prefix = re.sub(r"[xX]+$", "", str(r)).strip()
        prefix_clean = re.sub(r"\D", "", prefix)
        flag, cname = get_country_info(prefix_clean)
        label = f"{flag} {cname}"
        if label not in seen:
            seen[label] = i
            btn_fn = gold_btn if len(btns) % 2 == 0 else silver_btn
            btns.append(btn_fn(label, callback_data=f"rng_{i}"))
    rows = [btns[j:j + 2] for j in range(0, len(btns), 2)]
    rows.append([silver_btn("BACK", callback_data="back_services")])
    return InlineKeyboardMarkup(rows)


async def show_app_selection(update, context):
    uid = update.effective_user.id
    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    services = get_cached_services()
    if not services:
        await _do_liveaccess_fetch()
        services = get_cached_services()

    if not services:
        await update.message.reply_text(
            "⚠️ <b>ＮＯ ＩＭＯ ＳＥＲＶＩＣＥ ＡＶＡＩＬＡＢＬＥ ＲＩＧＨＴ ＮＯＷ</b>\n<b>⏳ ＰＬＥＡＳＥ ＴＲＹ ＡＧＡＩＮ ＩＮ Ａ ＭＯＭＥＮＴ.</b>",
            parse_mode="HTML",
            reply_markup=main_keyboard(uid),
        )
        return

    context.user_data["la_services"] = services
    await update.message.reply_text(
        "🟡💎 <b>ＭＩ ＴＥＡＭ · ＥＸＣＬＵＳＩＶＥ ＩＭＯ ＰＡＮＥＬ</b> 💎⚪\n\n"
        "<blockquote>✨ <b>ＯＮＬＹ ＩＭＯ ＲＡＮＧＥＳ ＡＲＥ ＡＣＴＩＶＥ. ＳＥＬＥＣＴ ＢＥＬＯＷ:</b></blockquote>",
        parse_mode="HTML",
        reply_markup=_build_services_keyboard(services),
    )


# ==================== AUTO OTP MONITOR (STYLED CARD + USER PHOTO) ====================

async def monitor_loop(app):
    processed_in_session = set()

    while True:
        if not active_numbers:
            await asyncio.sleep(IDLE_CHECK_INTERVAL)
            continue
        if len(processed_in_session) > 5000:
            processed_in_session.clear()
        try:
            range_db = load_data(DATA_RANGE_FILE)
            otps = await fetch_recent_otps()
            for otp in otps:
                num = normalize_number(otp.get("number", ""))
                full_sms = otp.get("message") or otp.get("otp") or otp.get("sms") or "No SMS Content"
                otp_code = extract_otp(full_sms)
                otp_id = str(otp.get("otp_id", ""))
                sms_key = otp_id if otp_id else f"{num}_{full_sms}"

                if num in active_numbers and sms_key not in processed_in_session:
                    details = active_numbers[num]
                    credited = await credit_otp_if_new(sms_key, details["uid"], otp_code)
                    processed_in_session.add(sms_key)
                    if not credited:
                        continue

                    elapsed = None
                    if "timestamp" in details:
                        elapsed = max(1, int((datetime.now() - details["timestamp"]).total_seconds()))

                    record_user_number_history(details["uid"], num, details.get("range", ""), otp_code)

                    num_range_info = range_db.get(num, {}).get("range") or details.get("range") or ""
                    if not num_range_info and num:
                        _d = re.sub(r"\D", "", str(num))
                        num_range_info = (_d[:-3] + "XXX") if len(_d) > 3 else (_d + "XXX")

                    country_flag, country_name = get_country_info(num)
                    clean_num = num.replace("+", "").strip()

                    user_markup = build_otp_keyboard_v2(otp_code) if is_number_template_v2_on() else None
                    reward_line = f"💵 <b>ＣＲＥＤＩＴＥＤ:</b> <code>+{get_otp_rate():.2f} BDT</code>"

                    group_buttons = InlineKeyboardMarkup([[
                        gold_btn("GET IMO NUMBER", url=PANEL_BOT_LINK),
                        silver_btn("CHANNEL", url=CHANNEL_LINK),
                    ]])

                    try:
                        await send_styled_otp_card(
                            bot=app.bot,
                            chat_id=details["uid"],
                            target_uid=details["uid"],
                            flag=country_flag,
                            country_name=country_name,
                            clean_num=clean_num,
                            otp_code=otp_code,
                            full_sms=str(full_sms),
                            range_info=num_range_info,
                            elapsed_sec=elapsed,
                            reward_text=reward_line,
                            reply_markup=user_markup,
                            is_group=False,
                        )
                    except Exception as e:
                        print(f"❌ User OTP Card Send Fail: {e}")

                    try:
                        await send_styled_otp_card(
                            bot=app.bot,
                            chat_id=OTP_GROUP_ID,
                            target_uid=details["uid"],
                            flag=country_flag,
                            country_name=country_name,
                            clean_num=clean_num,
                            otp_code=otp_code,
                            full_sms=str(full_sms),
                            range_info=num_range_info,
                            elapsed_sec=elapsed,
                            reward_text="",
                            reply_markup=group_buttons,
                            is_group=True,
                        )
                    except Exception as e:
                        print(f"❌ Group OTP Card Send Fail: {e}")

            current_time = datetime.now()
            for num_key in list(active_numbers.keys()):
                entry = active_numbers[num_key]
                if "timestamp" not in entry:
                    entry["timestamp"] = current_time
                elif (current_time - entry["timestamp"]).total_seconds() > 3600:
                    del active_numbers[num_key]

        except Exception as e:
            print(f"Monitor Error: {e}")
        await asyncio.sleep(CHECK_INTERVAL)


# ==================== WORKER & NUMBER ALLOCATION ====================

async def fetch_number_async(range_str):
    try:
        r = await client_async.post(
            f"{BASE_URL}/api/getnum",
            json={"range": range_str, "is_national": False},
        )
        data = r.json()
        d = data.get("data", {})
        if "full_number" in d:
            return {
                "number": d["full_number"],
                "otp_now": bool(d.get("otp_now", False)),
                "otp": d.get("otp"),
                "sms": d.get("sms"),
            }
    except Exception as e:
        print(f"Fetch number error: {e}")
    return None


async def fast_allocate_number(query, context, range_text, sid):
    uid = query.from_user.id
    await remember_user_name(query.from_user)

    if not _guard_user_access(uid):
        await query.message.edit_text(tr(uid, "banned"), parse_mode="HTML")
        return

    try:
        res = await fetch_number_async(range_text)
    except Exception as e:
        await query.message.edit_text(f"❌ <b>ＳＥＲＶＥＲ ＥＲＲＯＲ:</b> <code>{html.escape(str(e)[:100])}</code>", parse_mode="HTML")
        return

    if not res or not res.get("number"):
        await query.message.edit_text(
            "❌ <b>ＮＯ ＩＭＯ ＮＵＭＢＥＲ ＦＯＵＮＤ.</b>\n\n"
            "<blockquote>⚠️ <b>ＮＯ ＮＵＭＢＥＲ ＩＳ ＡＶＡＩＬＡＢＬＥ ＩＮ ＴＨＩＳ ＲＡＮＧＥ ＲＩＧＨＴ ＮＯＷ.</b>\n"
            "<b>ＰＬＥＡＳＥ ＴＲＹ ＡＮＯＴＨＥＲ ＲＡＮＧＥ.</b></blockquote>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                silver_btn("BACK", callback_data="back_services")
            ]]),
        )
        return

    clean_num = normalize_number(res["number"])
    add_number_taken(uid, 1)
    last_range[uid] = range_text
    last_service[uid] = {"range": range_text, "sid": sid or "IMO"}
    active_numbers[clean_num] = {"uid": uid, "range": range_text, "timestamp": datetime.now()}
    save_number_range_info(uid, clean_num, range_text)
    record_user_number_history(uid, clean_num, range_text, res.get("otp") if res.get("otp_now") else None)

    country_flag, country_name = get_country_info(clean_num)
    _v2 = is_number_template_v2_on()

    if res.get("otp_now") and res.get("otp"):
        add_otp_received(uid)
        text = build_imo_number_card(
            country_flag, country_name, range_text, clean_num, otp=res["otp"], sms=res.get("sms")
        )
    else:
        text = build_imo_number_card(country_flag, country_name, range_text, clean_num)

    keyboard = build_number_keyboard(clean_num, _v2, country_flag, sid or "IMO")
    try:
        await query.message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
    except Exception as e:
        print(f"fast_allocate edit error: {e}")


async def worker():
    q = _get_queue()
    while True:
        task = await q.get()
        try:
            if task["type"] == "process_numbers":
                await process_numbers(task["update"], task["context"], task["range_text"], task["count"])
            elif task["type"] == "search_otp":
                await perform_otp_search(task["update"], task["context"], task["target_num"])
            elif task["type"] == "auto_number":
                await process_auto_number(task["update"], task["context"], task["range_text"])
        except Exception as e:
            print(f"Worker Error: {e}")
        finally:
            q.task_done()


async def process_auto_number(update, context, range_text):
    uid = update.effective_user.id
    chat_id = update.effective_chat.id
    await remember_user_name(update.effective_user)

    if not _guard_user_access(uid):
        await context.bot.send_message(chat_id=chat_id, text=tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    status_msg = await context.bot.send_message(chat_id=chat_id, text="🟡 <b>ＳＥＡＲＣＨＩＮＧ ＩＭＯ ＮＵＭＢＥＲ...</b>", parse_mode="HTML")

    try:
        res = await fetch_number_async(range_text)
        generated_num = normalize_number(res["number"]) if res and res.get("number") else None
        if not generated_num:
            await status_msg.edit_text("❌ <b>ＮＯ ＩＭＯ ＮＵＭＢＥＲＳ ＦＯＵＮＤ. ＴＲＹ Ａ ＶＡＬＩＤ ＲＡＮＧＥ.</b>", parse_mode="HTML")
            return

        add_number_taken(uid, 1)
        last_range[uid] = range_text
        last_service[uid] = {"range": range_text, "sid": "IMO"}
        active_numbers[generated_num] = {"uid": uid, "range": range_text, "timestamp": datetime.now()}
        save_number_range_info(uid, generated_num, range_text)
        record_user_number_history(uid, generated_num, range_text, res.get("otp") if res.get("otp_now") else None)

        country_flag, country_name = get_country_info(generated_num)
        _v2 = is_number_template_v2_on()

        if res.get("otp_now") and res.get("otp"):
            add_otp_received(uid)
            final_text = build_imo_number_card(
                country_flag, country_name, range_text, generated_num, otp=res["otp"], sms=res.get("sms")
            )
        else:
            final_text = build_imo_number_card(country_flag, country_name, range_text, generated_num)

        keyboard = build_number_keyboard(generated_num, _v2, country_flag, "IMO")
        await status_msg.edit_text(final_text, parse_mode="HTML", reply_markup=keyboard)

    except Exception as e:
        print(f"Auto Number Error: {e}")
        await status_msg.edit_text(f"❌ <b>ＥＲＲＯＲ:</b> <code>{html.escape(str(e))}</code>", parse_mode="HTML")


async def process_numbers(update_or_query, context, range_text, count):
    if isinstance(update_or_query, Update) and update_or_query.callback_query:
        uid = update_or_query.callback_query.from_user.id
        chat_id = update_or_query.callback_query.message.chat_id
        await remember_user_name(update_or_query.callback_query.from_user)
    else:
        uid = update_or_query.effective_user.id
        chat_id = update_or_query.effective_chat.id
        if update_or_query.effective_user:
            await remember_user_name(update_or_query.effective_user)

    if not _guard_user_access(uid):
        await context.bot.send_message(chat_id=chat_id, text=tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    status_msg = await context.bot.send_message(chat_id=chat_id, text="🟡 <b>ＳＥＡＲＣＨＩＮＧ ＩＭＯ ＲＡＮＧＥ . . .</b>", parse_mode="HTML")

    try:
        add_number_taken(uid, count)
        last_range[uid] = range_text

        tasks = [fetch_number_async(range_text) for _ in range(count)]
        results = await asyncio.gather(*tasks)
        valid_results = [r for r in results if r and r.get("number")]

        if not valid_results:
            await status_msg.edit_text("❌ <b>ＮＯ ＩＭＯ ＮＵＭＢＥＲＳ ＦＯＵＮＤ. ＴＲＹ Ａ ＶＡＬＩＤ ＲＡＮＧＥ.</b>", parse_mode="HTML")
            return False

        num_entries = []
        for r in valid_results:
            clean_num = normalize_number(r["number"])
            if clean_num:
                active_numbers[clean_num] = {"uid": uid, "range": range_text, "timestamp": datetime.now()}
                save_number_range_info(uid, clean_num, range_text)
                record_user_number_history(uid, clean_num, range_text, r.get("otp") if r.get("otp_now") else None)
                num_entries.append({
                    "num": clean_num,
                    "otp_now": r.get("otp_now", False),
                    "otp": r.get("otp"),
                    "sms": r.get("sms"),
                })

        if not num_entries:
            await status_msg.edit_text("❌ <b>ＮＯ ＩＭＯ ＮＵＭＢＥＲＳ ＦＯＵＮＤ. ＴＲＹ Ａ ＶＡＬＩＤ ＲＡＮＧＥ.</b>", parse_mode="HTML")
            return False

        country_flag, country_name = get_country_info(num_entries[0]["num"])
        _v2 = is_number_template_v2_on()
        _e0 = num_entries[0]

        if _e0["otp_now"] and _e0["otp"]:
            add_otp_received(uid)
            final_text = build_imo_number_card(
                country_flag, country_name, range_text, _e0["num"], otp=_e0["otp"], sms=_e0.get("sms")
            )
        else:
            final_text = build_imo_number_card(country_flag, country_name, range_text, _e0["num"])

        _svc = last_service.get(uid) or {}
        _sid = _svc.get("sid", "IMO") if _svc.get("range") == range_text else "IMO"
        keyboard = build_number_keyboard(num_entries[0]["num"], _v2, country_flag, _sid)

        await status_msg.edit_text(final_text, parse_mode="HTML", reply_markup=keyboard)
        return True

    except Exception as e:
        print(f"Process Number Error: {e}")
        await status_msg.edit_text(f"❌ <b>ＳＹＳＴＥＭ ＥＲＲＯＲ:</b> <code>{html.escape(str(e))}</code>", parse_mode="HTML")
        return False


async def perform_otp_search(update, context, target_num):
    uid = str(update.effective_user.id)

    if not _guard_user_access(int(uid)):
        await update.message.reply_text(tr(int(uid), "banned"), parse_mode="HTML", reply_markup=main_keyboard(int(uid)))
        return

    if not is_admin(int(uid)):
        range_db = load_range_db()
        owner_record = range_db.get(target_num)
        if not owner_record or str(owner_record.get("user_id")) != uid:
            await update.message.reply_text(
                "🚫 <b>এই নাম্বারটি আপনার নেওয়া নয়।</b>\n\n"
                "<blockquote><b>শুধু নিজের নেওয়া নাম্বারের OTP সার্চ করা যাবে।</b></blockquote>",
                parse_mode="HTML",
                reply_markup=main_keyboard(int(uid)),
            )
            return

    status_msg = await update.message.reply_text("🔍 <b>ＳＥＡＲＣＨＩＮＧ ＩＭＯ ＯＴＰ ＩＮ ＳＥＲＶＥＲ...</b>", parse_mode="HTML")

    try:
        otps = await fetch_recent_otps()
        found_otps = [o for o in otps if normalize_number(o.get("number", "")) == target_num]

        if not found_otps:
            error_msg = (
                "━━━━━━━━━━━━━━━━━━\n<b>❌ ＮＯ ＩＭＯ ＯＴＰ ＦＯＵＮＤ</b>\n━━━━━━━━━━━━━━━━━━\n\n"
                f"📞 <b>ＮＵＭＢＥＲ:</b>\n<code>+{target_num}</code>\n\n<b>⏳ ＰＬＥＡＳＥ ＴＲＹ ＡＧＡＩＮ ＬＡＴＥＲ</b>\n━━━━━━━━━━━━━━━━━━"
            )
            await status_msg.edit_text(error_msg, parse_mode="HTML")
            await update.message.reply_text("🔙 <b>ＲＥＴＵＲＮＩＮＧ ＴＯ ＭＡＩＮ ＭＥＮＵ...</b>", parse_mode="HTML", reply_markup=main_keyboard(int(uid)))
        else:
            await status_msg.delete()

            for o in found_otps:
                full_sms = o.get("message") or o.get("otp") or o.get("sms") or "No Content Found"
                otp_code = extract_otp(full_sms)
                otp_id = str(o.get("otp_id", ""))
                sms_key = otp_id if otp_id else f"{target_num}_{full_sms}"

                credited = await credit_otp_if_new(sms_key, uid, otp_code)
                record_user_number_history(uid, target_num, "", otp_code)
                reward_txt = f"💵 <b>ＣＲＥＤＩＴＥＤ:</b> <code>+{get_otp_rate():.2f} BDT</code>" if credited else "❌ <b>ＡＬＲＥＡＤＹ ＰＡＩＤ</b>"

                country_flag, country_name = get_country_info(target_num)
                await send_styled_otp_card(
                    bot=context.bot,
                    chat_id=int(uid),
                    target_uid=int(uid),
                    flag=country_flag,
                    country_name=country_name,
                    clean_num=target_num,
                    otp_code=otp_code,
                    full_sms=str(full_sms),
                    range_info="",
                    elapsed_sec=None,
                    reward_text=reward_txt,
                    reply_markup=build_otp_keyboard_v2(otp_code),
                    is_group=False,
                )

    except Exception as e:
        try:
            await status_msg.edit_text(f"❌ <b>ＥＲＲＯＲ:</b> <code>{html.escape(str(e))}</code>", parse_mode="HTML")
        except Exception:
            await update.message.reply_text(f"❌ <b>ＥＲＲＯＲ:</b> <code>{html.escape(str(e))}</code>", parse_mode="HTML")
        await update.message.reply_text("🔙 <b>ＲＥＴＵＲＮＩＮＧ ＴＯ ＭＡＩＮ ＭＥＮＵ...</b>", parse_mode="HTML", reply_markup=main_keyboard(int(uid)))


# ==================== REFER AND EARN ====================

async def refer_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id

    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    bot_info = await context.bot.get_me()
    referral_link = f"https://t.me/{bot_info.username}?start={uid}"
    successful_refers = get_referral_count(uid)
    bonus = get_referral_bonus()
    total_reward = float(load_referral_data().get(str(uid), {}).get("earned", 0.0))
    comm_line = ""
    if is_ref_commission_on() and calc_ref_commission() > 0:
        comm_line = f"<blockquote>💸 <b>ＰＬＵＳ {calc_ref_commission():g} BDT ＦＯＲ ＥＶＥＲＹ ＩＭＯ ＯＴＰ ＹＯＵＲ ＲＥＦＥＲＲＡＬＳ ＲＥＣＥＩＶＥ</b></blockquote>\n\n"

    refer_msg = (
        f"🟡🎁 <b>ＲＥＦＥＲ ＡＮＤ ＥＡＲＮ ＳＹＳＴＥＭ · ＭＩ ＴＥＡＭ</b> 🎁⚪\n\n"
        f"<blockquote>🚀 <b>ＩＮＶＩＴＥ ＦＲＩＥＮＤＳ &amp; ＥＡＲＮ {format_balance(bonus)} BDT ＥＡＣＨ!</b> 💸</blockquote>\n\n"
        f"{comm_line}"
        f"<b>🔗 ＹＯＵＲ ＲＥＦＥＲＲＡＬ ＬＩＮＫ:</b>\n"
        f"<blockquote><code>{referral_link}</code></blockquote>\n\n"
        f"<b>📊 ＹＯＵＲ ＳＴＡＴＳ:</b>\n"
        f"<blockquote>👥 <b>ＴＯＴＡＬ ＲＥＦＥＲＳ: {successful_refers}</b>\n"
        f"💰 <b>ＴＯＴＡＬ ＥＡＲＮＥＤ: {format_balance(total_reward)} BDT</b></blockquote>\n\n"
        f"✨ <b>ＳＨＡＲＥ ＬＩＮＫ &amp; ＥＡＲＮ ＭＯＮＥＹ!</b> ✨"
    )

    await update.message.reply_text(
        refer_msg,
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup([[
            gold_btn("YOUR REFERRAL", callback_data=f"my_ref_{uid}")
        ]]),
    )


# ==================== WITHDRAW FUNCTIONS ====================

async def withdraw_method_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    uid = update.effective_user.id

    if text == f"❌ {to_bold_sans('CANCEL')}":
        context.user_data["withdraw_mode"] = None
        await update.message.reply_text("❌ <b>ＷＩＴＨＤＲＡＷ ＣＡＮＣＥＬＬＥＤ</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    label_to_key = {v: k for k, v in PAYMENT_METHOD_LABELS.items() if is_payment_method_enabled(k)}
    method_map = {v: PAYMENT_METHOD_NAMES[k] for k, v in PAYMENT_METHOD_LABELS.items() if is_payment_method_enabled(k)}
    if text in method_map:
        balance = get_user(uid)["balance"]
        method_key = label_to_key[text]
        context.user_data["withdraw_method"] = method_map[text]
        context.user_data["withdraw_method_key"] = method_key
        context.user_data["withdraw_mode"] = "amount"
        msg = (
            f"<blockquote>💸 <b>ＳＥＮＤ ＹＯＵＲ ＡＭＯＵＮＴ!</b>\n"
            f"💵 <b>ＴＯＴＡＬ ＢＡＬＡＮＣＥ: {format_balance(balance)} BDT</b></blockquote>\n\n"
            f"<blockquote>📉 <b>ＭＩＮＩＭＵＭ ＷＩＴＨＤＲＡＷ {get_min_withdraw(method_key):.0f} BDT</b></blockquote>"
        )
        await update.message.reply_text(msg, parse_mode="HTML", reply_markup=cancel_keyboard())
    else:
        await update.message.reply_text("⚠️ <b>ＰＬＥＡＳＥ ＳＥＬＥＣＴ Ａ ＶＡＬＩＤ ＰＡＹＭＥＮＴ ＭＥＴＨＯＤ!</b>", parse_mode="HTML", reply_markup=withdraw_method_keyboard())


async def withdraw_amount_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    uid = update.effective_user.id

    if text == f"❌ {to_bold_sans('CANCEL')}":
        context.user_data["withdraw_mode"] = None
        await update.message.reply_text("❌ <b>ＷＩＴＨＤＲＡＷ ＣＡＮＣＥＬＬＥＤ</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    try:
        amount = float(text)
    except Exception:
        await update.message.reply_text("⚠️ <b>ＰＬＥＡＳＥ ＳＥＮＤ Ａ ＶＡＬＩＤ ＡＭＯＵＮＴ!</b>", parse_mode="HTML", reply_markup=cancel_keyboard())
        return

    balance = get_user(uid)["balance"]
    min_withdraw = get_min_withdraw(context.user_data.get("withdraw_method_key"))
    if amount < min_withdraw or amount > MAX_WITHDRAW:
        await update.message.reply_text(f"📉 <b>ＭＩＮ: {min_withdraw:.0f} BDT | ＭＡＸ: {MAX_WITHDRAW} BDT</b>", parse_mode="HTML", reply_markup=cancel_keyboard())
        return
    if amount > balance:
        await update.message.reply_text("🚫 <b>ＩＮＳＵＦＦＩＣＩＥＮＴ ＢＡＬＡＮＣＥ!</b>", parse_mode="HTML", reply_markup=cancel_keyboard())
        return

    context.user_data["withdraw_amount"] = amount
    context.user_data["withdraw_mode"] = "number"

    method_key = context.user_data.get("withdraw_method_key")
    if method_key == "pm_binance":
        await update.message.reply_text(
            "🆔 <b>ＰＬＥＡＳＥ ＳＥＮＤ ＹＯＵＲ ＢＩＮＡＮＣＥ ＩＤ!</b>\n\n<blockquote>🔢 <b>ＥＸＡＭＰＬＥ: 432767980</b></blockquote>",
            parse_mode="HTML",
            reply_markup=cancel_keyboard(),
        )
    else:
        await update.message.reply_text(
            "📞 <b>ＰＬＥＡＳＥ ＳＥＮＤ ＹＯＵＲ ＰＡＹＭＥＮＴ ＮＵＭＢＥＲ!</b>\n\n<blockquote>🔢 <b>ＥＸＡＭＰＬＥ: 017XXXXXXXX</b></blockquote>",
            parse_mode="HTML",
            reply_markup=cancel_keyboard(),
        )


async def withdraw_number_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    uid = update.effective_user.id

    if text == f"❌ {to_bold_sans('CANCEL')}":
        context.user_data["withdraw_mode"] = None
        await update.message.reply_text("❌ <b>ＷＩＴＨＤＲＡＷ ＣＡＮＣＥＬＬＥＤ</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    method_key = context.user_data.get("withdraw_method_key")
    is_binance = method_key == "pm_binance"

    if is_binance:
        if not is_valid_binance_id(text):
            await update.message.reply_text("⚠️ <b>ＰＬＥＡＳＥ ＳＥＮＤ Ａ ＶＡＬＩＤ ＢＩＮＡＮＣＥ ＩＤ!</b>", parse_mode="HTML", reply_markup=cancel_keyboard())
            return
    else:
        if not is_valid_bangladesh_number(text):
            await update.message.reply_text("⚠️ <b>ＰＬＥＡＳＥ ＳＥＮＤ ＶＡＬＩＤ ＮＵＭＢＥＲ! 017XXXXXXXX</b>", parse_mode="HTML", reply_markup=cancel_keyboard())
            return

    method = context.user_data.get("withdraw_method")
    amount = context.user_data.get("withdraw_amount")
    payment_id = generate_payment_id()

    context.user_data["temp_withdraw"] = {
        "method": method,
        "amount": amount,
        "number": text,
        "payment_id": payment_id,
    }

    number_label = "ＢＩＮＡＮＣＥ ＩＤ" if is_binance else "ＮＵＭＢＥＲ"
    msg = (
        "✨ <b>ＹＯＵＲ ＰＡＹＭＥＮＴ ＤＥＴＡＩＬＳ!</b> ✨\n\n"
        f"<blockquote>📝 <b>ＭＥＴＨＯＤ: {to_bold_sans(method)}</b>\n"
        f"📞 <b>{number_label}: {html.escape(to_bold_sans(text))}</b>\n\n"
        f"✅ <b>ＣＯＲＲＥＣＴ → ＣＯＮＦＩＲＭ</b>\n❌ <b>ＷＲＯＮＧ → ＣＡＮＣＥＬ</b></blockquote>"
    )
    await update.message.reply_text(
        msg,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[
            silver_btn("CANCEL", callback_data="withdraw_cancel"),
            gold_btn("CONFIRM", callback_data="withdraw_confirm"),
        ]]),
    )


async def process_withdraw_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    await query.answer()

    temp_data = context.user_data.get("temp_withdraw")
    if not temp_data:
        await query.message.reply_text("⚠️ <b>ＳＥＳＳＩＯＮ ＥＸＰＩＲＥＤ.</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    context.user_data["temp_withdraw"] = None
    context.user_data["withdraw_mode"] = None

    method = temp_data["method"]
    amount = temp_data["amount"]
    payment_number = temp_data["number"]
    payment_id = temp_data["payment_id"]

    new_balance = await try_deduct_balance(uid, amount)
    if new_balance is None:
        await query.message.edit_text("🚫 <b>ＩＮＳＵＦＦＩＣＩＥＮＴ ＢＡＬＡＮＣＥ!</b>", parse_mode="HTML")
        return

    wr = load_withdraw_requests()
    wr[str(payment_id)] = {
        "user_id": uid,
        "method": method,
        "amount": amount,
        "number": payment_number,
        "payment_id": payment_id,
        "status": "pending",
        "timestamp": datetime.now().isoformat(),
    }
    save_withdraw_requests(wr)

    number_label = "ＢＩＮＡＮＣＥ ＩＤ" if method == "BINANCE" else "ＮＵＭＢＥＲ"

    await query.message.edit_text(
        f"✅ <b>ＷＩＴＨＤＲＡＷＡＬ ＲＥＱＵＥＳＴ ＳＵＢＭＩＴＴＥＤ</b> ✅\n\n"
        f"<blockquote>📝 <b>ＭＥＴＨＯＤ:</b> <code>{to_bold_sans(method)}</code>\n"
        f"📞 <b>{number_label}:</b> <code>{html.escape(payment_number)}</code>\n"
        f"💰 <b>ＡＭＯＵＮＴ:</b> <code>{format_balance(amount)} BDT</code>\n"
        f"🆔 <b>ＩＤ:</b> <code>{payment_id}</code></blockquote>",
        parse_mode="HTML",
    )
    await context.bot.send_message(uid, "🎉 <b>ＷＩＴＨＤＲＡＷ ＲＥＱＵＥＳＴ ＳＵＢＭＩＴＴＥＤ!</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))

    usd_line = f"\n💵 <b>ＵＳＤ (≈{BDT_TO_USD_RATE} BDT/$):</b> <code>{amount / BDT_TO_USD_RATE:.2f} USD</code>" if method == "BINANCE" else ""
    admin_msg = (
        f"✅ <b>ＮＥＷ ＷＩＴＨＤＲＡＷＡＬ ＲＥＱＵＥＳＴ</b>\n\n"
        f"<blockquote>🆔 <b>ＵＳＥＲ:</b> <code>{uid}</code>\n"
        f"📝 <b>ＭＥＴＨＯＤ:</b> <code>{to_bold_sans(method)}</code>\n"
        f"📞 <b>{number_label}:</b> <code>{html.escape(payment_number)}</code>\n"
        f"💰 <b>ＡＭＯＵＮＴ:</b> <code>{format_balance(amount)} BDT</code>{usd_line}\n"
        f"🆔 <b>ＩＤ:</b> <code>{payment_id}</code></blockquote>"
    )
    admin_kb = InlineKeyboardMarkup([[
        silver_btn("REJECT", callback_data=f"admin_reject_{payment_id}"),
        gold_btn("APPROVE", callback_data=f"admin_approve_{payment_id}"),
    ]])
    for admin_id in ADMINS:
        try:
            await context.bot.send_message(admin_id, admin_msg, parse_mode="HTML", reply_markup=admin_kb)
        except Exception as e:
            print(f"Admin notify fail {admin_id}: {e}")


async def process_withdraw_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    await query.answer()
    context.user_data["temp_withdraw"] = None
    context.user_data["withdraw_mode"] = None
    await query.message.edit_text("❌ <b>ＷＩＴＨＤＲＡＷ ＣＡＮＣＥＬＬＥＤ</b>", parse_mode="HTML")
    await context.bot.send_message(uid, tr(uid, "menu_prompt"), parse_mode="HTML", reply_markup=main_keyboard(uid))


# ==================== ADMIN APPROVAL & MANAGEMENT ====================

async def admin_approve_withdraw(update, context, payment_id):
    query = update.callback_query
    await query.answer()
    wr = load_withdraw_requests()
    if payment_id not in wr:
        await query.message.reply_text("⚠️ <b>ＲＥＱＵＥＳＴ ＮＯＴ ＦＯＵＮＤ!</b>", parse_mode="HTML")
        return
    rd = wr[payment_id]
    if rd.get("status") in ("approved", "rejected"):
        await query.answer(f"⚠️ Already {rd.get('status')}, no action taken.", show_alert=True)
        return

    wr[payment_id]["status"] = "approved"
    save_withdraw_requests(wr)

    try:
        await context.bot.send_message(
            rd["user_id"],
            f"🎉 <b>ＷＩＴＨＤＲＡＷＡＬ ＡＰＰＲＯＶＥＤ!</b>\n\n"
            f"<blockquote>📝 <b>ＭＥＴＨＯＤ:</b> <code>{to_bold_sans(rd['method'])}</code>\n"
            f"📞 <b>ＮＵＭＢＥＲ:</b> <code>{html.escape(str(rd['number']))}</code>\n"
            f"💰 <b>ＡＭＯＵＮＴ:</b> <code>{format_balance(rd['amount'])} BDT</code></blockquote>",
            parse_mode="HTML",
        )
    except Exception:
        pass
    await query.message.edit_text(
        f"✅ <b>ＡＰＰＲＯＶＥＤ | ＵＳＥＲ: <code>{rd['user_id']}</code> | ＡＭＯＵＮＴ: <code>{format_balance(rd['amount'])} BDT</code></b>",
        parse_mode="HTML",
        reply_markup=None,
    )


async def admin_reject_withdraw(update, context, payment_id):
    query = update.callback_query
    await query.answer()
    wr = load_withdraw_requests()
    if payment_id not in wr:
        await query.message.reply_text("⚠️ <b>ＲＥＱＵＥＳＴ ＮＯＴ ＦＯＵＮＤ!</b>", parse_mode="HTML")
        return
    rd = wr[payment_id]
    if rd.get("status") in ("approved", "rejected"):
        await query.answer(f"⚠️ Already {rd.get('status')}, no action taken.", show_alert=True)
        return

    wr[payment_id]["status"] = "rejected"
    save_withdraw_requests(wr)

    new_balance = await update_db_balance(rd["user_id"], rd["amount"])
    try:
        await context.bot.send_message(
            rd["user_id"],
            f"❌ <b>ＷＩＴＨＤＲＡＷＡＬ ＲＥＱＵＥＳＴ ＲＥＪＥＣＴＥＤ</b>\n\n"
            f"<blockquote>💰 <b>ＡＭＯＵＮＴ ＲＥＦＵＮＤＥＤ:</b> <code>{format_balance(rd['amount'])} BDT</code>\n"
            f"💵 <b>ＮＥＷ ＢＡＬＡＮＣＥ:</b> <code>{format_balance(new_balance)} BDT</code></blockquote>\n\n"
            f"<b>ＣＯＮＴＡＣＴ ＡＤＭＩＮ ＦＯＲ ＭＯＲＥ ＩＮＦＯ.</b>",
            parse_mode="HTML",
        )
    except Exception:
        pass
    await query.message.edit_text(
        f"❌ <b>ＲＥＪＥＣＴＥＤ &amp; ＲＥＦＵＮＤＥＤ | ＵＳＥＲ: <code>{rd['user_id']}</code> | ＡＭＯＵＮＴ: <code>{format_balance(rd['amount'])} BDT</code></b>",
        parse_mode="HTML",
        reply_markup=None,
    )


async def admin_add_balance_start(update, context):
    context.user_data["add_balance_mode"] = True
    context.user_data["remove_balance_mode"] = False
    await update.message.reply_text("💰 <b>ＳＥＮＤ ＵＳＥＲ ＩＤ ＴＯ ＡＤＤ ＢＡＬＡＮＣＥ:</b>", parse_mode="HTML", reply_markup=cancel_keyboard())


async def admin_remove_balance_start(update, context):
    context.user_data["remove_balance_mode"] = True
    context.user_data["add_balance_mode"] = False
    await update.message.reply_text("💸 <b>ＳＥＮＤ ＵＳＥＲ ＩＤ ＴＯ ＲＥＭＯＶＥ ＢＡＬＡＮＣＥ:</b>", parse_mode="HTML", reply_markup=cancel_keyboard())


async def process_add_balance_user(update, context):
    uid_to_add = update.message.text.strip()
    if not uid_to_add.isdigit():
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＵＳＥＲ ＩＤ!</b>", parse_mode="HTML")
        return
    uid_to_add_int = int(uid_to_add)
    if not user_exists(uid_to_add_int):
        await update.message.reply_text("❌ <b>ＵＳＥＲ ＮＯＴ ＦＯＵＮＤ!</b>", parse_mode="HTML")
        context.user_data["add_balance_mode"] = False
        return
    context.user_data["pending_add_user"] = uid_to_add_int
    await update.message.reply_text("💵 <b>ＳＥＮＤ ＡＭＯＵＮＴ ＴＯ ＡＤＤ:</b>", parse_mode="HTML")


async def process_remove_balance_user(update, context):
    uid_to_remove = update.message.text.strip()
    if not uid_to_remove.isdigit():
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＵＳＥＲ ＩＤ!</b>", parse_mode="HTML")
        return
    uid_to_remove_int = int(uid_to_remove)
    if not user_exists(uid_to_remove_int):
        await update.message.reply_text("❌ <b>ＵＳＥＲ ＮＯＴ ＦＯＵＮＤ!</b>", parse_mode="HTML")
        context.user_data["remove_balance_mode"] = False
        return
    context.user_data["pending_remove_user"] = uid_to_remove_int
    await update.message.reply_text("💸 <b>ＳＥＮＤ ＡＭＯＵＮＴ ＴＯ ＲＥＭＯＶＥ:</b>", parse_mode="HTML")


async def process_add_balance_amount(update, context):
    try:
        amount = float(update.message.text.strip())
        if amount <= 0:
            raise ValueError
    except Exception:
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＡＭＯＵＮＴ!</b>", parse_mode="HTML")
        return
    uid = context.user_data.get("pending_add_user")
    if not uid:
        context.user_data["add_balance_mode"] = False
        await update.message.reply_text("⚠️ <b>ＳＥＳＳＩＯＮ ＥＸＰＩＲＥＤ.</b>", parse_mode="HTML")
        return
    new_balance = await update_db_balance(uid, amount)
    await update.message.reply_text(
        f"✅ <b>ＡＤＤ ＢＡＬＡＮＣＥ ＳＵＣＣＥＳＳＦＵＬ</b>\n🆔 <b>ＵＳＥＲ:</b> <code>{uid}</code>\n"
        f"💰 <b>ＡＤＤＥＤ:</b> <code>{format_balance(amount)} BDT</code>\n"
        f"📈 <b>ＮＥＷ ＢＡＬＡＮＣＥ:</b> <code>{format_balance(new_balance)} BDT</code>",
        parse_mode="HTML",
        reply_markup=system_config_keyboard(),
    )
    try:
        await context.bot.send_message(
            uid,
            f"🎉 <b>ＡＤＭＩＮ ＡＤＤＥＤ</b> <code>{format_balance(amount)} BDT</code> <b>ＴＯ ＹＯＵＲ ＡＣＣＯＵＮＴ!</b>\n💵 <b>ＮＥＷ ＢＡＬＡＮＣＥ:</b> <code>{format_balance(new_balance)} BDT</code>",
            parse_mode="HTML",
        )
    except Exception:
        pass
    context.user_data["add_balance_mode"] = False
    context.user_data["pending_add_user"] = None


async def process_remove_balance_amount(update, context):
    try:
        amount = float(update.message.text.strip())
        if amount <= 0:
            raise ValueError
    except Exception:
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＡＭＯＵＮＴ!</b>", parse_mode="HTML")
        return
    uid = context.user_data.get("pending_remove_user")
    if not uid:
        context.user_data["remove_balance_mode"] = False
        await update.message.reply_text("⚠️ <b>ＳＥＳＳＩＯＮ ＥＸＰＩＲＥＤ.</b>", parse_mode="HTML")
        return
    old_balance = get_user(uid).get("balance", 0)
    if amount > old_balance:
        await update.message.reply_text(f"❌ <b>ＩＮＳＵＦＦＩＣＩＥＮＴ ＢＡＬＡＮＣＥ! ＣＵＲＲＥＮＴ: {format_balance(old_balance)} BDT</b>", parse_mode="HTML")
        context.user_data["remove_balance_mode"] = False
        context.user_data["pending_remove_user"] = None
        return
    new_balance = await update_db_balance(uid, -amount)
    await update.message.reply_text(
        f"✅ <b>ＲＥＭＯＶＥ ＢＡＬＡＮＣＥ ＳＵＣＣＥＳＳＦＵＬ</b>\n🆔 <b>ＵＳＥＲ:</b> <code>{uid}</code>\n"
        f"💸 <b>ＲＥＭＯＶＥＤ:</b> <code>{format_balance(amount)} BDT</code>\n"
        f"📉 <b>ＮＥＷ ＢＡＬＡＮＣＥ:</b> <code>{format_balance(new_balance)} BDT</code>",
        parse_mode="HTML",
        reply_markup=system_config_keyboard(),
    )
    try:
        await context.bot.send_message(
            uid,
            f"⚠️ <b>ＡＤＭＩＮ ＲＥＭＯＶＥＤ</b> <code>{format_balance(amount)} BDT</code> <b>ＦＲＯＭ ＹＯＵＲ ＡＣＣＯＵＮＴ!</b>\n💵 <b>ＮＥＷ ＢＡＬＡＮＣＥ:</b> <code>{format_balance(new_balance)} BDT</code>",
            parse_mode="HTML",
        )
    except Exception:
        pass
    context.user_data["remove_balance_mode"] = False
    context.user_data["pending_remove_user"] = None


async def admin_otp_rate_start(update, context):
    context.user_data["otp_rate_mode"] = True
    current = get_otp_rate()
    await update.message.reply_text(
        f"💱 <b>ＣＵＲＲＥＮＴ ＯＴＰ ＲＡＴＥ:</b> <code>{current:.2f} BDT</code>\n\n💵 <b>ＳＥＮＤ ＴＨＥ ＮＥＷ ＲＡＴＥ (ｅ.ｇ. 0.60):</b>",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )


async def process_otp_rate_amount(update, context):
    context.user_data["otp_rate_mode"] = False
    try:
        new_rate = float(update.message.text.strip())
        if new_rate <= 0:
            raise ValueError
    except (TypeError, ValueError):
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＲＡＴＥ! ＳＥＮＤ Ａ ＰＯＳＩＴＩＶＥ ＮＵＭＢＥＲ, ｅ.ｇ. 0.60</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
        return
    set_otp_rate(new_rate)
    await update.message.reply_text(
        f"✅ <b>ＯＴＰ ＲＡＴＥ ＵＰＤＡＴＥＤ</b>\n💱 <b>ＮＥＷ ＲＡＴＥ:</b> <code>{new_rate:.2f} BDT</code> <b>ＰＥＲ ＯＴＰ</b>",
        parse_mode="HTML",
        reply_markup=system_config_keyboard(),
    )


async def admin_ban_user_start(update, context):
    context.user_data["admin_ban_mode"] = True
    context.user_data["admin_unban_mode"] = False
    await update.message.reply_text("🚫 <b>ＳＥＮＤ ＴＥＬＥＧＲＡＭ ＩＤ ＴＯ ＢＡＮ ＵＳＥＲ:</b>", parse_mode="HTML", reply_markup=cancel_keyboard())


async def admin_unban_user_start(update, context):
    context.user_data["admin_unban_mode"] = True
    context.user_data["admin_ban_mode"] = False
    await update.message.reply_text("🔓 <b>ＳＥＮＤ ＴＥＬＥＧＲＡＭ ＩＤ ＴＯ ＵＮＢＡＮ ＵＳＥＲ:</b>", parse_mode="HTML", reply_markup=cancel_keyboard())


async def process_ban_user(update, context):
    uid_to_ban = update.message.text.strip()
    if not uid_to_ban.isdigit():
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＵＳＥＲ ＩＤ!</b>", parse_mode="HTML")
        return
    uid_to_ban_int = int(uid_to_ban)
    if is_user_banned(uid_to_ban_int):
        await update.message.reply_text("⚠️ <b>ＵＳＥＲ ＩＳ ＡＬＲＥＡＤＹ ＢＡＮＮＥＤ!</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
        context.user_data["admin_ban_mode"] = False
        return
    ban_user(uid_to_ban_int)
    try:
        await context.bot.send_message(uid_to_ban_int, "🚫 <b>ＹＯＵ ＨＡＶＥ ＢＥＥＮ ＢＡＮＮＥＤ</b>\n📞 <b>ＣＯＮＴＡＣＴ ＳＵＰＰＯＲＴ.</b>", parse_mode="HTML")
    except Exception:
        pass
    await update.message.reply_text(f"✅ <b>ＵＳＥＲ</b> <code>{uid_to_ban}</code> <b>ＢＡＮＮＥＤ!</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
    context.user_data["admin_ban_mode"] = False


async def process_unban_user(update, context):
    uid_to_unban = update.message.text.strip()
    if not uid_to_unban.isdigit():
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＵＳＥＲ ＩＤ!</b>", parse_mode="HTML")
        return
    uid_to_unban_int = int(uid_to_unban)
    if not is_user_banned(uid_to_unban_int):
        await update.message.reply_text("⚠️ <b>ＴＨＩＳ ＵＳＥＲ ＩＳ ＮＯＴ ＢＡＮＮＥＤ!</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
        context.user_data["admin_unban_mode"] = False
        return
    unban_user(uid_to_unban_int)
    try:
        await context.bot.send_message(uid_to_unban_int, "✅ <b>ＹＯＵ ＨＡＶＥ ＢＥＥＮ ＵＮＢＡＮＮＥＤ! ＵＳＥ /start</b>", parse_mode="HTML")
    except Exception:
        pass
    await update.message.reply_text(f"✅ <b>ＵＳＥＲ</b> <code>{uid_to_unban}</code> <b>ＵＮＢＡＮＮＥＤ!</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
    context.user_data["admin_unban_mode"] = False


async def show_banned_users_list(update, context):
    banned_list = load_banned_users()
    if not banned_list:
        await update.message.reply_text("📜 <b>ＮＯ ＢＡＮＮＥＤ ＵＳＥＲＳ.</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
        return
    text = "📜 <b>ＢＡＮＮＥＤ ＵＳＥＲ ＬＩＳＴ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
    for i, uid in enumerate(banned_list, 1):
        text += f"<b>{i}.</b> <code>{uid}</code>\n"
    text += f"\n<b>📊 ＴＯＴＡＬ: {len(banned_list)}</b>"
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=system_config_keyboard())


async def show_pending_withdraws(update, context):
    wr = load_withdraw_requests()
    pending = [v for v in wr.values() if v.get("status") == "pending"]
    if not pending:
        await update.message.reply_text("⏳ <b>ＮＯ ＰＥＮＤＩＮＧ ＷＩＴＨＤＲＡＷＡＬ ＲＥＱＵＥＳＴＳ.</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
        return
    for rd in pending[:15]:
        pid = rd["payment_id"]
        msg = (
            f"⏳ <b>ＰＥＮＤＩＮＧ ＷＩＴＨＤＲＡＷ</b>\n"
            f"<blockquote>🆔 <b>ＵＳＥＲ:</b> <code>{rd['user_id']}</code>\n"
            f"📝 <b>ＭＥＴＨＯＤ:</b> <code>{to_bold_sans(rd['method'])}</code>\n"
            f"📞 <b>ＡＣＣ:</b> <code>{html.escape(str(rd['number']))}</code>\n"
            f"💰 <b>ＡＭＯＵＮＴ:</b> <code>{format_balance(rd['amount'])} BDT</code>\n"
            f"🆔 <b>ＩＤ:</b> <code>{pid}</code></blockquote>"
        )
        kb = InlineKeyboardMarkup([[
            silver_btn("REJECT", callback_data=f"admin_reject_{pid}"),
            gold_btn("APPROVE", callback_data=f"admin_approve_{pid}"),
        ]])
        await update.message.reply_text(msg, parse_mode="HTML", reply_markup=kb)


async def show_user_inspect(update, context, target_uid_str: str):
    if not target_uid_str.isdigit():
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＵＳＥＲ ＩＤ!</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
        return
    u_info = get_user(int(target_uid_str))
    st = get_user_stats(int(target_uid_str))
    banned_txt = "🚫 <b>ＢＡＮＮＥＤ</b>" if is_user_banned(int(target_uid_str)) else "✅ <b>ＡＣＴＩＶＥ</b>"
    ref_cnt = get_referral_count(int(target_uid_str))
    msg = (
        f"🔎 <b>ＵＳＥＲ ＩＮＳＰＥＣＴ · ＭＩ ＴＥＡＭ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>🆔 <b>ＩＤ:</b> <code>{target_uid_str}</code>\n"
        f"👤 <b>Ｎａｍｅ:</b> <b>{html.escape(to_bold_sans(u_info.get('full_name') or 'N/A'))}</b>\n"
        f"🔹 <b>ＵＳＥＲＮＡＭＥ:</b> @{html.escape(to_bold_sans(u_info.get('username') or 'none'))}\n"
        f"🚦 <b>ＳＴＡＴＵＳ:</b> {banned_txt}\n"
        f"💵 <b>ＢＡＬＡＮＣＥ:</b> <b>{format_balance(u_info.get('balance', 0))} BDT</b>\n"
        f"👥 <b>ＲＥＦＥＲＲＡＬＳ:</b> <code>{ref_cnt}</code>\n"
        f"📱 <b>ＴＯＴＡＬ ＩＭＯ ＮＵＭＢＥＲＳ:</b> <code>{st['total_numbers']}</code>\n"
        f"🔐 <b>ＴＯＴＡＬ ＩＭＯ ＯＴＰＳ:</b> <code>{st['total_otps']}</code></blockquote>"
    )
    await update.message.reply_text(msg, parse_mode="HTML", reply_markup=user_management_keyboard())


def _build_manage_services_rows(services):
    disabled = get_disabled_services()
    buttons = []
    for i, svc in enumerate(services):
        sid = svc.get("sid", f"IMO {i+1}")
        is_off = sid in disabled
        status = "❌" if is_off else "✅"
        btn_fn = gold_btn if i % 2 == 0 else silver_btn
        buttons.append(
            btn_fn(f"{status} {sid}", callback_data=f"togsvc_{i}")
        )
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([silver_btn("CLOSE", callback_data="close_admin_menu")])
    return rows


async def show_manage_services_menu(update, context):
    services = get_cached_services()
    if not services:
        await _do_liveaccess_fetch()
        services = get_cached_services()
    if not services:
        await update.message.reply_text(
            "⚠️ <b>ＮＯ ＩＭＯ ＳＥＲＶＩＣＥＳ ＡＲＥ ＬＯＡＤＥＤ ＹＥＴ.</b>",
            parse_mode="HTML",
            reply_markup=system_config_keyboard(),
        )
        return
    context.user_data["admin_svc_list"] = services
    await update.message.reply_text(
        "📡 <b>ＭＡＮＡＧＥ ＩＭＯ ＳＥＲＶＩＣＥＳ</b>\n\n"
        "<blockquote>✅ <b>ＳＨＯＷＮ ＴＯ ＵＳＥＲＳ | ❌ ＨＩＤＤＥＮ ＦＲＯＭ ＵＳＥＲＳ</b>\n"
        "<b>ＯＮＬＹ ＩＭＯ ＳＥＲＶＩＣＥＳ ＡＲＥ ＡＣＴＩＶＥ ＩＮ ＴＨＩＳ ＢＯＴ.</b></blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(_build_manage_services_rows(services)),
    )


def _build_payment_management_rows():
    flags = get_payment_flags()
    buttons = []
    for idx, (key, label) in enumerate(PAYMENT_METHOD_LABELS.items()):
        enabled = flags.get(key, True)
        status = "✅" if enabled else "❌"
        btn_fn = gold_btn if idx % 2 == 0 else silver_btn
        buttons.append(
            btn_fn(f"{status} {label}", callback_data=f"togpay_{key}")
        )
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([gold_btn("MINIMUM WITHDRAW LIMITS", callback_data="minwd_menu")])
    rows.append([silver_btn("CLOSE", callback_data="close_admin_menu")])
    return rows


def _build_min_withdraw_menu_rows():
    amounts = get_min_withdraw_map()
    buttons = []
    for idx, key in enumerate(PAYMENT_METHOD_LABELS):
        btn_fn = gold_btn if idx % 2 == 0 else silver_btn
        buttons.append(btn_fn(f"{PAYMENT_METHOD_LABELS[key]}: {amounts[key]:.0f} BDT", callback_data=f"selminwd_{key}"))
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([silver_btn("BACK", callback_data="minwd_back")])
    return rows


async def show_payment_management_menu(update, context):
    await update.message.reply_text(
        "💳 <b>ＰＡＹＭＥＮＴ ＳＥＴＵＰ</b>\n\n"
        "<blockquote>✅ <b>ＳＨＯＷＮ ＴＯ ＵＳＥＲＳ | ❌ ＨＩＤＤＥＮ ＦＲＯＭ ＷＩＴＨＤＲＡＷ ＬＩＳＴ</b></blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(_build_payment_management_rows()),
    )


async def admin_min_withdraw_start(update, context, key):
    context.user_data["min_withdraw_mode"] = True
    context.user_data["min_withdraw_target"] = key
    current = get_min_withdraw(key)
    await update.effective_message.reply_text(
        f"📉 <b>{PAYMENT_METHOD_LABELS[key]} — ＣＵＲＲＥＮＴ ＭＩＮＩＭＵＭ ＷＩＴＨＤＲＡＷ:</b> <code>{current:.0f} BDT</code>\n\n💵 <b>ＳＥＮＤ ＴＨＥ ＮＥＷ ＭＩＮＩＭＵＭ (ｅ.ｇ. 50):</b>",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )


async def process_min_withdraw_amount(update, context):
    context.user_data["min_withdraw_mode"] = False
    key = context.user_data.get("min_withdraw_target")
    context.user_data["min_withdraw_target"] = None
    if key not in PAYMENT_METHOD_LABELS:
        await update.message.reply_text("⚠️ <b>ＳＥＳＳＩＯＮ ＥＸＰＩＲＥＤ.</b>", parse_mode="HTML", reply_markup=admin_main_keyboard())
        return
    try:
        new_amount = float(update.message.text.strip())
        if new_amount <= 0:
            raise ValueError
    except (TypeError, ValueError):
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＡＭＯＵＮＴ! ＳＥＮＤ Ａ ＰＯＳＩＴＩＶＥ ＮＵＭＢＥＲ, ｅ.ｇ. 50</b>", parse_mode="HTML", reply_markup=admin_main_keyboard())
        return
    set_min_withdraw(key, new_amount)
    await update.message.reply_text(
        f"✅ <b>ＭＩＮＩＭＵＭ ＷＩＴＨＤＲＡＷ ＵＰＤＡＴＥＤ</b>\n<b>{PAYMENT_METHOD_LABELS[key]} — ＮＥＷ ＭＩＮＩＭＵＭ:</b> <code>{new_amount:.0f} BDT</code>",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard(),
    )


def _build_manage_buttons_rows():
    flags = get_button_flags()
    buttons = []
    for idx, (key, label) in enumerate(BUTTON_FLAG_LABELS.items()):
        enabled = flags.get(key, True)
        status = "✅" if enabled else "❌"
        btn_fn = gold_btn if idx % 2 == 0 else silver_btn
        buttons.append(
            btn_fn(f"{status} {label}", callback_data=f"togbtn_{key}")
        )
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([silver_btn("CLOSE", callback_data="close_admin_menu")])
    return rows


async def show_manage_buttons_menu(update, context):
    await update.message.reply_text(
        "🔘 <b>ＭＡＮＡＧＥ ＢＵＴＴＯＮＳ</b>\n\n<blockquote><b>ＴＡＰ Ａ ＢＵＴＴＯＮ ＴＯ ＳＨＯＷ ＯＲ ＨＩＤＥ ＩＴ ＦＲＯＭ ＵＳＥＲＳ.</b></blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(_build_manage_buttons_rows()),
    )


def _build_number_manage_rows():
    on = is_old_number_delete_on()
    v2 = is_number_template_v2_on()
    return [
        [gold_btn(f"{'✅' if on else '❌'} OLD NUMBER DELETE: {'ON' if on else 'OFF'}", callback_data="togoldnum")],
        [silver_btn(f"{'✅' if v2 else '❌'} FIRE CARD V2: {'ON' if v2 else 'OFF'}", callback_data="togtplv2")],
        [silver_btn("CLOSE", callback_data="close_admin_menu")],
    ]


async def show_number_manage_menu(update, context):
    await update.message.reply_text(
        "🔢 <b>ＮＵＭＢＥＲ ＭＡＮＡＧＥ</b>\n\n"
        "<blockquote>❌ <b>ＯＦＦ = ＫＥＥＰ ＯＬＤ ＮＵＭＢＥＲ ＭＥＳＳＡＧＥ</b>\n"
        "✅ <b>ＯＮ = ＡＵＴＯ-ＤＥＬＥＴＥ ＯＬＤ ＮＵＭＢＥＲ ＯＮ ＮＥＷ ＩＭＯ ＮＵＭＢＥＲ</b></blockquote>\n\n"
        "<blockquote>🟡 <b>ＦＩＲＥ ＣＡＲＤ Ｖ２</b>\n"
        "✅ <b>ＯＮ = ＳＴＹＬＩＳＨ ＢＯＬＤ ＯＴＰ ＣＡＲＤ ＷＩＴＨ ＵＳＥＲ ＰＨＯＴＯ</b></blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(_build_number_manage_rows()),
    )


def _build_refer_control_rows():
    on = is_ref_commission_on()
    return [
        [gold_btn(f"REFER BONUS: {get_referral_bonus():.2f} BDT", callback_data="refctl_bonus")],
        [silver_btn(f"{'✅' if on else '❌'} OTP COMMISSION: {'ON' if on else 'OFF'}", callback_data="refctl_tog")],
        [gold_btn(f"COMMISSION PER OTP: {get_ref_commission():.2f} BDT", callback_data="refctl_comm")],
        [silver_btn("CLOSE", callback_data="close_admin_menu")],
    ]


def _refer_control_text():
    return (
        "🎁 <b>ＲＥＦＥＲ ＣＯＮＴＲＯＬ</b>\n\n"
        f"<blockquote>🎁 <b>ＲＥＦＥＲ ＢＯＮＵＳ</b>: <code>{get_referral_bonus():.2f} BDT</code> <b>ＰＥＲ ＮＥＷ ＲＥＦＥＲＲＥＤ ＵＳＥＲ.</b></blockquote>\n\n"
        f"<blockquote>💸 <b>ＯＴＰ ＣＯＭＭＩＳＳＩＯＮ</b> (<b>{'ON' if is_ref_commission_on() else 'OFF'}</b>): <code>{get_ref_commission():.2f} BDT</code> <b>ＰＥＲ ＩＭＯ ＯＴＰ.</b></blockquote>"
    )


async def show_refer_control_menu(update, context):
    await update.message.reply_text(
        _refer_control_text(),
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(_build_refer_control_rows()),
    )


_REF_INPUT = {
    "bonus": ("referral_bonus", "REFER BONUS"),
    "comm": ("ref_commission", "COMMISSION PER OTP"),
}


async def process_ref_input(update, context):
    key = context.user_data.get("ref_input")
    context.user_data["ref_input"] = None
    setting, label = _REF_INPUT[key]
    try:
        value = float(update.message.text.strip())
        if value < 0:
            raise ValueError
    except (TypeError, ValueError):
        await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＡＭＯＵＮＴ! ＳＥＮＤ Ａ ＮＵＭＢＥＲ, ｅ.ｇ. 0.50</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
        return
    set_ref_setting(setting, value)
    await update.message.reply_text(f"✅ <b>{to_bold_sans(label)} ＵＰＤＡＴＥＤ:</b> <code>{value:.2f} BDT</code>", parse_mode="HTML", reply_markup=system_config_keyboard())
    await show_refer_control_menu(update, context)


# ==================== UNIVERSAL BROADCAST (TEXT / PHOTO / VIDEO / VOICE / AUDIO) ====================

async def execute_universal_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    all_uids = get_all_users()
    if not all_uids:
        await update.message.reply_text("❌ <b>ＮＯ ＵＳＥＲＳ ＦＯＵＮＤ!</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
        return

    status_msg = await update.message.reply_text(f"🚀 <b>ＢＲＯＡＤＣＡＳＴＩＮＧ ＴＯ {len(all_uids)} ＵＳＥＲＳ...</b>", parse_mode="HTML")
    success_cnt = 0
    fail_cnt = 0

    msg = update.message
    raw_caption = msg.caption or msg.text or ""
    styled_raw = to_bold_sans(raw_caption)
    formatted_caption = re.sub(r"(\d{3,}[xX]{3,})", r"<code>\1</code>", html.escape(styled_raw))

    for user_id_str in all_uids:
        target_id = int(user_id_str)
        try:
            if msg.photo:
                photo_file_id = msg.photo[-1].file_id
                cap = f"🟡📢 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＮＯＴＩＣＥ</b>\n\n<b>{formatted_caption}</b>" if formatted_caption else "🟡📢 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＮＯＴＩＣＥ</b>"
                await context.bot.send_photo(chat_id=target_id, photo=photo_file_id, caption=cap, parse_mode="HTML")
            elif msg.video:
                video_file_id = msg.video.file_id
                cap = f"🎬🟡 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＶＩＤＥＯ ＮＯＴＩＣＥ</b>\n\n<b>{formatted_caption}</b>" if formatted_caption else "🎬🟡 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＶＩＤＥＯ ＮＯＴＩＣＥ</b>"
                await context.bot.send_video(chat_id=target_id, video=video_file_id, caption=cap, parse_mode="HTML")
            elif msg.animation:
                anim_file_id = msg.animation.file_id
                cap = f"🎞️🟡 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＧＩＦ ＮＯＴＩＣＥ</b>\n\n<b>{formatted_caption}</b>" if formatted_caption else "🎞️🟡 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＧＩＦ ＮＯＴＩＣＥ</b>"
                await context.bot.send_animation(chat_id=target_id, animation=anim_file_id, caption=cap, parse_mode="HTML")
            elif msg.voice:
                cap = f"🎙️⚪ <b>ＭＩ ＴＥＡＭ ＶＯＩＣＥ ＮＯＴＩＣＥ</b>\n\n<b>{formatted_caption}</b>" if formatted_caption else "🎙️⚪ <b>ＭＩ ＴＥＡＭ ＶＯＩＣＥ ＮＯＴＩＣＥ</b>"
                await context.bot.send_voice(chat_id=target_id, voice=msg.voice.file_id, caption=cap, parse_mode="HTML")
            elif msg.audio:
                cap = f"🎵⚪ <b>ＭＩ ＴＥＡＭ ＡＵＤＩＯ ＮＯＴＩＣＥ</b>\n\n<b>{formatted_caption}</b>" if formatted_caption else "🎵⚪ <b>ＭＩ ＴＥＡＭ ＡＵＤＩＯ ＮＯＴＩＣＥ</b>"
                await context.bot.send_audio(chat_id=target_id, audio=msg.audio.file_id, caption=cap, parse_mode="HTML")
            else:
                payload_text = f"<blockquote>🟡📢 <b>ＡＤＭＩＮ ＮＯＴＩＣＥ · ＭＩ ＴＥＡＭ ＩＭＯ:</b></blockquote>\n\n<b>{formatted_caption}</b>"
                await context.bot.send_message(chat_id=target_id, text=payload_text, parse_mode="HTML")
            success_cnt += 1
        except Exception:
            fail_cnt += 1
        await asyncio.sleep(0.05)

    try:
        await status_msg.delete()
    except Exception:
        pass
    await context.bot.send_message(
        chat_id=uid,
        text=(
            f"✅ <b>ＢＲＯＡＤＣＡＳＴ ＣＯＭＰＬＥＴＥ</b>\n\n"
            f"<blockquote>✅ <b>ＳＵＣＣＥＳＳ: {success_cnt} ＵＳＥＲＳ</b>\n❌ <b>ＦＡＩＬＥＤ: {fail_cnt} ＵＳＥＲＳ</b></blockquote>"
        ),
        parse_mode="HTML",
        reply_markup=user_management_keyboard(),
    )


# ==================== MESSAGE HANDLER ====================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    uid = update.effective_user.id
    await remember_user_name(update.effective_user)

    if context.user_data.get("broadcast_mode") and is_admin(uid):
        if update.message.text and update.message.text.strip() in ("❌ CANCEL", f"❌ {to_bold_sans('CANCEL')}"):
            context.user_data["broadcast_mode"] = False
            await update.message.reply_text("❌ <b>ＢＲＯＡＤＣＡＳＴ ＣＡＮＣＥＬＬＥＤ.</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
            return
        context.user_data["broadcast_mode"] = False
        await execute_universal_broadcast(update, context)
        return

    if not update.message.text:
        return

    text = update.message.text.strip()

    if is_maintenance_on() and not is_admin(uid):
        await update.message.reply_text(tr(uid, "maintenance"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    if is_rate_limited(uid):
        return

    if text in ("🔙 BACK TO ADMIN", "🔙 BACK TO MAIN") and is_admin(uid):
        for flag in (
            "admin_ban_mode", "admin_unban_mode", "add_balance_mode", "remove_balance_mode",
            "otp_rate_mode", "min_withdraw_mode", "broadcast_mode",
        ):
            context.user_data[flag] = False
        for key in (
            "pending_add_user", "pending_remove_user", "ref_input",
            "min_withdraw_target", "mode",
        ):
            context.user_data[key] = None

        if text == "🔙 BACK TO ADMIN":
            context.user_data["user_management_mode"] = None
            context.user_data["system_config_mode"] = None
            context.user_data["admin_mode"] = "main"
            await update.message.reply_text("🔙 <b>ＢＡＣＫ ＴＯ ＡＤＭＩＮ ＰＡＮＥＬ.</b>", parse_mode="HTML", reply_markup=admin_main_keyboard())
        else:
            context.user_data["admin_mode"] = None
            await update.message.reply_text("🔙 <b>ＢＡＣＫ ＴＯ ＭＡＩＮ ＭＥＮＵ.</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    if context.user_data.get("withdraw_mode") == "select_method":
        await withdraw_method_selected(update, context)
        return
    if context.user_data.get("withdraw_mode") == "amount":
        await withdraw_amount_received(update, context)
        return
    if context.user_data.get("withdraw_mode") == "number":
        await withdraw_number_received(update, context)
        return

    if context.user_data.get("add_balance_mode") and is_admin(uid):
        if context.user_data.get("pending_add_user"):
            await process_add_balance_amount(update, context)
        else:
            await process_add_balance_user(update, context)
        return
    if context.user_data.get("remove_balance_mode") and is_admin(uid):
        if context.user_data.get("pending_remove_user"):
            await process_remove_balance_amount(update, context)
        else:
            await process_remove_balance_user(update, context)
        return
    if context.user_data.get("ref_input") and is_admin(uid):
        await process_ref_input(update, context)
        return
    if context.user_data.get("otp_rate_mode") and is_admin(uid):
        await process_otp_rate_amount(update, context)
        return
    if context.user_data.get("min_withdraw_mode") and is_admin(uid):
        await process_min_withdraw_amount(update, context)
        return
    if context.user_data.get("admin_ban_mode") and is_admin(uid):
        await process_ban_user(update, context)
        return
    if context.user_data.get("admin_unban_mode") and is_admin(uid):
        await process_unban_user(update, context)
        return

    if context.user_data.get("mode") == "user_inspect" and is_admin(uid):
        context.user_data["mode"] = None
        await show_user_inspect(update, context, text.strip())
        return

    if context.user_data.get("mode") == "create_promo" and is_admin(uid):
        context.user_data["mode"] = None
        parts = text.strip().split()
        if len(parts) < 2:
            await update.message.reply_text("❌ <b>ＦＯＲＭＡＴ:</b> <code>CODE AMOUNT [MAX_USES]</code>", parse_mode="HTML", reply_markup=admin_main_keyboard())
            return
        p_code = parts[0].upper()
        try:
            p_amt = float(parts[1])
            p_max = int(parts[2]) if len(parts) >= 3 else 50
            if p_amt <= 0 or p_max <= 0:
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＰＲＯＭＯ ＲＥＷＡＲＤ ＯＲ ＬＩＭＩＴ!</b>", parse_mode="HTML", reply_markup=admin_main_keyboard())
            return
        create_promo_code(p_code, p_amt, p_max)
        await update.message.reply_text(
            f"✅ <b>ＰＲＯＭＯ ＣＲＥＡＴＥＤ</b>\n\n<blockquote>🎟️ <b>ＣＯＤＥ:</b> <code>{html.escape(p_code)}</code>\n💰 <b>ＲＥＷＡＲＤ:</b> <b>{p_amt:.2f} BDT</b>\n👥 <b>ＬＩＭＩＴ:</b> <code>{p_max}</code></blockquote>",
            parse_mode="HTML",
            reply_markup=admin_main_keyboard(),
        )
        return

    if context.user_data.get("mode") == "redeem_promo":
        context.user_data["mode"] = None
        ok, resp = await redeem_promo_code(uid, text.strip())
        await update.message.reply_text(resp, parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    if context.user_data.get("mode") == "search_range_code":
        context.user_data["mode"] = None
        q = text.strip().lower()
        matches = []
        for svc in get_cached_services():
            if svc.get("sid") in get_disabled_services():
                continue
            for rng in svc.get("ranges", []):
                digits = re.sub(r"\D", "", str(rng))
                flag, cname = get_country_info(digits)
                if q in str(rng).lower() or q in cname.lower() or q in digits:
                    matches.append((str(rng), flag, cname, svc.get("sid", "IMO")))
        if not matches:
            await update.message.reply_text("❌ <b>ＮＯ ＭＡＴＣＨＩＮＧ ＩＭＯ ＲＡＮＧＥ ＦＯＵＮＤ!</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
            return
        context.user_data["searched_ranges"] = [m[0] for m in matches[:12]]
        rows = []
        for idx, m in enumerate(matches[:12]):
            btn_fn = gold_btn if idx % 2 == 0 else silver_btn
            rows.append([btn_fn(f"{m[1]} {m[0]} ({m[2]})", callback_data=f"srchrng_{idx}")])
        await update.message.reply_text(
            f"🔎 <b>ＦＯＵＮＤ {len(matches[:12])} ＩＭＯ ＲＡＮＧＥ(Ｓ):</b>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(rows),
        )
        return

    if context.user_data.get("mode") == "custom_range":
        context.user_data["mode"] = None
        range_text = text.strip().upper()
        if not re.search(r"\d", range_text):
            await update.message.reply_text(
                "❌ <b>ＩＮＶＡＬＩＤ ＲＡＮＧＥ!</b>\n\n<blockquote><b>ＣＯＲＲＥＣＴ ＥＸＡＭＰＬＥ:</b> <code>228XXX</code></blockquote>",
                parse_mode="HTML",
                reply_markup=main_keyboard(uid),
            )
            return
        await _get_queue().put({
            "type": "process_numbers",
            "update": update,
            "context": context,
            "range_text": range_text,
            "count": 1,
        })
        return

    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    if text in ("❌ CANCEL", f"❌ {to_bold_sans('CANCEL')}"):
        context.user_data.clear()
        await update.message.reply_text("❌ <b>ＣＡＮＣＥＬＬＥＤ</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    if is_menu_btn(text, "btn_hot_ranges") and is_button_enabled("btn_hot_ranges"):
        await show_hot_ranges(update, context)
        return

    if is_menu_btn(text, "btn_my_numbers") and is_button_enabled("btn_my_numbers"):
        items = get_user_number_history(uid)
        if not items:
            await update.message.reply_text("📜 <b>ＮＯ ＲＥＣＥＮＴ ＩＭＯ ＮＵＭＢＥＲＳ ＦＯＵＮＤ.</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
            return
        lines = []
        for it in items[:10]:
            otp_part = f" | 🔐 <b>{html.escape(to_bold_sans(it['otp']))}</b> (<code>{html.escape(it['otp'])}</code>)" if it.get("otp") else f" | <b>{html.escape(to_bold_sans(it.get('status', 'Waiting')))}</b>"
            lines.append(f"📞 <code>+{html.escape(it['number'])}</code>{otp_part} <b>({it.get('time', '')})</b>")
        await update.message.reply_text(
            "📜🟡 <b>ＭＹ ＲＥＣＥＮＴ ＩＭＯ ＮＵＭＢＥＲＳ</b> ⚪\n━━━━━━━━━━━━━━━━━━━━\n\n<blockquote>" + "\n".join(lines) + "</blockquote>",
            parse_mode="HTML",
            reply_markup=main_keyboard(uid),
        )
        return

    if is_menu_btn(text, "btn_my_withdraws") and is_button_enabled("btn_my_withdraws"):
        wr = load_withdraw_requests()
        mine = [v for v in wr.values() if str(v.get("user_id")) == str(uid)]
        if not mine:
            await update.message.reply_text("🧾 <b>ＮＯ ＷＩＴＨＤＲＡＷＡＬ ＨＩＳＴＯＲＹ ＦＯＵＮＤ.</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
            return
        lines = []
        for r_item in mine[-10:][::-1]:
            st_val = str(r_item.get("status", "pending")).upper()
            icon = "✅" if st_val == "APPROVED" else ("❌" if st_val == "REJECTED" else "⏳")
            lines.append(f"{icon} <b>{to_bold_sans(st_val)} · {format_balance(r_item.get('amount', 0))} BDT ({to_bold_sans(str(r_item.get('method', '')))})</b>")
        await update.message.reply_text(
            "🧾 <b>ＭＹ ＷＩＴＨＤＲＡＷ ＨＩＳＴＯＲＹ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n<blockquote>" + "\n".join(lines) + "</blockquote>",
            parse_mode="HTML",
            reply_markup=main_keyboard(uid),
        )
        return

    if is_menu_btn(text, "btn_promo") and is_button_enabled("btn_promo"):
        context.user_data["mode"] = "redeem_promo"
        await update.message.reply_text(
            "🎟️ <b>ＲＥＤＥＥＭ ＰＲＯＭＯ ＣＯＤＥ</b>\n\n<blockquote><b>ＥＮＴＥＲ ＹＯＵＲ ＰＲＯＭＯ ＣＯＤＥ ＢＥＬＯＷ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=cancel_keyboard(),
        )
        return

    if is_menu_btn(text, "btn_profile") and is_button_enabled("btn_profile"):
        user_data = get_user(uid)
        stats = get_user_stats(uid)
        user = update.effective_user
        full_name = html.escape(to_bold_sans(user.full_name or "User"))
        username = html.escape(to_bold_sans(user.username or tr(uid, "no_username")))
        tot_n = stats["total_numbers"]
        tot_o = stats["total_otps"]
        rate_pct = f"{(tot_o / tot_n * 100):.1f}%" if tot_n > 0 else "0.0%"
        profile_text = (
            f"{tr(uid, 'profile_title')}\n\n"
            f"<blockquote>🏷️ <b>{tr(uid, 'profile_name')}:</b> <b>{full_name}</b></blockquote>\n"
            f"<blockquote>🆔 <b>{tr(uid, 'profile_username')}:</b> @{username}</blockquote>\n"
            f"<blockquote>🗝️ <b>{tr(uid, 'profile_id')}:</b> <code>{uid}</code></blockquote>\n\n"
            f"<blockquote>💵 <b>{tr(uid, 'profile_balance')}:</b> <b>{format_balance(user_data.get('balance', 0))} BDT</b>\n"
            f"📈 <b>{tr(uid, 'profile_success_rate')}:</b> <b>{rate_pct}</b></blockquote>\n\n"
            f"✨ <b>{tr(uid, 'profile_today')}</b>\n"
            f"<blockquote>📱 <b>{tr(uid, 'profile_numbers')}: {stats['today_numbers']}</b>\n🔐 <b>{tr(uid, 'profile_otps')}: {stats['today_otps']}</b></blockquote>\n\n"
            f"🔥 <b>{tr(uid, 'profile_7d')}</b>\n"
            f"<blockquote>📱 <b>{tr(uid, 'profile_numbers')}: {stats['last7d_numbers']}</b>\n🔐 <b>{tr(uid, 'profile_otps')}: {stats['last7d_otps']}</b></blockquote>\n\n"
            f"🌐 <b>{tr(uid, 'profile_all')}</b>\n"
            f"<blockquote>📱 <b>{tr(uid, 'profile_numbers')}: {stats['total_numbers']}</b>\n🔐 <b>{tr(uid, 'profile_otps')}: {stats['total_otps']}</b></blockquote>"
        )
        await update.message.reply_text(
            profile_text,
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                gold_btn(tr(uid, "btn_language"), callback_data="lang_menu")
            ]]),
        )
        return

    if is_menu_btn(text, "btn_balance"):
        balance = get_user(uid)["balance"]
        await update.message.reply_text(
            f"{tr(uid, 'balance_title')}\n\n"
            f"<blockquote>💵 <b>{tr(uid, 'balance_total')}:</b> <b>{format_balance(balance)} BDT</b></blockquote>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                gold_btn(tr(uid, "btn_withdraw"), callback_data="withdraw_start")
            ]]),
        )
        return

    if is_menu_btn(text, "btn_refer"):
        await refer_command(update, context)
        return

    if is_menu_btn(text, "btn_search_otp") and is_button_enabled("btn_search_otp"):
        context.user_data["mode"] = "search_otp"
        await update.message.reply_text(tr(uid, "search_otp_prompt"), parse_mode="HTML", reply_markup=cancel_keyboard())
        return

    if context.user_data.get("mode") == "search_otp":
        context.user_data["mode"] = None
        await _get_queue().put({
            "type": "search_otp",
            "update": update,
            "context": context,
            "target_num": normalize_number(text),
        })
        return

    if is_menu_btn(text, "btn_2fa") and is_button_enabled("btn_2fa"):
        await get_2fa_code(update, context)
        return

    if context.user_data.get("mode") == "get_2fa":
        await process_2fa_key(update, context)
        return

    if is_menu_btn(text, "btn_get_number"):
        await show_app_selection(update, context)
        return

    if is_menu_btn(text, "btn_leaderboard") and is_button_enabled("btn_leaderboard"):
        await leaderboard_command(update, context)
        return

    if is_menu_btn(text, "btn_traffic") and is_button_enabled("btn_traffic"):
        await traffic_command(update, context)
        return

    if is_menu_btn(text, "btn_support") and is_button_enabled("btn_support"):
        keyboard = InlineKeyboardMarkup([
            [gold_btn(tr(uid, "btn_support_inline"), url=SUPPORT_LINK)],
            [silver_btn(tr(uid, "btn_developer"), url=DEVELOPER_LINK)],
            [gold_btn(tr(uid, "btn_active_range"), url=RANGE_GROUP_LINK)],
        ])
        await update.message.reply_text(tr(uid, "support_text"), reply_markup=keyboard, parse_mode="HTML")
        return

    # Admin Panel Handlers
    if is_menu_btn(text, "btn_admin_panel") and is_admin(uid):
        context.user_data["admin_mode"] = "main"
        await update.message.reply_text(
            f"⌬━━━━━━━━━━━━━━━━━━━━⌬\n  🟡 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＡＤＭＩＮ · {to_bold_sans(BOT_OWNER_NAME)}</b> ⚪\n⌬━━━━━━━━━━━━━━━━━━━━⌬",
            parse_mode="HTML",
            reply_markup=admin_main_keyboard(),
        )
        return

    if text == "🟡 USER MANAGEMENT" and is_admin(uid):
        context.user_data["user_management_mode"] = "main"
        await update.message.reply_text("👥 <b>ＵＳＥＲ ＭＡＮＡＧＥＭＥＮＴ:</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
        return

    if text == "🟡 SYSTEM CONFIGURATION" and is_admin(uid):
        context.user_data["system_config_mode"] = "main"
        await update.message.reply_text("⚙️ <b>ＳＹＳＴＥＭ ＣＯＮＦＩＧＵＲＡＴＩＯＮ:</b>", parse_mode="HTML", reply_markup=system_config_keyboard())
        return

    if text == "⚪ PAYMENT SETUP" and is_admin(uid):
        await show_payment_management_menu(update, context)
        return

    if text == "🟡 DB BACKUP" and is_admin(uid):
        if os.path.exists(DATABASE_FILE):
            with open(DATABASE_FILE, "rb") as f_db:
                await update.message.reply_document(
                    document=f_db,
                    filename=f"backup_{datetime.now().strftime('%Y%m%d_%H%M')}_{DATABASE_FILE}",
                    caption="💾 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＤＢ ＢＡＣＫＵＰ</b>",
                    parse_mode="HTML",
                )
        else:
            await update.message.reply_text("❌ <b>ＤＡＴＡＢＡＳＥ ＦＩＬＥ ＮＯＴ ＦＯＵＮＤ.</b>", parse_mode="HTML")
        return

    if text == "⚪ GROUP DIGEST" and is_admin(uid):
        await send_group_digest(context.bot)
        await update.message.reply_text("✅ <b>ＬＩＶＥ ＩＭＯ ＤＩＧＥＳＴ ＳＥＮＴ ＴＯ ＯＴＰ ＧＲＯＵＰ!</b>", parse_mode="HTML", reply_markup=admin_main_keyboard())
        return

    if text == "⚪ PROMO CODES" and is_admin(uid):
        context.user_data["mode"] = "create_promo"
        promos = load_data(PROMO_CODES_FILE)
        active_list = [f"• <code>{html.escape(k)}</code> → <b>{v['reward']:.2f} BDT ({len(v.get('used_by', []))}/{v['max_uses']})</b>" for k, v in promos.items()]
        existing_txt = "\n".join(active_list[-8:]) if active_list else "<b>ＮＯＮＥ ＹＥＴ.</b>"
        await update.message.reply_text(
            f"🎟️ <b>ＣＲＥＡＴＥ ＰＲＯＭＯ ＣＯＤＥ</b>\n\n"
            f"<b>ＳＥＮＤ:</b> <code>CODE AMOUNT MAX_USES</code>\n<b>ＥＸＡＭＰＬＥ:</b> <code>MITEAM50 5.00 100</code>\n\n"
            f"<b>ＲＥＣＥＮＴ ＣＯＤＥＳ:</b>\n<blockquote>{existing_txt}</blockquote>",
            parse_mode="HTML",
            reply_markup=cancel_keyboard(),
        )
        return

    if text == "🟡 USER INSPECT" and is_admin(uid):
        context.user_data["mode"] = "user_inspect"
        await update.message.reply_text("🔎 <b>ＳＥＮＤ ＴＥＬＥＧＲＡＭ ＵＳＥＲ ＩＤ ＴＯ ＩＮＳＰＥＣＴ:</b>", parse_mode="HTML", reply_markup=cancel_keyboard())
        return

    if text == "🟡 PENDING WITHDRAWS" and is_admin(uid):
        await show_pending_withdraws(update, context)
        return

    if text == "⚪ MAINTENANCE MODE" and is_admin(uid):
        new_state = not is_maintenance_on()
        set_maintenance_on(new_state)
        await update.message.reply_text(
            f"🛠️ <b>ＭＡＩＮＴＥＮＡＮＣＥ ＭＯＤＥ ＩＳ ＮＯＷ {'ＯＮ ✅' if new_state else 'ＯＦＦ ❌'}</b>",
            parse_mode="HTML",
            reply_markup=system_config_keyboard(),
        )
        return

    if text == "🟡 TODAY ALL STATUS" and is_admin(uid):
        t_n, t_o, s_n, s_o, tot_n, tot_o = get_global_system_stats()
        msg = (
            f"📊 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＳＹＳＴＥＭ ＳＴＡＴＵＳ</b>\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"✨ <b>ＴＯＤＡＹ</b>\n📱 <b>ＮＵＭＢＥＲＳ: {t_n}</b>\n🔐 <b>ＯＴＰＳ: {t_o}</b>\n\n"
            f"🔥 <b>ＬＡＳＴ ７ ＤＡＹＳ</b>\n📱 <b>ＮＵＭＢＥＲＳ: {s_n}</b>\n🔐 <b>ＯＴＰＳ: {s_o}</b>\n\n"
            f"🌐 <b>ＡＬＬ ＴＩＭＥ</b>\n📱 <b>ＮＵＭＢＥＲＳ: {tot_n}</b>\n🔐 <b>ＯＴＰＳ: {tot_o}</b>"
        )
        await update.message.reply_text(msg, parse_mode="HTML")
        return

    if text == "⚪ USER STATUS CHECK" and is_admin(uid):
        context.user_data["mode"] = "input_user_id"
        await update.message.reply_text("🔍 <b>ＥＮＴＥＲ ＴＥＬＥＧＲＡＭ ＩＤ:</b>", parse_mode="HTML", reply_markup=cancel_keyboard())
        return

    if context.user_data.get("mode") == "input_user_id" and is_admin(uid):
        target_uid = text.strip()
        if not target_uid.isdigit():
            await update.message.reply_text("❌ <b>ＩＮＶＡＬＩＤ ＩＤ!</b>", parse_mode="HTML")
            return
        context.user_data["mode"] = None
        stats = get_user_stats(target_uid)
        msg = (
            f"👤 <b>ＵＳＥＲ ＳＴＡＴＵＳ</b> — <code>{target_uid}</code>\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"✨ <b>ＴＯＤＡＹ:</b> 📱 <b>{stats['today_numbers']}</b> | 🔐 <b>{stats['today_otps']}</b>\n"
            f"🔥 <b>７ ＤＡＹＳ:</b> 📱 <b>{stats['last7d_numbers']}</b> | 🔐 <b>{stats['last7d_otps']}</b>\n"
            f"🌐 <b>ＡＬＬ ＴＩＭＥ:</b> 📱 <b>{stats['total_numbers']}</b> | 🔐 <b>{stats['total_otps']}</b>"
        )
        await update.message.reply_text(msg, parse_mode="HTML", reply_markup=system_config_keyboard())
        return

    if text == "⚪ ALL USER ID" and is_admin(uid):
        users = get_all_users()
        if users:
            content = "\n".join(f"{i}. {u}" for i, u in enumerate(users, 1))
            f = io.BytesIO(content.encode())
            f.name = f"ALL_USERS_{len(users)}.txt"
            await update.message.reply_document(document=f, caption=f"👥 <b>ＴＯＴＡＬ ＵＳＥＲＳ: {len(users)}</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
        else:
            await update.message.reply_text("<b>ＮＯ ＵＳＥＲＳ ＦＯＵＮＤ.</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
        return

    if text == "⚪ ALL USER BALANCE" and is_admin(uid):
        user_db = load_data(USER_DATA_FILE)
        if user_db:
            total_bal = sum(float(v.get("balance", 0)) for v in user_db.values())
            lines = [f"{i}. {uid_}: {float(v.get('balance', 0)):.2f} BDT" for i, (uid_, v) in enumerate(user_db.items(), 1)]
            content = f"💰 TOTAL BALANCE: {total_bal:.2f} BDT\n\n" + "\n".join(lines)
            f = io.BytesIO(content.encode())
            f.name = f"BALANCES_{total_bal:.0f}.txt"
            await update.message.reply_document(document=f, caption=f"💵 <b>ＴＯＴＡＬ ＢＡＬＡＮＣＥ: {total_bal:.2f} BDT</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
        else:
            await update.message.reply_text("<b>ＮＯ ＤＡＴＡ.</b>", parse_mode="HTML", reply_markup=user_management_keyboard())
        return

    if text in ("🟡 BAN USER LIST", "⚪ BAN USER LIST") and is_admin(uid):
        await show_banned_users_list(update, context)
        return

    if text == "🟡 BAN USER" and is_admin(uid):
        await admin_ban_user_start(update, context)
        return

    if text == "⚪ UNBAN USER" and is_admin(uid):
        await admin_unban_user_start(update, context)
        return

    if text == "⚪ ADD BALANCE" and is_admin(uid):
        await admin_add_balance_start(update, context)
        return

    if text == "🟡 REMOVE BALANCE" and is_admin(uid):
        await admin_remove_balance_start(update, context)
        return

    if text == "⚪ OTP RATE" and is_admin(uid):
        await admin_otp_rate_start(update, context)
        return

    if text == "🟡 MANAGE SERVICES" and is_admin(uid):
        await show_manage_services_menu(update, context)
        return

    if text == "⚪ MANAGE BUTTONS" and is_admin(uid):
        await show_manage_buttons_menu(update, context)
        return

    if text == "⚪ REFER CONTROL" and is_admin(uid):
        await show_refer_control_menu(update, context)
        return

    if text == "🟡 NUMBER MANAGE" and is_admin(uid):
        await show_number_manage_menu(update, context)
        return

    if text == "🟡 BROADCAST" and is_admin(uid):
        context.user_data["broadcast_mode"] = True
        await update.message.reply_text(
            "🟡📢 <b>ＭＩ ＴＥＡＭ ＩＭＯ ＵＮＩＶＥＲＳＡＬ ＢＲＯＡＤＣＡＳＴ</b> ⚪\n\n"
            "💬 <b>ＳＥＮＤ <b>ＴＥＸＴ</b>, <b>ＰＨＯＴＯ</b>, <b>ＶＩＤＥＯ</b>, <b>ＧＩＦ</b>, ＯＲ <b>ＶＯＩＣＥ/ＡＵＤＩＯ</b> (ＷＩＴＨ ＣＡＰＴＩＯＮ) ＮＯＷ.</b>\n"
            "🔢 <b>ＲＡＮＧＥＳ ＬＩＫＥ</b> <code>228XXX</code> <b>ＯＲ</b> <code>224XXX</code> <b>ＷＩＬＬ ＢＥ ＨＩＧＨＬＩＧＨＴＥＤ ＡＵＴＯＭＡＴＩＣＡＬＬＹ.</b>",
            parse_mode="HTML",
            reply_markup=cancel_keyboard(),
        )
        return

    await update.message.reply_text(tr(uid, "menu_prompt"), parse_mode="HTML", reply_markup=main_keyboard(uid))


# ==================== COMMAND HANDLERS ====================

async def get1number_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_app_selection(update, context)


async def searchotp_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return
    context.user_data["mode"] = "search_otp"
    await update.message.reply_text(tr(uid, "search_otp_prompt"), parse_mode="HTML", reply_markup=cancel_keyboard())


async def balance_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return
    balance = get_user(uid)["balance"]
    await update.message.reply_text(
        f"{tr(uid, 'balance_title')}\n\n<blockquote>💵 <b>{tr(uid, 'balance_total')}:</b> <b>{format_balance(balance)} BDT</b></blockquote>",
        parse_mode="HTML",
        reply_markup=main_keyboard(uid),
    )


async def profile_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return
    user_data = get_user(uid)
    stats = get_user_stats(uid)
    user = update.effective_user
    username = html.escape(to_bold_sans(user.username or tr(uid, "no_username")))
    profile_text = (
        f"{tr(uid, 'profile_title')}\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🏷️ <b>{tr(uid, 'profile_name')}:</b> <b>{html.escape(to_bold_sans(user.full_name or 'User'))}</b>\n"
        f"🆔 <b>{tr(uid, 'profile_username')}:</b> @{username}\n"
        f"🗝️ <b>{tr(uid, 'profile_id')}:</b> <code>{uid}</code>\n\n"
        f"💵 <b>{tr(uid, 'profile_balance')}:</b> <b>{format_balance(user_data.get('balance', 0))} BDT</b>\n\n"
        f"✨ <b>{tr(uid, 'profile_today')}:</b> 📱 <b>{stats['today_numbers']}</b> | 🔐 <b>{stats['today_otps']}</b>\n"
        f"🔥 <b>{tr(uid, 'profile_7d')}:</b> 📱 <b>{stats['last7d_numbers']}</b> | 🔐 <b>{stats['last7d_otps']}</b>\n"
        f"🌐 <b>{tr(uid, 'profile_all')}:</b> 📱 <b>{stats['total_numbers']}</b> | 🔐 <b>{stats['total_otps']}</b>"
    )
    await update.message.reply_text(
        profile_text,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[
            gold_btn(tr(uid, "btn_language"), callback_data="lang_menu")
        ]]),
    )


async def refer_command_slash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await refer_command(update, context)


async def leaderboard_command_slash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await leaderboard_command(update, context)


# ==================== START & CALLBACK ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    uid_str = str(uid)

    async with _get_balance_lock():
        existing_data = load_data(USER_DATA_FILE)
        is_new_user = uid_str not in existing_data
        if is_new_user:
            existing_data[uid_str] = {"user_id": uid_str, "balance": 0.0, "total_numbers": 0, "referral_count": 0}
            save_data(existing_data)
    await remember_user_name(update.effective_user)

    if not _guard_user_access(uid):
        await update.message.reply_text(tr(uid, "banned"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    if is_maintenance_on() and not is_admin(uid):
        await update.message.reply_text(tr(uid, "maintenance"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    await play_matrix_start_animation(update)

    args = context.args
    if args:
        param = args[0]
        if is_range_request(param):
            await _get_queue().put({"type": "auto_number", "update": update, "context": context, "range_text": param})
            return
        if is_referral_request(param) and is_new_user:
            try:
                referrer_id = int(param)
                if referrer_id != uid and str(referrer_id) in existing_data and not is_user_banned(referrer_id):
                    current_count = get_referral_count(referrer_id)
                    new_count = current_count + 1
                    update_referral_count(referrer_id, new_count)
                    _rd = load_referral_data()
                    _rd.setdefault(str(referrer_id), {"referral_count": new_count}).setdefault("referred", []).append(
                        {"id": str(uid), "time": datetime.now().isoformat()}
                    )
                    save_referral_data(_rd)
                    bonus = get_referral_bonus()
                    await update_db_balance(referrer_id, bonus)
                    add_referral_earning(referrer_id, bonus)
                    async with _get_balance_lock():
                        _ud = load_data(USER_DATA_FILE)
                        if uid_str in _ud:
                            _ud[uid_str]["referred_by"] = str(referrer_id)
                            save_data(_ud)
                    try:
                        await context.bot.send_message(
                            referrer_id,
                            f"🎉 <b>ＮＥＷ ＲＥＦＥＲＲＡＬ!</b>\n\n<blockquote>🗝️ <b>ＩＤ:</b> <code>{uid}</code>\n💰 <b>ＲＥＷＡＲＤ: {format_balance(bonus)} BDT</b>\n👥 <b>ＴＯＴＡＬ ＲＥＦＥＲＳ: {new_count}</b></blockquote>",
                            parse_mode="HTML",
                        )
                    except Exception:
                        pass
            except Exception as e:
                print(f"Referral error: {e}")

    context.user_data.clear()
    await update.message.reply_text(
        f"{tr(uid, 'welcome')}\n\n{tr(uid, 'menu_prompt')}",
        parse_mode="HTML",
        reply_markup=main_keyboard(uid),
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    data = query.data
    await query.answer()
    await remember_user_name(query.from_user)

    if not _guard_user_access(uid):
        await query.edit_message_text(tr(uid, "banned"), parse_mode="HTML")
        return

    if is_maintenance_on() and not is_admin(uid):
        await query.edit_message_text(tr(uid, "maintenance"), parse_mode="HTML")
        return

    if data == "noop_svc":
        return

    if data == "close_admin_menu":
        try:
            await query.message.delete()
        except Exception:
            try:
                await query.message.edit_reply_markup(reply_markup=None)
            except Exception:
                pass
        return

    if data.startswith("hotrng_"):
        idx = int(data.replace("hotrng_", ""))
        hot_list = context.user_data.get("hot_range_list", [])
        if idx < len(hot_list):
            asyncio.create_task(fast_allocate_number(query, context, hot_list[idx], "IMO"))
        return

    if data.startswith("srchrng_"):
        idx = int(data.replace("srchrng_", ""))
        s_list = context.user_data.get("searched_ranges", [])
        if idx < len(s_list):
            asyncio.create_task(fast_allocate_number(query, context, s_list[idx], "IMO"))
        return

    if data == "search_range_code":
        context.user_data["mode"] = "search_range_code"
        await query.message.edit_text(
            "🔎 <b>ＳＥＡＲＣＨ ＩＭＯ ＲＡＮＧＥ ＢＹ ＣＯＵＮＴＲＹ ＯＲ ＣＯＤＥ</b>\n\n<blockquote><b>ＴＹＰＥ ＣＯＵＮＴＲＹ Ｎａｍｅ ＯＲ ＣＯＤＥ (ｅ.ｇ. <code>228</code>, <code>224</code>, <code>Togo</code>, <code>Guinea</code>):</b></blockquote>",
            parse_mode="HTML",
        )
        return

    if data.startswith("togsvc_") and is_admin(uid):
        idx = int(data.replace("togsvc_", ""))
        services = context.user_data.get("admin_svc_list") or get_cached_services()
        if idx >= len(services):
            await query.answer("⚠️ Please reopen MANAGE SERVICES.", show_alert=True)
            return
        sid = services[idx].get("sid", f"IMO {idx+1}")
        currently_enabled = is_service_enabled(sid)
        set_service_enabled(sid, not currently_enabled)
        try:
            await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(_build_manage_services_rows(services)))
        except Exception:
            pass
        await query.answer(f"{'✅ Enabled' if not currently_enabled else '❌ Disabled'}: {sid}")
        return

    if data.startswith("togbtn_") and is_admin(uid):
        key = data.replace("togbtn_", "")
        if key not in BUTTON_FLAG_LABELS:
            await query.answer("⚠️ Unknown button.", show_alert=True)
            return
        current = is_button_enabled(key)
        set_button_enabled(key, not current)
        try:
            await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(_build_manage_buttons_rows()))
        except Exception:
            pass
        await query.answer(f"{'✅ Enabled' if not current else '❌ Disabled'}: {BUTTON_FLAG_LABELS[key]}")
        return

    if data == "togoldnum" and is_admin(uid):
        now_on = not is_old_number_delete_on()
        set_old_number_delete(now_on)
        try:
            await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(_build_number_manage_rows()))
        except Exception:
            pass
        await query.answer(f"{'✅ ON' if now_on else '❌ OFF'}: OLD NUMBER DELETE")
        return

    if data == "refctl_tog" and is_admin(uid):
        now_on = not is_ref_commission_on()
        set_switch("ref_commission", now_on)
        try:
            await query.message.edit_text(_refer_control_text(), parse_mode="HTML", reply_markup=InlineKeyboardMarkup(_build_refer_control_rows()))
        except Exception:
            pass
        await query.answer(f"{'✅ ON' if now_on else '❌ OFF'}: OTP COMMISSION")
        return

    if data in ("refctl_bonus", "refctl_comm") and is_admin(uid):
        key = data.replace("refctl_", "")
        context.user_data["ref_input"] = key
        _, label = _REF_INPUT[key]
        cur = {"bonus": get_referral_bonus(), "comm": get_ref_commission()}[key]
        await context.bot.send_message(
            uid,
            f"✏️ <b>ＣＵＲＲＥＮＴ {to_bold_sans(label)}:</b> <code>{cur:.2f} BDT</code>\n\n💵 <b>ＳＥＮＤ ＴＨＥ ＮＥＷ ＡＭＯＵＮＴ (ｅ.ｇ. 0.50):</b>",
            parse_mode="HTML",
            reply_markup=cancel_keyboard(),
        )
        return

    if data == "togtplv2" and is_admin(uid):
        now_on = not is_number_template_v2_on()
        set_number_template_v2(now_on)
        try:
            await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(_build_number_manage_rows()))
        except Exception:
            pass
        await query.answer(f"{'✅ ON' if now_on else '❌ OFF'}: FIRE CARD V2")
        return

    if data.startswith("togpay_") and is_admin(uid):
        key = data.replace("togpay_", "")
        if key not in PAYMENT_METHOD_LABELS:
            await query.answer("⚠️ Unknown payment method.", show_alert=True)
            return
        current = is_payment_method_enabled(key)
        set_payment_method_enabled(key, not current)
        try:
            await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(_build_payment_management_rows()))
        except Exception:
            pass
        await query.answer(f"{'✅ Enabled' if not current else '❌ Disabled'}: {PAYMENT_METHOD_LABELS[key]}")
        return

    if data == "minwd_menu" and is_admin(uid):
        try:
            await query.message.edit_text(
                "📉 <b>ＭＩＮＩＭＵＭ ＷＩＴＨＤＲＡＷ ＬＩＭＩＴＳ</b>\n\n<blockquote><b>ＴＡＰ Ａ ＰＡＹＭＥＮＴ ＭＥＴＨＯＤ ＴＯ ＵＰＤＡＴＥ ＩＴＳ ＭＩＮＩＭＵＭ ＬＩＭＩＴ.</b></blockquote>",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(_build_min_withdraw_menu_rows()),
            )
        except Exception:
            pass
        return

    if data == "minwd_back" and is_admin(uid):
        try:
            await query.message.edit_text(
                "💳 <b>ＰＡＹＭＥＮＴ ＳＥＴＵＰ</b>\n\n<blockquote>✅ <b>ＳＨＯＷＮ ＴＯ ＵＳＥＲＳ | ❌ ＨＩＤＤＥＮ ＦＲＯＭ ＷＩＴＨＤＲＡＷ ＬＩＳＴ</b></blockquote>",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(_build_payment_management_rows()),
            )
        except Exception:
            pass
        return

    if data.startswith("selminwd_") and is_admin(uid):
        key = data.replace("selminwd_", "")
        if key not in PAYMENT_METHOD_LABELS:
            await query.answer("⚠️ Unknown payment method.", show_alert=True)
            return
        await admin_min_withdraw_start(update, context, key)
        return

    if data == "lang_menu":
        await query.message.reply_text(
            tr(uid, "lang_select_prompt"),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                gold_btn(tr(uid, "btn_lang_en"), callback_data="set_lang_en"),
                silver_btn(tr(uid, "btn_lang_bn"), callback_data="set_lang_bn"),
            ]]),
        )
        return

    if data in ("set_lang_en", "set_lang_bn"):
        new_lang = "en" if data == "set_lang_en" else "bn"
        await set_user_lang(uid, new_lang)
        await query.message.reply_text(tr(uid, "lang_changed"), parse_mode="HTML")
        await context.bot.send_message(uid, tr(uid, "menu_prompt"), parse_mode="HTML", reply_markup=main_keyboard(uid))
        return

    if data == "change_country":
        _ranges = context.user_data.get("la_ranges")
        _idx = context.user_data.get("la_svc_idx")
        _sid = context.user_data.get("la_sid", "IMO")
        if _ranges and _idx is not None and _sid:
            await query.message.edit_text(
                f"🟡💎 <b>ＧＥＴ ＩＭＯ ＮＵＭＢＥＲ</b> 💎⚪\n\n"
                f"<blockquote>📱 <b>ＳＥＲＶＩＣＥ:</b> <b>{html.escape(to_bold_sans(_sid))}</b></blockquote>\n"
                f"<blockquote>🌍 <b>ＳＥＬＥＣＴ ＹＯＵＲ ＰＲＥＦＥＲＲＥＤ ＣＯＵＮＴＲＹ:</b></blockquote>",
                parse_mode="HTML",
                reply_markup=_build_countries_keyboard(_ranges, _idx),
            )
            return
        data = "back_services"

    if data.startswith("svc_"):
        idx = int(data.replace("svc_", ""))
        services = context.user_data.get("la_services") or get_cached_services()
        context.user_data["la_services"] = services
        if idx >= len(services):
            await query.answer("IMO service not found. Please try again.", show_alert=True)
            return

        svc = services[idx]
        sid = svc.get("sid", "IMO")
        ranges = svc.get("ranges", [])

        if not is_service_enabled(sid):
            await query.answer("This IMO service is currently disabled.", show_alert=True)
            return
        if not ranges:
            await query.answer("No IMO ranges available right now.", show_alert=True)
            return

        context.user_data["la_svc_idx"] = idx
        context.user_data["la_sid"] = sid
        context.user_data["la_ranges"] = ranges

        await query.message.edit_text(
            f"🟡💎 <b>ＧＥＴ ＩＭＯ ＮＵＭＢＥＲ</b> 💎⚪\n\n"
            f"<blockquote>📱 <b>ＳＥＲＶＩＣＥ:</b> <b>{html.escape(to_bold_sans(sid))}</b></blockquote>\n"
            f"<blockquote>🌍 <b>ＳＥＬＥＣＴ ＹＯＵＲ ＰＲＥＦＥＲＲＥＤ ＣＯＵＮＴＲＹ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=_build_countries_keyboard(ranges, idx),
        )
        return

    if data.startswith("rng_"):
        idx = int(data.replace("rng_", ""))
        ranges = context.user_data.get("la_ranges", [])
        if idx >= len(ranges):
            await query.answer("Range not found. Please try again.", show_alert=True)
            return
        range_text = ranges[idx]
        sid = context.user_data.get("la_sid", "IMO")
        asyncio.create_task(fast_allocate_number(query, context, range_text, sid))
        return

    if data == "custom_range":
        context.user_data["mode"] = "custom_range"
        await query.message.edit_text(
            "⚙️ <b>ＣＵＳＴＯＭ ＩＭＯ ＲＡＮＧＥ</b>\n\n"
            "<blockquote>📶 <b>ＴＹＰＥ ＹＯＵＲ ＣＵＳＴＯＭ ＩＭＯ ＲＡＮＧＥ.</b>\n<b>ＥＸＡＭＰＬＥ:</b> <code>228XXX</code></blockquote>\n\n"
            "<blockquote>⌨️ <b>ＴＹＰＥ ＴＨＥ ＲＡＮＧＥ ＢＥＬＯＷ ＡＮＤ ＳＥＮＤ ＩＴ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                silver_btn("BACK", callback_data="back_services")
            ]]),
        )
        return

    if data == "back_services":
        services = get_cached_services() or context.user_data.get("la_services", [])
        if not services:
            await query.message.edit_text("❌ <b>ＣＯＵＬＤ ＮＯＴ ＬＯＡＤ ＩＭＯ ＳＥＲＶＩＣＥＳ. ＰＬＥＡＳＥ ＴＲＹ ＡＧＡＩＮ ＬＡＴＥＲ.</b>", parse_mode="HTML")
            return
        context.user_data["la_services"] = services
        await query.message.edit_text(
            "🟡💎 <b>ＭＩ ＴＥＡＭ · ＥＸＣＬＵＳＩＶＥ ＩＭＯ ＰＡＮＥＬ</b> 💎⚪\n\n"
            "<blockquote>📱 <b>ＳＥＬＥＣＴ ＡＮ ＩＭＯ ＳＥＲＶＩＣＥ ＦＲＯＭ ＢＥＬＯＷ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=_build_services_keyboard(services),
        )
        return

    if data == "same_range":
        r_text = last_range.get(uid)
        if r_text:
            try:
                kept = []
                _old_rm = query.message.reply_markup
                for row in (_old_rm.inline_keyboard if _old_rm else []):
                    nrow = [b for b in row if b.callback_data not in ("same_range", "change_country")]
                    if nrow:
                        kept.append(nrow)
                if not kept:
                    raise ValueError("no buttons left")
                await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(kept))
            except Exception:
                try:
                    await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup([[
                        silver_btn("OTP GROUP", url=OTP_GROUP_LINK)
                    ]]))
                except Exception:
                    pass
            ok = await process_numbers(update, context, r_text, 1)
            if ok and is_old_number_delete_on():
                try:
                    await query.message.delete()
                except Exception as e:
                    print(f"Old number delete error: {e}")
        return

    if data == "withdraw_start":
        balance = get_user(uid)["balance"]
        min_withdraw = get_min_withdraw()
        if balance < min_withdraw:
            await query.message.reply_text(
                f"<blockquote>💵 <b>ＢＡＬＡＮＣＥ: {format_balance(balance)} BDT</b>\n📉 <b>ＭＩＮ ＷＩＴＨＤＲＡＷ: {min_withdraw:.0f} BDT</b></blockquote>",
                parse_mode="HTML",
            )
            return
        context.user_data["withdraw_mode"] = "select_method"
        await query.message.reply_text("💳 <b>ＳＥＬＥＣＴ ＹＯＵＲ ＰＡＹＭＥＮＴ ＭＥＴＨＯＤ!</b>", parse_mode="HTML", reply_markup=withdraw_method_keyboard())
        return

    if data == "withdraw_confirm":
        await process_withdraw_confirm(update, context)
        return

    if data == "withdraw_cancel":
        await process_withdraw_cancel(update, context)
        return

    if data.startswith("admin_approve_"):
        await admin_approve_withdraw(update, context, data.replace("admin_approve_", ""))
        return

    if data.startswith("admin_reject_"):
        await admin_reject_withdraw(update, context, data.replace("admin_reject_", ""))
        return

    if data.startswith("copy_id_"):
        await query.answer(f"✅ Copied ID: {data.replace('copy_id_', '')}", show_alert=True)
        return

    if data.startswith("copy_text_"):
        await query.answer(f"✅ Copied: {data.replace('copy_text_', '')}", show_alert=True)
        return

    if data.startswith("my_ref_"):
        target_uid = data.replace("my_ref_", "")
        my_referrals = load_referral_data().get(str(target_uid), {}).get("referred", [])
        content = f"👥 REFERRAL REPORT — {target_uid}\n━━━━━━━━━━━━\nTOTAL: {get_referral_count(target_uid)}\n\n"
        for i, r_ in enumerate(my_referrals, 1):
            try:
                dt_obj = datetime.fromisoformat(r_["time"])
                content += f"{i}. ID: {r_['id']} | {dt_obj.strftime('%d/%m/%Y %I:%M %p')}\n"
            except Exception:
                continue
        f = io.BytesIO(content.encode())
        f.name = f"REF_{target_uid}.txt"
        await context.bot.send_document(chat_id=uid, document=f, caption="✅ <b>ＲＥＦＥＲＲＡＬ ＤＡＴＡ</b>", parse_mode="HTML")
        return


# ==================== MAIN & POST INIT ====================

async def post_init(application):
    _get_queue()
    _get_balance_lock()
    _get_otp_lock()
    for _ in range(5):
        asyncio.create_task(worker())
    asyncio.create_task(monitor_loop(application))
    asyncio.create_task(liveaccess_refresh_loop())


def main():
    print(f"🟡 {BOT_WATERMARK}")
    app = ApplicationBuilder().token(BOT_TOKEN).concurrent_updates(16).post_init(post_init).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("get1number", get1number_command))
    app.add_handler(CommandHandler("searchotp", searchotp_command))
    app.add_handler(CommandHandler("balance", balance_command))
    app.add_handler(CommandHandler("profile", profile_command))
    app.add_handler(CommandHandler("refer", refer_command_slash))
    app.add_handler(CommandHandler("leaderboard", leaderboard_command_slash))

    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO | filters.VIDEO | filters.ANIMATION | filters.VOICE | filters.AUDIO) & (~filters.COMMAND), handle_message))

    print("🚀 MI TEAM IMO GOLDEN & SILVER BOT RUNNING...")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
