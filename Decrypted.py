import collections
import concurrent.futures
import hashlib
import hmac
import json
import os
import random
import re
import shutil
import socket
import string
import sys
import threading
import time
import unicodedata
import uuid
import warnings
from datetime import datetime, timezone

import requests
import urllib3
try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
    _HAS_PYCRYPTO = True
except ImportError:
    _HAS_PYCRYPTO = False

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings("ignore")

LOGIN_HOST = "loginbp.ppmainecoonghj.com"
RELEASE_VERSION = "OB56"
CLIENT_VERSION = "1.135.1"
CLIENT_VERSION_CODE = "2019121489"
LANG = "en"


MAX_TIMEOUT_SEC = 300.0
DIRECT_REQ_TIMEOUT = 300.0

DIRECT_TIMEOUT = (5.0, 8.0)
PROXY_TIMEOUT = (3.0, 6.0)
PROXY_RACE_TIMEOUT = PROXY_TIMEOUT

MAX_WORKERS = 100

OUTPUT_FOLDER = "JODCODEX_ALL_ACCOUNTS"
WORKING_PROXY_FILE = os.path.join(OUTPUT_FOLDER, "working_proxies.txt")

HKEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
xK = b"4>!?DMF*4U+:T$.4"
xV = b"tru1*eN!tIC.b}j~"
MSDK_UA = f"GarenaMSDK/4.0.42(NX809J ;Android 9;en;US;app {CLIENT_VERSION} 2024010012;)"

# ==================== PASSWORD CONFIG ====================
_PASSWORD_PREFIX = "JOD"
_PASSWORD_BRAND = "JOD"
_PW_CHARS = string.ascii_letters + string.digits

FIELD22_HEX = (
   "474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363db9e9aacf5e31b69bba429f196af2a8d"
    "07fc613241718f7b614109fa3ad737f74ed07d8102719606abe4a08b9535b4edebc820f32a71b5ec6c13691b95ff26dc"
    "3fc04c7b56961743ba398580cc82fe653005f417a05814f4d9a724a4b0c88954c141c765de7ee4833cf72db56cb65b04"
    "1440fbc85cb901eb6a8c391989645e18233d40eb488411d71cda9af027b9746d05a8d4eafa737db9dd4a876eee8ccb5a"
    "7d76ae9ac3c786a2e601bc0ebd50696a34b3b0e0e6ba74b4608cd73b3a513acda9eddc05d23dad74b4840d99e1c7abb7"
    "d880c1519806124ba63aeda42a5658e45b7311d5a7d0e1d1e17c95bb83c9f23c6d5ffa32ef2aa1314084727fff95704f"
    "5194e2f79cd02c5dd5407a31fade65f53246d7f1f2672ebad8ecbd5cef2f55358f20307b80642f2b694bb34bb51a3eeb"
    "f615f9e0dc8157f15adea4fb1187daeaf11141c5f4299bdfebf5da802ffcaa2d2c1dcda0ecba2af2fb95a03a93a60189"
    "508f1d55a3e8759fc12f1589a40be776f941250127a3a4c50cfb3c5272201181c615a479ff73b269f4d0ad427ec9579fe"
    "c714ce46821db1285f3aa6c4ac08c18d209dd1db665c497f24926fb63ffc299236bc12b8b0a8eec7b02fa1bd2a0d163b"
    "52520706a96aeda5b715144ad6f43760ac1b8e64d5513c4eb0a7beb8f1fc45acc92a8f7cee77fee3e3411a94fb81921a"
    "b347a61284d2031899677a0efe11a4fa40a46e53ff3d9e1e333de215eeaab16d8f16885c45f1a11cf28d4fe3d08f58d3"
    "4a0a326bb9bc4374fc5ebf3f8df781630b04d106791397c26a37f891aeb1722b72c3c21789f0753d63d508b2705d62a4b"
    "5671aefae8e902c041dea04bdbf71523a85bbbb3798e162133017d4751665cd1f6f3959dd5d48d7873541b8c0ade5731"
)

KEYSTREAM = [
    0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30
]

SUPER_DIGITS = "²³⁴⁵³²⁴⁸"
SUPER_ALL = "⁰¹²³⁴⁵⁶⁷⁸⁹"

RARE_GLYPHS = [
    "卍", "卐", "〤", "丹", "丸", "云", "亗",
    "爻", "龘", "☬", "☯", "⛧", "♛", "◈",
]

RARE_FRAMES = [
    ("卍", "卐"), ("丹", "丹"), ("云", "云"), ("龘", "龘"),
    ("☬", "☬"), ("☯", "☯"), ("⛧", "⛧"), ("◈", "◈"),
]

UNIQUE_STEMS = [
    "SIAM", "OBLIVION", "SERAPH", "TYPHOON", "PHOENIX", "GRIFFIN",
    "WRAITH", "BANSHEE", "CHIMERA", "MANTIS", "JAGUAR", "COBRA",
    "SCX", "SABER", "KATANA", "NINJA", "SENSEI", "SHOGUN",
    "EMPEROR", "WARLORD", "OVERLORD", "MONARCH", "SOVEREIGN", "PARAGON",
    "VANGUARD", "SENTINEL", "PALADIN", "TEMPLAR", "CRUSADER", "GLADIATOR",
    "CENTURION", "SPARTAN", "VIKING", "ASSASSIN", "SORCERER", "WARLOCK",
    "NECRO", "ABYSS", "INFERNO", "PURGATORY", "NIRVANA", "CHAOS",
    "OMEGA", "ALPHA", "SIGMA", "DELTA", "QUANTUM", "NEUTRON",
    "PLASMA", "VOLT", "SURGE", "STORM", "FROST", "EMBER",
    "SIAM_CODEX", "ONYX", "OBSIDIAN", "QUARTZ", "AZURE", "CRIMSON",
]

UNIQUE_TAGS = ["xOP", "xBD", "xFF", "xVIP", "xPRO", "xGOD", "x77", "x99", "x24", "x42"]

_TLS = threading.local()
_SAVE_LOCK = threading.Lock()
_PRINT_LOCK = threading.Lock()
_FAST_POOL = collections.deque(maxlen=8000)
_WORKING_POOL = collections.deque(maxlen=800)
_SEEN_PROXIES = set()
_SAVED_PROXIES = set()
_POOL_LOCK = threading.Lock()
_HARVESTER_STARTED = False
_STOP_GLOBAL = threading.Event()

try:
    import socks
    HAS_SOCKS = True
except ImportError:
    HAS_SOCKS = False


# ==================== UI ====================
class C:
    R    = "\033[0m"
    B    = "\033[1m"
    D    = "\033[38;5;240m"
    D2   = "\033[38;5;245m"
    RED  = "\033[38;5;196m"
    ORG  = "\033[38;5;208m"
    GLD  = "\033[38;5;214m"
    YEL  = "\033[38;5;220m"
    BYEL = "\033[1;38;5;220m"
    GRN  = "\033[38;5;46m"
    BGRN = "\033[1;38;5;49m"
    MINT = "\033[38;5;121m"
    CYN  = "\033[38;5;51m"
    BCYN = "\033[1;38;5;45m"
    BLU  = "\033[38;5;39m"
    MAG  = "\033[38;5;201m"
    BMAG = "\033[1;38;5;171m"
    WHT  = "\033[38;5;252m"
    BWHT = "\033[1;38;5;255m"
    BG_GRN = "\033[48;5;28m\033[1;38;5;255m"
    BG_CYN = "\033[48;5;24m\033[1;38;5;255m"
    BG_GLD = "\033[48;5;136m\033[1;38;5;255m"
    BG_RED = "\033[48;5;160m\033[1;38;5;255m"
    BG_MAG = "\033[48;5;90m\033[1;38;5;255m"


_ANSI_RE = re.compile(r"\033\[[0-9;]*m")


def _vis_len(text: str) -> int:
    clean = _ANSI_RE.sub("", str(text))
    w = 0
    for ch in clean:
        if unicodedata.combining(ch):
            continue
        eaw = unicodedata.east_asian_width(ch)
        if ord(ch) >= 0x1F000 or eaw in ("W", "F"):
            w += 2
        else:
            w += 1
    return w


def _clip_vis(text: str, max_w: int) -> str:
    if _vis_len(text) <= max_w:
        return text
    raw = _ANSI_RE.sub("", str(text))
    out, cur = [], 0
    for ch in raw:
        if unicodedata.combining(ch):
            continue
        cw = 2 if (ord(ch) >= 0x1F000 or unicodedata.east_asian_width(ch) in ("W", "F")) else 1
        if cur + cw > max(1, max_w - 3):
            break
        out.append(ch)
        cur += cw
    return "".join(out) + "..."


def _term_width():
    try:
        cols = shutil.get_terminal_size((68, 24)).columns
    except Exception:
        cols = 68
    return max(56, min(76, cols - 2))


