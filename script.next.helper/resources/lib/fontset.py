# SPDX-License-Identifier: GPL-2.0-only
"""The fontset follows Kodi's interface language.

Our faces draw Latin only, and Kodi never picks a fontset by language: only
lookandfeel.font does, and setting it reloads the skin. So when the language
changes we set our "Arial" fontset (Kodi's own arial.ttf) for a language whose
strings hold characters our faces lack, and "Default" for one they draw.

We act on a language change only, remembering the last language seen in the
profile's add-on data, so a fontset picked by hand holds until the next change.
No record yet counts as a change. The font is written only when it differs, so
the reload it causes finds the same language and stops there.
"""
import xbmc
import xbmcvfs

from resources.lib.recent import rpc

LANGUAGE = "locale.language"
FONT = "lookandfeel.font"
PREFIX = "resource.language."
DEFAULT = "Default"
FALLBACK = "Arial"
STATE_DIR = "special://profile/addon_data/script.next.helper/"
STATE_FILE = STATE_DIR + "fontset_language.txt"

# Languages whose strings, Kodi's and our skin's, hold characters our faces
# lack. tools/dev/check_fallback_languages.py recomputes it from both.
FALLBACK_LANGUAGES = frozenset({
    "am_et", "ar_sa", "az_az", "be_by", "bg_bg", "el_gr", "fa_af", "fa_ir",
    "he_il", "hi_in", "hy_am", "ja_jp", "kn_in", "ko_kr", "mk_mk", "ml_in",
    "mn_mn", "my_mm", "os_os", "ru_ru", "si_lk", "sr_rs", "ta_in", "te_in",
    "tg_tj", "th_th", "uk_ua", "vi_vn", "zh_cn", "zh_tw",
})


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def fontset_for(language):
    """The fontset for a locale.language value such as resource.language.zh_cn."""
    code = language[len(PREFIX):] if language.startswith(PREFIX) else language
    return FALLBACK if code in FALLBACK_LANGUAGES else DEFAULT


def _read_last():
    if not xbmcvfs.exists(STATE_FILE):
        return None
    f = xbmcvfs.File(STATE_FILE)
    try:
        return f.read().strip()
    finally:
        f.close()


def _write_last(language):
    xbmcvfs.mkdirs(STATE_DIR)
    f = xbmcvfs.File(STATE_FILE, "w")
    try:
        if not f.write(language):
            log("fontset language record failed", xbmc.LOGWARNING)
    finally:
        f.close()


def follow():
    """On a language change, sets the fontset it needs; errors reach the caller."""
    language = rpc("Settings.GetSettingValue", {"setting": LANGUAGE}).get("value", "")
    if not language or language == _read_last():
        return
    want = fontset_for(language)
    font = rpc("Settings.GetSettingValue", {"setting": FONT}).get("value", "")
    if font != want:
        log(f"language {language}: fontset {font} -> {want}", xbmc.LOGINFO)
        rpc("Settings.SetSettingValue", {"setting": FONT, "value": want})
    # Only once the font is right: after a failure the next call tries again.
    _write_last(language)