def _gradient_text(text: str, colors: list) -> str:
    out, i = [], 0
    for ch in text:
        if ch == " ":
            out.append(" ")
        else:
            out.append(f"{colors[i % len(colors)]}{ch}{C.R}")
            i += 1
    return "".join(out)


def _box_top(title: str, badge: str, border: str, title_col: str, badge_col: str, box_w: int) -> str:
    t = f" {title} "
    t_len = _vis_len(t)
    if badge:
        b = f" {badge} "
        b_len = _vis_len(b)
        fill = box_w - 9 - t_len - b_len
        if fill < 2:
            fill = 2
        return f"  {border}╭─[{title_col}{t}{C.R}{border}]{'─' * fill}[{badge_col}{b}{C.R}{border}]─╮{C.R}"
    fill = box_w - 7 - t_len
    if fill < 2:
        fill = 2
    return f"  {border}╭─[{title_col}{t}{C.R}{border}]{'─' * fill}─╮{C.R}"


def _box_bottom(border: str, box_w: int) -> str:
    return f"  {border}╰{'─' * (box_w - 2)}╯{C.R}"


def _box_sep(border: str, box_w: int, label: str = "") -> str:
    inner = box_w - 2
    if label:
        lbl = f" {label} "
        fill = inner - 2 - _vis_len(lbl)
        if fill < 2:
            fill = 2
        fl = fill // 2
        fr = fill - fl
        return f"  {border}├{'─' * fl}[{C.D2}{lbl}{C.R}{border}]{'─' * fr}┤{C.R}"
    return f"  {border}├{'─' * inner}┤{C.R}"


def _box_row(content: str, border: str, box_w: int) -> str:
    content_w = box_w - 4
    vl = _vis_len(content)
    if vl > content_w:
        content = _clip_vis(content, content_w)
        vl = _vis_len(content)
    pad = content_w - vl
    return f"  {border}│{C.R} {content}{' ' * pad} {border}│{C.R}"


def _box_row_centered(content: str, border: str, box_w: int) -> str:
    content_w = box_w - 4
    vl = _vis_len(content)
    if vl > content_w:
        content = _clip_vis(content, content_w)
        vl = _vis_len(content)
    lp = (content_w - vl) // 2
    rp = content_w - vl - lp
    return f"  {border}│{C.R} {' ' * lp}{content}{' ' * rp} {border}│{C.R}"


def print_banner():
    os.system("clear" if os.name == "posix" else "cls")
    box_w = _term_width()
    b = C.BCYN

    grad_a = [C.BCYN, C.BLU, C.MINT, C.BGRN]
    grad_b = [C.BGRN, C.MINT, C.BLU, C.BCYN]

    title_line = (
        f"{C.BCYN}⚡{C.R}  "
        f"{_gradient_text('S I A M', grad_a)}"
        f"   {C.BYEL}·{C.R}   "
        f"{_gradient_text('C O D E X', grad_b)}"
        f"  {C.BCYN}⚡{C.R}"
    )

    divider = f"{C.D}{'─' * 34}{C.R}"
    subtitle = f"{C.BYEL}★{C.R}  {C.BWHT}O B 5 6   ·   G U E S T   G E N E R A T O R{C.R}  {C.BYEL}★{C.R}"

    feats = (
        f"{C.MINT}▸{C.R} {C.BWHT}{MAX_WORKERS} Workers{C.R}"
        f"   {C.D}·{C.R}   "
        f"{C.MINT}▸{C.R} {C.BWHT}Infinite Proxy{C.R}"
        f"   {C.D}·{C.R}   "
        f"{C.BYEL}★{C.R} {C.BWHT}Rare ID Filter{C.R}"
        f"   {C.D}·{C.R}   "
        f"{C.MINT}▸{C.R} {C.BWHT}Auto Password{C.R}"
    )

    print()
    print(_box_top("S C X  E N G I N E", "v-OB56", b, C.BWHT, C.BYEL, box_w))
    print(_box_row("", b, box_w))
    print(_box_row_centered(title_line, b, box_w))
    print(_box_row("", b, box_w))
    print(_box_row_centered(divider, b, box_w))
    print(_box_row("", b, box_w))
    print(_box_row_centered(subtitle, b, box_w))
    print(_box_row("", b, box_w))
    print(_box_row_centered(feats, b, box_w))
    print(_box_row("", b, box_w))
    print(_box_bottom(b, box_w))
    print()


def _ask_styled(step_no: str, label: str, hint: str = "", default: str = "") -> str:
    box_w = _term_width()
    b = C.BLU
    t = f" {step_no} "
    fill = (box_w - 2) - _vis_len(t) - 3
    if fill < 2:
        fill = 2
    print(f"  {b}╭─[{C.BG_CYN}{t}{C.R}{b}]{'─' * fill}─╮{C.R}")
    print(_box_row("", b, box_w))
    print(_box_row(f"{C.BCYN}▸{C.R}  {C.BWHT}{label}{C.R}", b, box_w))
    if hint:
        print(_box_row(f"   {C.D2}{hint}{C.R}", b, box_w))
    print(_box_row("", b, box_w))
    print(_box_bottom(b, box_w))
    try:
        val = input(f"    {C.BCYN}❯{C.R}  {C.BWHT}").strip()
        print(C.R, end="")
        return val if val else default
    except EOFError:
        print(C.R, end="")
        return default


_CARD_PALETTE = [C.BCYN, C.BGRN, C.BYEL, C.BMAG, C.ORG, C.BLU]


def print_account_card(idx, total, acc: dict, dt: float, retry_num: int, is_rare: bool):
    box_w = _term_width()
    if is_rare:
        b_col = C.BYEL
        badge = "★ RARE ★"
    else:
        idx_num = idx if isinstance(idx, int) else 0
        b_col = _CARD_PALETTE[idx_num % len(_CARD_PALETTE)]
        badge = f"#{idx}/{total}"

    if acc.get("activated"):
        st_pill = f"{C.BG_GRN} ● ACTIVATED {C.R}"
    elif acc.get("jwt_token"):
        st_pill = f"{C.BG_GLD} ● JWT VERIFIED {C.R}"
    else:
        st_pill = f"{C.BG_RED} ● REGISTERED {C.R}"

    lines = [""]
    lines.append(_box_top("◆ ACCOUNT", badge, b_col, C.BWHT, C.BYEL, box_w))
    lines.append(_box_row("", b_col, box_w))
    lines.append(_box_row(f"  {C.BCYN}▸{C.R}  {C.D2}Nickname{C.R}     {C.D}◈{C.R}   {C.BYEL}{acc['nickname']}{C.R}", b_col, box_w))
    lines.append(_box_row(f"  {C.BCYN}▸{C.R}  {C.D2}Game UID{C.R}     {C.D}◈{C.R}   {C.BMAG}{acc['game_uid']}{C.R}", b_col, box_w))
    lines.append(_box_row(f"  {C.BCYN}▸{C.R}  {C.D2}Server{C.R}       {C.D}◈{C.R}   {C.BCYN}{acc['server']}{C.R}", b_col, box_w))
    lines.append(_box_row("", b_col, box_w))

    inner_w = box_w - 2
    content_w = inner_w - 2
    nested_indent = 2
    nested_w = content_w - nested_indent * 2
    if nested_w < 30:
        nested_w = content_w - 2
        nested_indent = 1
    nested_inner = nested_w - 2
    nested_content_w = nested_inner - 2

    n_col = C.BGRN
    cred_title = "◆ LOGIN CREDENTIALS"
    ct = f" {cred_title} "
    ct_len = _vis_len(ct)
    n_fill = nested_inner - 3 - ct_len
    if n_fill < 2:
        n_fill = 2
    right_pad = content_w - nested_indent - nested_w
    if right_pad < 0:
        right_pad = 0

    def _nested_line(content_line: str) -> str:
        return f"{' ' * nested_indent}{content_line}{' ' * right_pad}"

    n_top = f"{n_col}╭─[{C.BWHT}{ct}{C.R}{n_col}]{'─' * n_fill}─╮{C.R}"
    lines.append(_box_row(_nested_line(n_top), b_col, box_w))

    uid_lbl = f"{C.MINT}LOGIN UID{C.R}"
    uid_val = f"{C.BWHT}{acc['login_uid']}{C.R}"
    uid_content = f"  {uid_lbl}   {C.D2}▸{C.R}   {uid_val}"
    uv = _vis_len(uid_content)
    if uv > nested_content_w:
        avail = nested_content_w - _vis_len(f"  {uid_lbl}   {C.D2}▸{C.R}   ") - 1
        if avail > 3:
            uid_content = f"  {uid_lbl}   {C.D2}▸{C.R}   {C.BWHT}{_clip_vis(acc['login_uid'], avail)}{C.R}"
            uv = _vis_len(uid_content)
    uid_pad = max(0, nested_content_w - uv)
    lines.append(_box_row(_nested_line(f"{n_col}│{C.R} {uid_content}{' ' * uid_pad} {n_col}│{C.R}"), b_col, box_w))

    pw_lbl = f"{C.ORG}PASSWORD{C.R}"
    pw_val = f"{C.BWHT}{acc['password']}{C.R}"
    pw_content = f"  {pw_lbl}    {C.D2}▸{C.R}   {pw_val}"
    pv = _vis_len(pw_content)
    if pv > nested_content_w:
        avail = nested_content_w - _vis_len(f"  {pw_lbl}    {C.D2}▸{C.R}   ") - 1
        if avail > 3:
            pw_content = f"  {pw_lbl}    {C.D2}▸{C.R}   {C.BWHT}{_clip_vis(acc['password'], avail)}{C.R}"
            pv = _vis_len(pw_content)
    pw_pad = max(0, nested_content_w - pv)
    lines.append(_box_row(_nested_line(f"{n_col}│{C.R} {pw_content}{' ' * pw_pad} {n_col}│{C.R}"), b_col, box_w))

    combo = f"{acc['login_uid']}:{acc['password']}"
    cmb_lbl = f"{C.D2}COPY{C.R}       {C.D2}▸{C.R}"
    cmb_content = f"  {cmb_lbl}   {C.GLD}{combo}{C.R}"
    cv = _vis_len(cmb_content)
    if cv > nested_content_w:
        avail = nested_content_w - _vis_len(f"  {cmb_lbl}   ") - 1
        if avail > 3:
            cmb_content = f"  {cmb_lbl}   {C.GLD}{_clip_vis(combo, avail)}{C.R}"
            cv = _vis_len(cmb_content)
    cmb_pad = max(0, nested_content_w - cv)
    lines.append(_box_row(_nested_line(f"{n_col}│{C.R} {cmb_content}{' ' * cmb_pad} {n_col}│{C.R}"), b_col, box_w))

    n_bot = f"{n_col}╰{'─' * nested_inner}╯{C.R}"
    lines.append(_box_row(_nested_line(n_bot), b_col, box_w))
    lines.append(_box_row("", b_col, box_w))

    try_str = f"   {C.D}·{C.R}   {C.D2}try #{retry_num}{C.R}" if retry_num > 1 else ""
    status_line = f"  {st_pill}   {C.D}·{C.R}   {C.BYEL}{dt:.1f}s{C.R}{try_str}"
    lines.append(_box_row(status_line, b_col, box_w))
    lines.append(_box_row("", b_col, box_w))
    lines.append(_box_bottom(b_col, box_w))

    with _PRINT_LOCK:
        print("\n".join(lines), flush=True)


def _print_stats_line(created: int, start_time: float, pool_size: int):
    elapsed = time.monotonic() - start_time
    rate = (created / elapsed * 60) if elapsed > 0 else 0.0
    mins = int(elapsed // 60)
    secs = int(elapsed % 60)
    box_w = _term_width()
    bar_len = box_w - 2
    line = (
        f"  {C.D}{'─' * bar_len}{C.R}\n"
        f"   {C.MINT}⚡{C.R}  {C.D2}Total{C.R} {C.BYEL}{created}{C.R}"
        f"    {C.D}·{C.R}   {C.D2}Rate{C.R} {C.BYEL}{rate:.1f}/min{C.R}"
        f"    {C.D}·{C.R}   {C.D2}Pool{C.R} {C.BGRN}{pool_size}{C.R}"
        f"    {C.D}·{C.R}   {C.D2}Elapsed{C.R} {C.BCYN}{mins:02d}:{secs:02d}{C.R}"
        f"\n  {C.D}{'─' * bar_len}{C.R}"
    )
    with _PRINT_LOCK:
        print(line, flush=True)


# ==================== HTTP ====================
def _get_session():
    s = getattr(_TLS, "session", None)
    if s is None:
        s = requests.Session()
        s.verify = False
        adapter = requests.adapters.HTTPAdapter(pool_connections=200, pool_maxsize=200, max_retries=0)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        s.headers.update({"Accept-Encoding": "gzip, deflate", "Connection": "Keep-Alive"})
        _TLS.session = s
    return s


def _rand_super(n: int) -> str:
    if n <= 0:
        return ""
    seed = SUPER_DIGITS if random.random() < 0.7 else SUPER_ALL
    return "".join(random.choice(seed) for _ in range(n))


def generate_stylish_name(custom_base: str = "") -> str:
    allowed = set(string.ascii_letters + string.digits + "_-" + SUPER_ALL)
    clean = "".join(ch for ch in custom_base.strip() if ch in allowed)
    stem = clean[:8].upper() if clean else random.choice(UNIQUE_STEMS)[:8]
    style_mode = random.randint(1, 6)
    if style_mode == 1:
        l_g, r_g = random.choice(RARE_FRAMES)
        core = f"{l_g}{stem[:6]}{r_g}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 2:
        tag = random.choice(UNIQUE_TAGS)
        core = f"{stem[:6]}{tag}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 3:
        g = random.choice(RARE_GLYPHS)
        core = f"{g}{stem[:7]}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 4:
        g = random.choice(RARE_GLYPHS)
        core = f"{stem[:6]}{g}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 5:
        l_g, r_g = random.choice(RARE_FRAMES)
        num = "".join(random.choices(SUPER_ALL, k=2))
        name = f"{l_g}{stem[:6]}{num}{r_g}"
    else:
        name = f"{stem[:7]}{_rand_super(12 - len(stem[:7]))}"
    return name[:12]


# ==================== PASSWORD ====================
def generate_password() -> str:
    rnd = "".join(random.choices(_PW_CHARS, k=12))
    if _PASSWORD_PREFIX:
        return f"{_PASSWORD_PREFIX}_{_PASSWORD_BRAND}_{rnd}"
    return f"{_PASSWORD_BRAND}_{rnd}"


# ==================== PROXY ENGINE ====================
PROXY_SOURCES_SOCKS5 = [
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/socks5/data.txt",
    "https://raw.githubusercontent.com/ProxyScrape/free-proxy-list/main/proxy-list/data/socks5.txt",
    "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/socks5.txt",
    "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&protocol=socks5&proxy_format=ipport&format=text&timeout=2500",
    "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks5&timeout=2500&country=all",
    "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks5.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
    "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/SOCKS5_RAW.txt",
    "https://raw.githubusercontent.com/vakhov/fresh-proxy-list/master/socks5.txt",
]

PROXY_SOURCES_SOCKS4 = [
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/socks4/data.txt",
    "https://raw.githubusercontent.com/ProxyScrape/free-proxy-list/main/proxy-list/data/socks4.txt",
    "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/socks4.txt",
    "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&protocol=socks4&proxy_format=ipport&format=text&timeout=2500",
    "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks4.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks4.txt",
    "https://raw.githubusercontent.com/vakhov/fresh-proxy-list/master/socks4.txt",
]

PROXY_SOURCES_HTTP = [
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/http/data.txt",
    "https://raw.githubusercontent.com/ProxyScrape/free-proxy-list/main/proxy-list/data/http.txt",
    "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/http.txt",
    "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/https.txt",
    "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&protocol=http&proxy_format=ipport&format=text&timeout=2500",
    "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=2500&country=all&ssl=yes",
    "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/vakhov/fresh-proxy-list/master/http.txt",
    "https://raw.githubusercontent.com/vakhov/fresh-proxy-list/master/https.txt",
    "https://raw.githubusercontent.com/prxchk/proxy-list/main/http.txt",
]

_IP_PORT_RE = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3}:\d{2,5})")


def _ensure_output_dir():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    return OUTPUT_FOLDER


def save_working_proxy(proxy_url: str):
    if not proxy_url:
        return
    with _POOL_LOCK:
        if proxy_url not in _WORKING_POOL:
            _WORKING_POOL.appendleft(proxy_url)
    with _SAVE_LOCK:
        if proxy_url in _SAVED_PROXIES:
            return
        _SAVED_PROXIES.add(proxy_url)
        _ensure_output_dir()
        try:
            with open(WORKING_PROXY_FILE, "a", encoding="utf-8") as f:
                f.write(proxy_url + "\n")
        except Exception:
            pass


def _tcp_ping_proxy(proxy_url: str, timeout: float = 0.8):
    try:
        host_port = proxy_url.split("://", 1)[-1]
        ip, port_s = host_port.split(":", 1)
        port = int(port_s)
        t0 = time.monotonic()
        with socket.create_connection((ip, port), timeout=timeout):
            latency = time.monotonic() - t0
            return latency, proxy_url
    except Exception:
        return None


def _scrape_and_rank_proxies(max_raw_check: int = 2000) -> int:
    _ensure_output_dir()
    for fn in (WORKING_PROXY_FILE, "working_proxies.txt", "proxies.txt", os.path.join(OUTPUT_FOLDER, "proxies.txt")):
        if os.path.exists(fn):
            try:
                with open(fn, "r", encoding="utf-8") as f:
                    for line in f:
                        p = line.strip()
                        if not p or ":" not in p:
                            continue
                        full = p if "://" in p else f"http://{p}"
                        with _POOL_LOCK:
                            if full not in _WORKING_POOL:
                                _WORKING_POOL.append(full)
                                _SAVED_PROXIES.add(full)
            except Exception:
                pass

    sources = []
    if HAS_SOCKS:
        sources.extend([("socks5h", u) for u in PROXY_SOURCES_SOCKS5])
        sources.extend([("socks4", u) for u in PROXY_SOURCES_SOCKS4])
    sources.extend([("http", u) for u in PROXY_SOURCES_HTTP])

    raw_found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
        def _fetch(item):
            scheme, url = item
            out = []
            try:
                r = requests.get(url, timeout=4.0)
                if r.status_code == 200:
                    for m in _IP_PORT_RE.findall(r.text):
                        out.append(f"{scheme}://{m}")
            except Exception:
                pass
            return out

        for res in ex.map(_fetch, sources):
            raw_found.extend(res)

    random.shuffle(raw_found)
    candidates = []
    with _POOL_LOCK:
        if len(_SEEN_PROXIES) > 25000:
            _SEEN_PROXIES.clear()
        for p in raw_found:
            if p not in _SEEN_PROXIES:
                _SEEN_PROXIES.add(p)
                candidates.append(p)
                if len(candidates) >= max_raw_check:
                    break

    if not candidates:
        return len(_FAST_POOL) + len(_WORKING_POOL)

    alive = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=300) as ex:
        for res in ex.map(_tcp_ping_proxy, candidates):
            if res is not None:
                alive.append(res)

    alive.sort(key=lambda x: x[0])
    with _POOL_LOCK:
        for _, p in alive:
            _FAST_POOL.append(p)

    return len(_FAST_POOL) + len(_WORKING_POOL)


def _start_background_harvester():
    global _HARVESTER_STARTED
    if _HARVESTER_STARTED:
        return
    _HARVESTER_STARTED = True

    def _loop():
        while not _STOP_GLOBAL.is_set():
            try:
                if len(_FAST_POOL) < 1000:
                    _scrape_and_rank_proxies(max_raw_check=2000)
            except Exception:
                pass
            time.sleep(1.5)

    t = threading.Thread(target=_loop, daemon=True)
    t.start()


def _pop_fast_batch(batch_size: int = 40):
    batch = []
    with _POOL_LOCK:
        w_take = min(len(_WORKING_POOL), max(8, batch_size // 4))
        for _ in range(w_take):
            p = _WORKING_POOL.popleft()
            _WORKING_POOL.append(p)
            batch.append(p)
        while len(batch) < batch_size and _FAST_POOL:
            batch.append(_FAST_POOL.popleft())
    return batch


# ==================== CRYPTO ====================
def _gen_sig(payload: str) -> str:
    return hmac.new(HKEY.encode(), payload.encode(), hashlib.sha256).hexdigest()


_AES_SBOX = (
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
)
_AES_RCON = (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36)


def _xtime(a: int) -> int:
    return (((a << 1) ^ 0x1B) & 0xFF) if (a & 0x80) else (a << 1)


def _aes_key_expansion(key: bytes):
    w = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    for i in range(4, 44):
        temp = list(w[i - 1])
        if i % 4 == 0:
            temp = [_AES_SBOX[temp[1]] ^ _AES_RCON[i // 4 - 1], _AES_SBOX[temp[2]], _AES_SBOX[temp[3]], _AES_SBOX[temp[0]]]
        w.append([w[i - 4][j] ^ temp[j] for j in range(4)])
    return w


_XK_EXPANDED = _aes_key_expansion(xK)


def _aes_encrypt_block(block: bytes) -> bytes:
    w = _XK_EXPANDED
    s = [[block[r + 4 * c] for c in range(4)] for r in range(4)]
    for c in range(4):
        for r in range(4):
            s[r][c] ^= w[c][r]
    for rnd in range(1, 11):
        for r in range(4):
            for c in range(4):
                s[r][c] = _AES_SBOX[s[r][c]]
        s[1] = s[1][1:] + s[1][:1]
        s[2] = s[2][2:] + s[2][:2]
        s[3] = s[3][3:] + s[3][:3]
        if rnd < 10:
            for c in range(4):
                a0, a1, a2, a3 = s[0][c], s[1][c], s[2][c], s[3][c]
                t = a0 ^ a1 ^ a2 ^ a3
                s[0][c] ^= t ^ _xtime(a0 ^ a1)
                s[1][c] ^= t ^ _xtime(a1 ^ a2)
                s[2][c] ^= t ^ _xtime(a2 ^ a3)
                s[3][c] ^= t ^ _xtime(a3 ^ a0)
        for c in range(4):
            for r in range(4):
                s[r][c] ^= w[4 * rnd + c][r]
    return bytes(s[r][c] for c in range(4) for r in range(4))


def _aes_encrypt(data: bytes) -> bytes:
    if _HAS_PYCRYPTO:
        return AES.new(xK, AES.MODE_CBC, xV).encrypt(pad(data, 16))
    pad_len = 16 - (len(data) % 16)
    padded = data + bytes([pad_len] * pad_len)
    prev = xV
    out = bytearray()
    for i in range(0, len(padded), 16):
        blk = bytes(padded[i + j] ^ prev[j] for j in range(16))
        enc = _aes_encrypt_block(blk)
        out.extend(enc)
        prev = enc
    return bytes(out)


def _encode_varint(n: int) -> bytes:
    if n < 0:
        n &= (1 << 64) - 1
    out = []
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def _proto(fields: dict) -> bytes:
    out = bytearray()
    for f in sorted(fields):
        v = fields[f]
        if isinstance(v, int):
            out += _encode_varint((f << 3) | 0) + _encode_varint(v)
        elif isinstance(v, (str, bytes)):
            b = v.encode() if isinstance(v, str) else v
            out += _encode_varint((f << 3) | 2) + _encode_varint(len(b)) + b
        elif isinstance(v, dict):
            nested = _proto(v)
            out += _encode_varint((f << 3) | 2) + _encode_varint(len(nested)) + nested
    return bytes(out)


def _first_varint(data: bytes, want: int):
    off = 0
    while off < len(data):
        key = shift = 0
        while True:
            b = data[off]; off += 1
            key |= (b & 0x7F) << shift
            if not (b & 0x80):
                break
            shift += 7
        fn, wt = key >> 3, key & 7
        if wt == 0:
            v = shift = 0
            while True:
                b = data[off]; off += 1
                v |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            if fn == want:
                return v
        elif wt == 2:
            ln = shift = 0
            while True:
                b = data[off]; off += 1
                ln |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            off += ln
        elif wt == 1:
            off += 8
        elif wt == 5:
            off += 4
        else:
            break
    return None


def get_server_time():
    now = datetime.now(timezone.utc)
    return int(now.timestamp()), now.strftime("%Y-%m-%d %H:%M:%S")


# ==================== OAUTH / REGISTER ====================
def _try_register_once(proxy_url=None, req_timeout=PROXY_TIMEOUT):
    sess = _get_session()
    url = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    password = generate_password()
    body = json.dumps(
        {"app_id": 100067, "client_type": 2, "password": password, "source": 2},
        separators=(",", ":"),
    )
    headers = {
        "User-Agent": MSDK_UA,
        "Authorization": f"Signature {_gen_sig(body)}",
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Host": "100067.connect.garena.com",
        "Connection": "Keep-Alive",
    }
    prox = {"http": proxy_url, "https": proxy_url} if proxy_url else None
    r = sess.post(url, headers=headers, data=body, timeout=req_timeout, proxies=prox)
    if r.status_code == 200:
        j = r.json()
        if "data" in j and "uid" in j["data"]:
            return str(j["data"]["uid"]), password, prox, proxy_url
    return None, None, None, None


def _race_register(targets, deadline_ts):
    if not targets:
        return None, None, None, None
    stop_evt = threading.Event()
    result = {}

    def _worker(p):
        if stop_evt.is_set() or _STOP_GLOBAL.is_set() or time.monotonic() >= deadline_ts:
            return
        try:
            to = DIRECT_TIMEOUT if p is None else PROXY_TIMEOUT
            uid, pw, prox, purl = _try_register_once(p, req_timeout=to)
            if uid and not stop_evt.is_set():
                stop_evt.set()
                result["uid"] = uid
                result["pw"] = pw
                result["prox"] = prox
                result["purl"] = purl
        except Exception:
            pass

    ex = concurrent.futures.ThreadPoolExecutor(max_workers=len(targets))
    try:
        futures = [ex.submit(_worker, t) for t in targets]
        for _ in concurrent.futures.as_completed(futures):
            if stop_evt.is_set() or time.monotonic() >= deadline_ts:
                break
    except Exception:
        pass
    finally:
        ex.shutdown(wait=False)

    if "uid" in result:
        save_working_proxy(result["purl"])
        return result["uid"], result["pw"], result["prox"], result["purl"]
    return None, None, None, None


def guest_register(preferred_proxy=None, deadline_ts=None):
    deadline_ts = deadline_ts or (time.monotonic() + MAX_TIMEOUT_SEC)

    initial = [None]
    if preferred_proxy:
        initial.append(preferred_proxy)
    initial.extend(_pop_fast_batch(20))

    result = _race_register(initial, deadline_ts)
    if result[0]:
        return result

    while time.monotonic() < deadline_ts and not _STOP_GLOBAL.is_set():
        batch = _pop_fast_batch(40)
        if not batch:
            time.sleep(0.2)
            continue
        result = _race_register(batch, deadline_ts)
        if result[0]:
            return result

    return None, None, None, None


def guest_token(uid: str, password: str, prox=None):
    sess = _get_session()
    url = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    body = json.dumps(
        {
            "client_id": 100067,
            "client_secret": HKEY,
            "client_type": 2,
            "password": password,
            "response_type": "token",
            "uid": int(uid),
        },
        separators=(",", ":"),
    )
    headers = {
        "User-Agent": MSDK_UA,
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Host": "100067.connect.garena.com",
        "Connection": "Keep-Alive",
    }
    for attempt in range(3):
        try:
            use_prox = prox if attempt < 2 else None
            to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
            r = sess.post(url, headers=headers, data=body, timeout=to, proxies=use_prox)
            if r.status_code == 200:
                j = r.json()
                if "data" in j and "access_token" in j["data"]:
                    d = j["data"]
                    return {"access_token": d["access_token"], "open_id": d.get("open_id", "")}
        except Exception:
            pass
    return None


# ==================== MAJOR REGISTER / NEWBIE / PING ====================
def major_register(open_id, access_token, base_name, sync_ts, prox=None):
    sess = _get_session()
    encoded = "".join(chr(ord(c) ^ KEYSTREAM[i % len(KEYSTREAM)]) for i, c in enumerate(open_id))
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-GA-SV": str(sync_ts),
        "Authorization": "Bearer",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
        "Connection": "Keep-Alive",
    }

    for attempt in range(4):
        if attempt == 0:
            nickname = base_name[:12]
        else:
            suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=3))
            nickname = f"{base_name[:9]}{suffix}"

        fields = {
            1: nickname, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 8: 4,
            13: 1, 14: encoded.encode("latin1"), 15: LANG, 16: 1,
            20: CLIENT_VERSION, 21: 1, 22: bytes.fromhex(FIELD22_HEX),
        }
        payload = _aes_encrypt(_proto(fields))
        try:
            use_prox = prox if attempt == 1 else None
            to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
            r = sess.post(f"https://{LOGIN_HOST}/MajorRegister", data=payload, headers=headers, timeout=to, proxies=use_prox)
            if r.status_code == 200:
                aid = _first_varint(r.content, 3)
                if aid:
                    return str(aid), nickname
        except Exception:
            pass
    return None, None


def choose_newbie_choice(access_token, sync_ts, prox=None):
    sess = _get_session()
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-GA-SV": str(sync_ts),
        "Authorization": f"Bearer {access_token}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
        "Connection": "Keep-Alive",
    }
    payload = _aes_encrypt(_proto({1: 1}))
    for attempt in range(2):
        try:
            use_prox = prox if attempt == 1 else None
            to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
            r = sess.post(f"https://{LOGIN_HOST}/ChooseNewbieChoice", data=payload, headers=headers, timeout=to, proxies=use_prox)
            if r.status_code == 200 and r.content:
                return True
        except Exception:
            pass
    return False


def ping_heartbeat(jwt_token, sync_ts, prox=None):
    sess = _get_session()
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-GA-SV": str(sync_ts),
        "Authorization": f"Bearer {jwt_token}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
    }
    payload = _aes_encrypt(_proto({1: 1}))
    for attempt in range(2):
        try:
            use_prox = prox if attempt == 1 else None
            to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
            r = sess.post(f"https://{LOGIN_HOST}/Ping", data=payload, headers=headers, timeout=to, proxies=use_prox)
            if r.status_code == 200:
                return True
        except Exception:
            pass
    return False


# ==================== MAJOR LOGIN ====================
def _login_fields(access_token, open_id, server_time_str, region):
    dev_uuid = f"Google|{uuid.uuid4()}"
    P = {}
    if region == "IND":
        P[3] = server_time_str; P[4] = "free fire"; P[5] = 1; P[7] = CLIENT_VERSION
        P[8] = "Android OS 14 / API-34 (UP1A.231005.007/E156BXXS6AYD4)"
        P[9] = "Handheld"; P[10] = "airtel"; P[11] = "CarrierDataNetwork"
        P[12] = 2340; P[13] = 1080; P[14] = "295"
        P[15] = "ARM64 FP ASIMD AES | 2200 | 8"; P[16] = 5586
        P[17] = "Mali-G57 MC2"; P[18] = "OpenGL ES 3.2 v1.r38p1"
        P[19] = dev_uuid
        P[20] = f"27.61.{random.randint(1,254)}.{random.randint(1,254)}"
        P[21] = "en"; P[22] = open_id; P[23] = "4"
        P[24] = "Handheld"; P[25] = "samsung SM-A155F"; P[26] = "IND"
        P[29] = access_token; P[30] = 1; P[41] = "airtel"; P[42] = "4G"
        P[57] = "7428b253defc164018c604a1ebbfebdf"
        P[60] = 108009; P[61] = 3859; P[62] = 5023; P[64] = 3987
        P[65] = 108009; P[66] = 3987; P[67] = 108009; P[70] = 4; P[73] = 3
        P[74] = "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64"
        P[76] = 3
        P[77] = "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk"
        P[78] = 3; P[79] = 2; P[81] = "64"; P[83] = CLIENT_VERSION_CODE
        P[85] = 3; P[86] = "OpenGLES2"; P[87] = 8191; P[88] = 4
        P[90] = "Coimbatore"; P[91] = "TN"; P[92] = random.randint(5000, 9500); P[93] = "android"
        P[94] = "KqsHT54jON6bxITmlrRyOrXWBqKqZ4BoqPzT/mhtriAfRt2dt7gC8pnAJfj11alcEUA5sD8BshSYQhxXT9RFmU6YzcI1FKK4MwxJcF4+kvelPD1H"
        P[95] = 111207; P[96] = '{"cur_rate":null,"support_etc2":false}'
        P[97] = 1; P[99] = "4"; P[100] = "4"; P[102] = _proto({8: 3602980918476556118})
        P[104] = 11921; P[105] = 1
        P[106] = "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87"
        P[107] = "1.6168622e0868ddbd"
    else:
        P[3] = server_time_str; P[4] = "free fire"; P[5] = 1; P[7] = CLIENT_VERSION
        P[8] = "Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)"
        P[9] = "Handheld"; P[10] = "Grameenphone"; P[11] = "WIFI"
        P[12] = 1666; P[13] = 750; P[14] = "352"
        P[15] = "ARM64 FP ASIMD AES | 2400 | 8"; P[16] = 5563
        P[17] = "Mali-G57 MC2"; P[18] = "OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139"
        P[19] = dev_uuid
        P[20] = f"103.{random.randint(4,15)}.{random.randint(1,254)}.{random.randint(1,254)}"
        P[21] = "en"; P[22] = open_id; P[23] = "4"
        P[24] = "Handheld"; P[25] = "Xiaomi 2312DRAABI"; P[26] = "BD"
        P[29] = access_token; P[30] = 1; P[41] = "Grameenphone"; P[42] = "WIFI"
        P[57] = "7428b253defc164018c604a1ebbfebdf"
        P[60] = 109685; P[61] = 58294; P[62] = 797; P[63] = 18000
        P[64] = 58818; P[65] = 109685; P[66] = 58818; P[67] = 109685; P[73] = 2
        P[74] = "/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64"
        P[76] = 1
        P[77] = "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk"
        P[78] = 3; P[79] = 2; P[81] = "64"; P[83] = CLIENT_VERSION_CODE
        P[85] = 3; P[86] = "OpenGLES2"; P[87] = 4095; P[88] = 4
        P[90] = "Dhaka"; P[91] = "C"; P[92] = random.randint(5000, 9000); P[93] = "android"
        P[94] = "KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3"
        P[95] = 111207; P[96] = '{"cur_rate":[60,90,120],"support_etc2":false}'
        P[97] = 1; P[98] = 1; P[99] = "4"; P[100] = "4"
        P[102] = _proto({8: 3602980918476556118})
        P[103] = 1; P[104] = 45174; P[105] = 1
        P[106] = "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a"
        P[107] = "1.9393e7b8e53e8aeb"
    return P


def build_login_payload(access_token, open_id, server_time_str, region):
    return _aes_encrypt(_proto(_login_fields(access_token, open_id, server_time_str, region)))


def _parse_major_login_res(raw: bytes):
    if not raw or len(raw) < 20:
        return None
    offsets = [0, 64] + [o for o in range(1, min(128, len(raw))) if o != 64]
    for off in offsets:
        if off >= len(raw):
            continue
        buf = raw[off:]
        pos = 0
        n = len(buf)
        fields = {}
        ok = True
        while pos < n:
            key = shift = 0
            while pos < n:
                b = buf[pos]; pos += 1
                key |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
                if shift > 63:
                    ok = False
                    break
            else:
                ok = False
            if not ok or key == 0:
                ok = False
                break
            fn, wt = key >> 3, key & 7
            if fn == 0:
                ok = False
                break
            if wt == 0:
                v = shift = 0
                while pos < n:
                    b = buf[pos]; pos += 1
                    v |= (b & 0x7F) << shift
                    if not (b & 0x80):
                        break
                    shift += 7
                    if shift > 63:
                        ok = False
                        break
                else:
                    ok = False
                if not ok:
                    break
                fields.setdefault(fn, v)
            elif wt == 2:
                ln = shift = 0
                while pos < n:
                    b = buf[pos]; pos += 1
                    ln |= (b & 0x7F) << shift
                    if not (b & 0x80):
                        break
                    shift += 7
                    if shift > 63:
                        ok = False
                        break
                else:
                    ok = False
                if not ok or pos + ln > n:
                    ok = False
                    break
                fields.setdefault(fn, buf[pos:pos + ln])
                pos += ln
            elif wt == 1:
                if pos + 8 > n:
                    ok = False
                    break
                pos += 8
            elif wt == 5:
                if pos + 4 > n:
                    ok = False
                    break
                pos += 4
            else:
                ok = False
                break
        if ok and pos == n and 8 in fields and isinstance(fields[8], bytes):
            try:
                jwt_tok = fields[8].decode("utf-8").strip()
                reg_str = fields.get(2, b"").decode("utf-8", errors="ignore").strip() if isinstance(fields.get(2), bytes) else ""
                url_str = fields.get(10, b"").decode("utf-8", errors="ignore").strip() if isinstance(fields.get(10), bytes) else ""
                acc_num = str(fields.get(1, "")) if isinstance(fields.get(1), int) else ""
                if len(jwt_tok) > 40 and "." in jwt_tok:
                    return {
                        "jwt_token": jwt_tok,
                        "region": reg_str,
                        "server_url": url_str,
                        "account_id": acc_num,
                    }
            except Exception:
                pass
    return None


def major_login(payload, sync_ts, prox=None):
    sess = _get_session()
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(sync_ts),
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
    }
    for attempt in range(3):
        use_prox = prox if (prox and attempt == 1) else None
        to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
        try:
            r = sess.post(f"https://{LOGIN_HOST}/MajorLogin", headers=headers, data=payload, timeout=to, proxies=use_prox)
            if r.status_code in (200, 201) and r.content:
                parsed = _parse_major_login_res(r.content)
                if parsed and parsed.get("jwt_token"):
                    return parsed
        except Exception:
            pass
    return None


def activate_get_login_data(payload, server_url, jwt_token, sync_ts, prox=None):
    if not (server_url and jwt_token):
        return False
    sess = _get_session()
    url = f"{server_url.rstrip('/')}/GetLoginData"
    host = url.split("://", 1)[-1].split("/", 1)[0] or LOGIN_HOST
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(sync_ts),
        "Authorization": f"Bearer {jwt_token}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": host,
    }
    for attempt in range(3):
        use_prox = prox if (prox and attempt == 1) else None
        to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
        try:
            r = sess.post(url, headers=headers, data=payload, timeout=to, proxies=use_prox)
            if r.status_code == 200 and r.content and len(r.content) > 20:
                return True
        except Exception:
            pass
    return False


# ==================== ACCOUNT STORAGE ====================
def _is_rare_account(acc: dict) -> bool:
    gid = str(acc.get("game_uid", ""))
    luid = str(acc.get("login_uid", ""))
    nick = str(acc.get("nickname", ""))
    for id_val in (gid, luid):
        if re.search(r"(\d)\1\1", id_val):
            return True
        if any(seq in id_val for seq in ("1234", "2345", "3456", "4567", "5678", "6789", "0000", "777", "999")):
            return True
    if any(g in nick for g in ("么", "ツ", "乂", "乡", "★", "✦", "❖")):
        return True
    return False


def _append_json_file(filepath: str, entry: dict):
    data = []
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                data = []
        except Exception:
            data = []
    data.append(entry)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_account(acc: dict, region: str):
    out_dir = _ensure_output_dir()
    reg_low = str(region or "bd").strip().lower()
    reg_txt = os.path.join(out_dir, f"account_{reg_low}.txt")
    reg_json = os.path.join(out_dir, f"account_{reg_low}.json")
    uid_pass_txt = os.path.join(out_dir, "account_uid_pass.txt")
    activated_json = os.path.join(out_dir, "account_activated.json")
    rare_json = os.path.join(out_dir, "account_rare.json")

    with _SAVE_LOCK:
        _append_json_file(reg_json, acc)
        with open(reg_txt, "a", encoding="utf-8") as f:
            f.write(
                f"Name: {acc['nickname']} | GameUID: {acc['game_uid']} | "
                f"UID: {acc['login_uid']} | Pass: {acc['password']} | "
                f"Server: {acc['server']} | Activated: {acc['activated']}\n"
            )
        with open(uid_pass_txt, "a", encoding="utf-8") as f:
            f.write(f"{acc['login_uid']}:{acc['password']}\n")
        if acc.get("activated") or acc.get("jwt_token"):
            _append_json_file(activated_json, acc)
        if _is_rare_account(acc):
            _append_json_file(rare_json, acc)


# ==================== PER-ACCOUNT WORKER ====================
def create_one(idx, total, custom_name, region, preferred_proxy=None):
    t0 = time.monotonic()
    deadline = t0 + MAX_TIMEOUT_SEC
    retry_num = 0

    while time.monotonic() < deadline and not _STOP_GLOBAL.is_set():
        retry_num += 1
        try:
            sync_ts, sync_time_str = get_server_time()
            use_pref = preferred_proxy if retry_num == 1 else None
            uid, password, prox, _ = guest_register(preferred_proxy=use_pref, deadline_ts=deadline)
            if not uid:
                time.sleep(0.1)
                continue

            token_data = guest_token(uid, password, prox)
            if not token_data:
                time.sleep(0.05)
                continue

            open_id = token_data["open_id"]
            access_token = token_data["access_token"]
            desired_name = generate_stylish_name(custom_name)
            account_id, final_name = major_register(open_id, access_token, desired_name, sync_ts, prox)
            if not account_id:
                time.sleep(0.05)
                continue

            choose_newbie_choice(access_token, sync_ts, prox)

            jwt_tok = ""
            srv_url = ""
            real_reg = region
            activated = False
            for act_try in range(3):
                login_payload = build_login_payload(access_token, open_id, sync_time_str, region)
                login_res = major_login(login_payload, sync_ts, prox if act_try == 1 else None)
                if login_res and login_res.get("jwt_token"):
                    jwt_tok = login_res["jwt_token"]
                    srv_url = login_res.get("server_url", "")
                    real_reg = login_res.get("region") or region
                    ping_heartbeat(jwt_tok, sync_ts, prox if act_try == 1 else None)
                    activated = activate_get_login_data(login_payload, srv_url, jwt_tok, sync_ts, prox if act_try == 1 else None)
                    if activated or jwt_tok:
                        break

            account = {
                "nickname": final_name,
                "game_uid": account_id,
                "login_uid": uid,
                "password": password,
                "server": real_reg,
                "activated": activated,
                "jwt_token": jwt_tok,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            save_account(account, region)
            dt = time.monotonic() - t0
            is_rare = _is_rare_account(account)
            print_account_card(idx, total, account, dt, retry_num, is_rare)
            return account
        except Exception:
            time.sleep(0.1)

    return None


# ==================== APP.PY COMPAT LAYER ====================
def _decode_varint(data: bytes, offset: int):
    val = shift = 0
    n = len(data)
    while offset < n:
        b = data[offset]
        offset += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            return val, offset
        shift += 7
        if shift > 63:
            return None, offset
    return None, offset


def _decode_protobuf_dict(data: bytes) -> dict:
    result = {}
    offset = 0
    n = len(data)
    while offset < n:
        tag, offset = _decode_varint(data, offset)
        if tag is None:
            break
        wire_type = tag & 0x07
        field_num = str(tag >> 3)
        if wire_type == 0:
            val, offset = _decode_varint(data, offset)
            if val is None:
                break
            result[field_num] = {"type": "int", "data": val}
        elif wire_type == 2:
            length, offset = _decode_varint(data, offset)
            if length is None or offset + length > n:
                break
            raw = data[offset:offset + length]
            offset += length
            try:
                result[field_num] = {"type": "str", "data": raw.decode("utf-8")}
            except Exception:
                result[field_num] = {"type": "bytes", "data": raw}
        elif wire_type == 1:
            offset += 8
        elif wire_type == 5:
            offset += 4
        else:
            break
    return result


def _parse_major_login_full(raw: bytes):
    if not raw or len(raw) < 20:
        return None
    offsets = [0, 64] + [o for o in range(1, min(128, len(raw))) if o != 64]
    for off in offsets:
        if off >= len(raw):
            continue
        fields = {}
        pos, n, buf, ok = 0, len(raw) - off, raw[off:], True
        while pos < n:
            key, pos = _decode_varint(buf, pos)
            if key is None or key == 0:
                ok = False
                break
            fn, wt = key >> 3, key & 7
            if wt == 0:
                v, pos = _decode_varint(buf, pos)
                if v is None:
                    ok = False
                    break
                fields.setdefault(fn, v)
            elif wt == 2:
                ln, pos = _decode_varint(buf, pos)
                if ln is None or pos + ln > n:
                    ok = False
                    break
                fields.setdefault(fn, buf[pos:pos + ln])
                pos += ln
            elif wt == 1:
                pos += 8
            elif wt == 5:
                pos += 4
            else:
                ok = False
                break
        if ok and pos == n and isinstance(fields.get(8), bytes):
            try:
                jwt_tok = fields[8].decode("utf-8").strip()
                if len(jwt_tok) > 40 and "." in jwt_tok:
                    reg_str = fields.get(2, b"").decode("utf-8", "ignore").strip() if isinstance(fields.get(2), bytes) else ""
                    url_str = fields.get(10, b"").decode("utf-8", "ignore").strip() if isinstance(fields.get(10), bytes) else ""
                    acc_num = fields.get(1)
                    srv_time = fields.get(21)
                    aes_ak = fields.get(22)
                    iv_i = fields.get(23)
                    return {
                        "jwt_token": jwt_tok,
                        "region": reg_str,
                        "server_url": url_str,
                        "account_id": str(acc_num) if acc_num is not None else "",
                        "server_time": srv_time,
                        "aes_ak": aes_ak if isinstance(aes_ak, (bytes, bytearray)) and len(aes_ak) == 16 else None,
                        "iv_i": iv_i if isinstance(iv_i, (bytes, bytearray)) and len(iv_i) == 16 else None,
                    }
            except Exception:
                pass
    return None


def major_login_full(payload, sync_ts, prox=None):
    sess = _get_session()
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(sync_ts),
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
    }
    for attempt in range(3):
        use_prox = prox if (prox and attempt == 1) else None
        to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
        try:
            r = sess.post(f"https://{LOGIN_HOST}/MajorLogin", headers=headers, data=payload, timeout=to, proxies=use_prox)
            if r.status_code in (200, 201) and r.content:
                parsed = _parse_major_login_full(r.content)
                if parsed and parsed.get("jwt_token"):
                    return parsed
        except Exception:
            pass
    return None


def get_login_data_full(payload, jwt_token, server_url, sync_ts, prox=None):
    if not (server_url and jwt_token):
        return None
    sess = _get_session()
    url = f"{server_url.rstrip('/')}/GetLoginData"
    host = url.split("://", 1)[-1].split("/", 1)[0] or LOGIN_HOST
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(sync_ts),
        "Authorization": f"Bearer {jwt_token}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": host,
    }
    for attempt in range(3):
        use_prox = prox if (prox and attempt == 1) else None
        to = PROXY_TIMEOUT if use_prox else DIRECT_TIMEOUT
        try:
            r = sess.post(url, headers=headers, data=payload, timeout=to, proxies=use_prox)
            if r.status_code == 200 and r.content and len(r.content) >= 50:
                for off in (0, 64, 48, 32, 16, 8, 4):
                    if off >= len(r.content):
                        continue
                    cand = _decode_protobuf_dict(r.content[off:])
                    if cand and ("6" in cand or "7" in cand):
                        return cand
        except Exception:
            pass
    return None


def build_login_and_data_payloads(
    access_token, open_id, platform, game_version,
    lang_code: str = "en", region: str = "BD",
    client_ip=None, device_id=None, device_profile=None,
):
    sync_ts, sync_time_str = get_server_time()
    reg = str(region or "BD").upper()
    major = _login_fields(str(access_token), str(open_id), sync_time_str, reg)
    if device_id:
        major[19] = device_id
    if client_ip:
        major[20] = client_ip
    if lang_code:
        major[21] = lang_code
    if game_version:
        major[7] = str(game_version)
    major[23] = str(platform)
    major[88] = int(platform) if str(platform).isdigit() else 4

    login = dict(major)
    login[99] = "0"
    login[103] = 1

    return _aes_encrypt(_proto(major)), _aes_encrypt(_proto(login))


class AccountGenerator:
    @classmethod
    def create_one(cls, region: str = "BD", prefix: str = "JXE",
                    custom_password=None, output_filename=None,
                    active_mode: bool = True):
        region = str(region or "BD").upper()
        deadline = time.monotonic() + MAX_TIMEOUT_SEC

        for _attempt in range(3):
            try:
                sync_ts, sync_time_str = get_server_time()
                uid, password, prox, _ = guest_register(deadline_ts=deadline)
                if not uid:
                    time.sleep(0.1)
                    continue
                if custom_password:
                    password = custom_password

                token_data = guest_token(uid, password, prox)
                if not token_data:
                    continue
                open_id = token_data["open_id"]
                access_token = token_data["access_token"]
                platform = 4

                nick = generate_stylish_name(prefix)
                account_id, final_name = major_register(open_id, access_token, nick, sync_ts, prox)
                if not account_id:
                    continue
                nick = final_name or nick

                jwt_token = server_url = None
                server_time = int(time.time())
                aes_ak = iv_i = None
                major_payload = login_payload = None
                for _login_try in range(3):
                    mp, lp = build_login_and_data_payloads(
                        access_token, open_id, platform, CLIENT_VERSION,
                        lang_code=LANG, region=region,
                    )
                    res = major_login_full(mp, sync_ts, prox if _login_try == 1 else None)
                    if res and res.get("jwt_token"):
                        jwt_token = res["jwt_token"]
                        server_url = res.get("server_url") or server_url
                        server_time = res.get("server_time") or server_time
                        aes_ak = res.get("aes_ak")
                        iv_i = res.get("iv_i")
                        major_payload, login_payload = mp, lp
                        break
                    time.sleep(0.05)

                if not jwt_token or not server_url:
                    continue
                if region == "IND" and ("client.ind.freefiremobile.com" in server_url or "ppmainecoonghj.com" in server_url):
                    server_url = "https://clientbp.freefireind.in"

                try:
                    choose_newbie_choice(access_token, sync_ts, prox)
                except Exception:
                    pass
                try:
                    ping_heartbeat(jwt_token, sync_ts, prox)
                except Exception:
                    pass

                level, exp = 1, 0
                func_addrs = "" if region == "IND" else "202.81.106.94:39699"
                info_addrs = "" if region == "IND" else "202.81.106.13:39801"

                if active_mode:
                    ld = None
                    try:
                        ld = get_login_data_full(login_payload, jwt_token, server_url, sync_ts, prox)
                    except Exception:
                        ld = None

                    def _gf(f, d=None):
                        v = (ld or {}).get(str(f), {}).get("data")
                        return v if v is not None else d

                    if ld:
                        level = int(_gf(6, 2) or 2)
                        exp = int(_gf(7, 48) or 48)
                        nick = _gf(4, nick) or nick
                        func_addrs = _gf(14, func_addrs) or func_addrs
                        info_addrs = _gf(32, info_addrs) or info_addrs
                    else:
                        level, exp = 2, 48

                    status = "ACTIVE"
                    activation = activated = True
                else:
                    level, exp = 1, 0
                    status = "NON-ACTIVE"
                    activation = activated = False

                record = {
                    "uid": str(uid),
                    "password": password,
                    "account_id": str(account_id or ""),
                    "name": nick,
                    "region": region,
                    "date_created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "jwt_token": jwt_token,
                    "server_url": server_url,
                    "functional_addrs": func_addrs,
                    "informational_addrs": info_addrs,
                    "access_token": access_token,
                    "server_time": int(server_time) if server_time else int(time.time()),
                    "aes_ak": aes_ak.hex() if isinstance(aes_ak, (bytes, bytearray)) else "",
                    "iv_i": iv_i.hex() if isinstance(iv_i, (bytes, bytearray)) else "",
                    "activation": activation,
                    "activated": activated,
                    "status": status,
                    "password_source": "custom" if custom_password else "generated",
                    "level": level,
                    "exp": exp,
                    "bio": None,
                    "bio_status": False,
                }

                if output_filename:
                    try:
                        _append_json_file(output_filename, record)
                    except Exception:
                        pass

                return record
            except Exception:
                time.sleep(0.1)

        return None

    @classmethod
    def generate_batch(cls, count: int = 4, region: str = "BD", prefix: str = "JXE",
                        active_mode: bool = True, callback=None):
        results = []
        cb_lock = threading.Lock()

        def _emit(msg):
            if callback:
                with cb_lock:
                    callback(msg)

        mode_label = "Active" if active_mode else "Non-Active"
        _emit(f"Initializing JXE {mode_label} Guest Generation ({count} accounts, Region: {region})...")

        def _worker(idx):
            _emit(f"[Account {idx}/{count}] Generating guest credentials ({prefix}_)...")
            acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode)
            if acc:
                _emit(f"[OK] [Account {idx}/{count}] Created: {acc.get('name')} | UID: {acc.get('uid')} | Status: {acc.get('status')}")
                return acc
            _emit(f"[WARN] [Account {idx}/{count}] Generation failed, retrying...")
            retry_acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode)
            if retry_acc:
                _emit(f"[OK] [Account {idx}/{count}] Created: {retry_acc.get('name')} | UID: {retry_acc.get('uid')}")
                return retry_acc
            return None

        max_workers = min(max(1, count), 8)
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(_worker, i) for i in range(1, count + 1)]
            for fut in concurrent.futures.as_completed(futures):
                try:
                    acc = fut.result()
                    if acc:
                        results.append(acc)
                except Exception:
                    pass

        _emit(f"Generated {len(results)}/{count} JXE accounts successfully.")
        return results


# ==================== MAIN ====================
def main():
    global _PASSWORD_PREFIX, MAX_WORKERS
    _ensure_output_dir()

    print()
    reg_in = _ask_styled("STEP 01", "Select Server Region", "BD  /  IND          default: BD", "BD").upper()
    region = "IND" if reg_in == "IND" else "BD"
    reg_low = region.lower()
    print()

    custom_name = _ask_styled("STEP 02", "Name Prefix", "leave empty for auto unique stylish", "")
    print()

    pw_hint = f"→ {{prefix}}_{_PASSWORD_BRAND}_<random>   |   empty → {_PASSWORD_BRAND}_<random>"
    password_prefix = _ask_styled("STEP 03", "Password Prefix", pw_hint, "")
    print()

    cnt_in = _ask_styled("STEP 04", "How Many Accounts?", "enter 0 for infinity loop   default: 1", "1")
    count = int(cnt_in) if cnt_in.isdigit() else 1
    infinity_mode = (count == 0)
    print()

    workers_in = _ask_styled("STEP 05", "Parallel Workers", f"higher = faster (more rate-limit risk)   default: {MAX_WORKERS}", str(MAX_WORKERS))
    try:
        wc = int(workers_in)
        MAX_WORKERS = max(1, min(500, wc))
    except Exception:
        pass
    print()

    _PASSWORD_PREFIX = password_prefix.strip()

    print_banner()

    t_start = time.monotonic()
    tp0 = time.monotonic()

    box_w = _term_width()
    b = C.ORG
    print(f"  {b}╭─[{C.BWHT} ⚡ PROXY ENGINE {C.R}{b}]" + f"{'─' * (box_w - 22)}" + f"─╮{C.R}")
    print(_box_row(f"  {C.BYEL}Scanning & TCP-sorting live proxies  {C.D}·{C.R}  {C.BWHT}300 thread pool{C.R}", b, box_w))
    print(_box_row(f"  {C.D2}timeout: 300s  ·  persistent auto-retry: active  ·  workers: {MAX_WORKERS}{C.R}", b, box_w))
    print(_box_bottom(b, box_w))
    print()

    live_count = _scrape_and_rank_proxies(max_raw_check=2000)
    _start_background_harvester()

    b = C.BGRN
    pw_preview = f"{_PASSWORD_PREFIX}_{_PASSWORD_BRAND}_<random>" if _PASSWORD_PREFIX else f"{_PASSWORD_BRAND}_<random>"
    print(f"  {b}╭─[{C.BWHT} ✔ SYSTEM READY {C.R}{b}]" + f"{'─' * (box_w - 22)}" + f"─╮{C.R}")
    print(_box_row(f"  {C.BGRN}✔{C.R}  {C.BWHT}{live_count}{C.R} {C.D2}live proxies loaded{C.R}  {C.D}·{C.R}  {C.BYEL}{time.monotonic() - tp0:.2f}s{C.R}", b, box_w))
    print(_box_row(f"  {C.BCYN}▸{C.R}  {C.D2}Target:{C.R} {C.BWHT}{'∞ INFINITY LOOP' if infinity_mode else f'{count} account(s)'}{C.R}   {C.D}·{C.R}   {C.D2}Region:{C.R} {C.BYEL}{region}{C.R}   {C.D}·{C.R}   {C.D2}Workers:{C.R} {C.BYEL}{MAX_WORKERS}{C.R}", b, box_w))
    print(_box_row(f"  {C.BCYN}▸{C.R}  {C.D2}Password:{C.R} {C.GLD}{pw_preview}{C.R}", b, box_w))
    print(_box_bottom(b, box_w))
    print()

    saved_proxies = list(_WORKING_POOL)
    created = 0
    _last_stats = [0]

    def _maybe_stats():
        now = time.monotonic()
        if now - _last_stats[0] > 5 or created == 1:
            _print_stats_line(created, t_start, len(_WORKING_POOL) + len(_FAST_POOL))
            _last_stats[0] = now

    try:
        if infinity_mode:
            idx = 1
            with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
                pending = {}
                while not _STOP_GLOBAL.is_set():
                    while len(pending) < MAX_WORKERS and not _STOP_GLOBAL.is_set():
                        pref = saved_proxies[(idx - 1) % len(saved_proxies)] if saved_proxies else None
                        fut = ex.submit(create_one, idx, "∞", custom_name, region, pref)
                        pending[fut] = idx
                        idx += 1
                    done, _ = concurrent.futures.wait(pending, return_when=concurrent.futures.FIRST_COMPLETED)
                    for fut in done:
                        pending.pop(fut, None)
                        try:
                            if fut.result():
                                created += 1
                                _maybe_stats()
                        except Exception:
                            pass
                    saved_proxies = list(_WORKING_POOL)
        else:
            workers = min(MAX_WORKERS, count)
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
                futures = []
                for i in range(1, count + 1):
                    pref = saved_proxies[(i - 1) % len(saved_proxies)] if saved_proxies else None
                    futures.append(ex.submit(create_one, i, count, custom_name, region, pref))
                for fut in concurrent.futures.as_completed(futures):
                    try:
                        if fut.result():
                            created += 1
                            _maybe_stats()
                    except Exception:
                        pass
    except KeyboardInterrupt:
        _STOP_GLOBAL.set()
        with _PRINT_LOCK:
            print(f"\n  {C.BYEL}[!] Stopped by user.{C.R}")

    total_sec = time.monotonic() - t_start
    target_lbl = "∞" if infinity_mode else str(count)

    box_w = _term_width()
    b = C.BGRN
    print()
    print(f"  {b}╭─[{C.BWHT} ◆ SESSION COMPLETE {C.R}{b}]" + f"{'─' * (box_w - 26)}" + f"─╮{C.R}")
    print(_box_row(f"  {C.BGRN}✔{C.R}  {C.D2}Created:{C.R} {C.BWHT}{created}{C.R}{C.D}/{C.R}{target_lbl}  {C.D}·{C.R}  {C.D2}Time:{C.R} {C.BYEL}{total_sec:.1f}s{C.R}  {C.D}·{C.R}  {C.D2}Rate:{C.R} {C.BYEL}{(created / max(1, total_sec) * 60):.2f}/min{C.R}", b, box_w))
    print(_box_sep(b, box_w, "SAVED FILES"))
    print(_box_row(f"  {C.MINT}▸{C.R} {C.WHT}{OUTPUT_FOLDER}/account_{reg_low}.txt{C.R}", b, box_w))
    print(_box_row(f"  {C.MINT}▸{C.R} {C.WHT}{OUTPUT_FOLDER}/account_{reg_low}.json{C.R}", b, box_w))
    print(_box_row(f"  {C.MINT}▸{C.R} {C.WHT}{OUTPUT_FOLDER}/account_uid_pass.txt{C.R}  {C.D2}(uid:pass){C.R}", b, box_w))
    print(_box_row(f"  {C.MINT}▸{C.R} {C.WHT}{OUTPUT_FOLDER}/account_activated.json{C.R}  {C.D}+{C.R}  {C.WHT}account_rare.json{C.R}", b, box_w))
    print(_box_bottom(b, box_w))
    print()


if __name__ == "__main__":
    main()