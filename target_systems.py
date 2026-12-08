"""Infer target runtime systems from catalog evidence.

Badges mark where a project currently claims it can run after a remake, port or
recompile — not the original host console. Only named systems with evidence are
kept; missing names stay unbadged.
"""

from __future__ import annotations

import re
from typing import Iterable

SYS_ORDER = ("windows", "linux", "macos", "android", "ios", "web", "ps5")

LOGOS = {
    "windows": {
        "file": "windows.svg",
        "width": 32,
        "height": 32,
        "alt": {
            "en": "Windows",
            "zh-CN": "Windows",
            "zh-TW": "Windows",
            "ja": "Windows",
            "ko": "Windows",
        },
    },
    "linux": {
        "file": "linux.svg",
        "width": 32,
        "height": 32,
        "alt": {
            "en": "Linux",
            "zh-CN": "Linux",
            "zh-TW": "Linux",
            "ja": "Linux",
            "ko": "Linux",
        },
    },
    "macos": {
        "file": "macos.svg",
        "width": 28,
        "height": 32,
        "alt": {
            "en": "macOS",
            "zh-CN": "macOS",
            "zh-TW": "macOS",
            "ja": "macOS",
            "ko": "macOS",
        },
    },
    "android": {
        "file": "android.svg",
        "width": 32,
        "height": 32,
        "alt": {
            "en": "Android",
            "zh-CN": "Android",
            "zh-TW": "Android",
            "ja": "Android",
            "ko": "Android",
        },
    },
    "ios": {
        "file": "ios.svg",
        "width": 56,
        "height": 32,
        "alt": {
            "en": "iOS",
            "zh-CN": "iOS",
            "zh-TW": "iOS",
            "ja": "iOS",
            "ko": "iOS",
        },
    },
    "web": {
        "file": "web.svg",
        "width": 32,
        "height": 32,
        "alt": {
            "en": "Web / HTML5",
            "zh-CN": "Web / HTML5",
            "zh-TW": "Web / HTML5",
            "ja": "Web / HTML5",
            "ko": "Web / HTML5",
        },
    },
    "ps5": {
        "file": "ps5.svg",
        "width": 40,
        "height": 32,
        "alt": {
            "en": "PlayStation 5",
            "zh-CN": "PlayStation 5",
            "zh-TW": "PlayStation 5",
            "ja": "PlayStation 5",
            "ko": "PlayStation 5",
        },
    },
}

TOOL_SECTIONS = {"tooling", "security", "protocol", "firmware"}
PLAYABLE_SECTIONS = {"app"}

ASPIRATIONAL = re.compile(
    r"\baiming\b|\baims?\s+(?:to|for)\b|\bgoal\s+is\b|"
    r"\btoward(?:s)?\s+a\s+(?:true\s+)?native\b|\bpotential\s+native\b|"
    r"\bnot\s+a\s+playable\b|\bdoes\s+not\s+boot\b|"
    r"\bsource\s+\+\s+verification\s+only\b|\bverification\s+only\b|"
    r"\bearly\s+stage\s+\(does\s+not\s+boot",
    re.I,
)

CURATED_LIST = re.compile(
    r"curated list|resources and tools across|across windows,\s*linux|"
    r"across major platforms",
    re.I,
)

# Tool or analysis subject, not the project's own runtime.
ANDROID_SUBJECT = re.compile(
    r"(?:decompiler|decompile|unpack|rebuild|inspect|analyze|analysis|"
    r"reverse-engineering|skill|playbooks?|toolkit|workbench)\b.{0,50}\bandroid\b|"
    r"\bandroid\s+(?:apk|dex|xapk|jar|aar|static-analysis|reverse)|"
    r"\bandroid\s+apks?\b|"
    r"authorized\s+android\s+and\s+ios|"
    r"classic\s+android\s+angry\s+birds|"
    r"reconstruction of the(?: old)? android|"
    r"android geometry dash",
    re.I,
)

IOS_SOURCE = re.compile(
    r"apple\s+arcade.{0,80}\bios\b|\bios\s+arm64\b|"
    r"authorized\s+android\s+and\s+ios",
    re.I,
)

WINDOWS_SOURCE = re.compile(
    r"(?:x86\s+)?windows games into|windows x64 unreal|"
    r"old 32-bit x86 windows|32-bit x86 windows games",
    re.I,
)

WEB_SUBJECT = re.compile(
    r"\bwasm\s+investigations\b|javascript.{0,40}\bwasm\b|"
    r"electron apps,\s*js,\s*wasm|webassembly toolkit|"
    r"browser-forensics|browser inspection|browser interaction|"
    r"browser actions|browser-based crawler|"
    r"turns windows x64.{0,40}webassembly|"
    r"turns .{0,60}into webassembly",
    re.I,
)

PRODUCES_PORTS = re.compile(
    r"tool that turns|recompiler that turns|recompilation kit that turns|"
    r"turns (?:a |the )?(?:ps2 |dumped |console |sega |32-bit ).{0,80}into native|"
    r"translates them into native pc|"
    r"recompile xbox 360 games to pc|"
    r"rebuilds it as modern native code that runs on",
    re.I,
)

PC_AS_WINDOWS = re.compile(
    r"\bnative pc\b|\bpc program\b|\bpc port\b|\bpc native\b|"
    r"\bpc recompilation\b|\bpc remake\b|\bpc version\b|"
    r"\bon(?: your)? pc\b|\bfor pc\b|\bto pc\b|\binto a native pc\b|"
    r"\bnatively on(?: your)? pc\b|\bpc, mac\b|\bpc, linux\b|\bpc/linux\b|"
    r"\bpc and android\b|\bpc and browser\b|\bandroid or pc\b|"
    r"\bpc, linux, android\b|\bpc,\s*mac,\s*linux\b",
    re.I,
)

PC98_SOURCE = re.compile(r"\bpc-98\b|\bpc engine\b|\bpc-fx\b", re.I)

WIN32_COMPAT_LAYER = re.compile(
    r"win32/direct3d|win32 host layer|compatibility layer for its origin",
    re.I,
)

BROWSER_RUNTIME = re.compile(
    r"\bin(?: the)? browser\b|\bbrowser port\b|\bbrowser game\b|"
    r"\bbrowser re-?creation\b|\bon the web\b|\bthe web\b|"
    r"\bweb-based\b|\bmodern browsers\b|\bwebassembly reimplementation\b|"
    r"\bpc and browser\b|\bbrowser and desktop\b|\bto the browser\b|"
    r"\binto(?: pure)? c and webassembly\b|\bas native windows or webassembly\b|"
    r"\bbuilds as native windows or webassembly\b",
    re.I,
)

PS5_RUNTIME = re.compile(
    r"on a?(?: jailbroken)? playstation 5|native playstation 5|"
    r"to native playstation 5|on playstation 5|"
    r"jailbroken playstation 5",
    re.I,
)

TOOL_WINDOWS = re.compile(
    r"windows desktop(?: app| program)?|from a windows desktop|"
    r"free windows program|windows program that",
    re.I,
)

TOOL_LINUX = re.compile(r"\bon linux\b|\bfor linux without\b", re.I)

TOOL_MAC = re.compile(r"\bfrom mac\b|\bon mac\b|\bfor mac\b", re.I)

TOOL_WEB = re.compile(r"\bin the browser\b|\bdecompile together in the browser\b", re.I)


def catalog_text(entry, descriptions) -> str:
    desc = descriptions.get(entry[2], {})
    return f"{entry[5]} {desc.get('en', '')}"


def row_kind(entry, text: str) -> str:
    section, sub = entry[0], entry[1]
    if sub == "remake" or section in PLAYABLE_SECTIONS:
        return "playable"
    if section == "official" and re.search(r"\b(?:android )?app\b", text, re.I):
        return "playable"
    if sub == "decomp":
        if ASPIRATIONAL.search(text):
            return "research"
        if re.search(
            r"recompil|native (?:windows|linux|macos|android|pc)|natively on|"
            r"webassembly reimplementation|builds as native",
            text,
            re.I,
        ):
            return "playable"
        return "research"
    if sub == "tools" or section in TOOL_SECTIONS:
        return "tool"
    return "research"


def _ordered(hits: Iterable[str]) -> list[str]:
    seen = set()
    out = []
    for key in SYS_ORDER:
        if key in hits and key not in seen:
            out.append(key)
            seen.add(key)
    return out


def extract_playable(text: str) -> list[str]:
    hits: set[str] = set()
    if CURATED_LIST.search(text) or ASPIRATIONAL.search(text):
        return []

    if re.search(r"\bwindows\b|\bwin32\b|\bwin64\b", text, re.I):
        if not WINDOWS_SOURCE.search(text) or re.search(
            r"native windows|on windows|for windows|windows/linux|windows, linux|"
            r"windows and linux|windows, macos|windows desktop",
            text,
            re.I,
        ):
            if not (WIN32_COMPAT_LAYER.search(text) and re.search(r"native android", text, re.I) and not re.search(r"\bwindows\b", text, re.I)):
                hits.add("windows")
    if "windows" not in hits and PC_AS_WINDOWS.search(text) and not PC98_SOURCE.search(text):
        hits.add("windows")

    if re.search(r"\blinux\b|\bsteam\s*deck\b", text, re.I):
        hits.add("linux")

    if re.search(
        r"\bmacos\b|\bmac os\b|\bos x\b|\bapple silicon\b|\bmacs\b|"
        r"\bon mac\b|\bfor mac\b|\bpc, mac\b|\bmac, linux\b|\bmac, android\b|"
        r"\bfrom mac\b",
        text,
        re.I,
    ):
        hits.add("macos")

    if re.search(r"\bandroid\b", text, re.I):
        if not ANDROID_SUBJECT.search(text) or re.search(
            r"native android|natively on android|for android|windows/linux/android|"
            r"linux, android|and android|android arm64|on android phones|"
            r"android \(arm64\)|android alpha",
            text,
            re.I,
        ):
            if not re.search(r"classic android angry birds", text, re.I):
                hits.add("android")

    if re.search(r"\bios\b|\biphone\b", text, re.I) and not IOS_SOURCE.search(text):
        hits.add("ios")

    if BROWSER_RUNTIME.search(text) and not WEB_SUBJECT.search(text):
        hits.add("web")

    if PS5_RUNTIME.search(text):
        hits.add("ps5")

    return _ordered(hits)


def extract_tool(text: str) -> list[str]:
    if CURATED_LIST.search(text) or PRODUCES_PORTS.search(text):
        return []
    hits: set[str] = set()
    if TOOL_WINDOWS.search(text):
        hits.add("windows")
    if TOOL_LINUX.search(text):
        hits.add("linux")
    if TOOL_MAC.search(text) or re.search(r"\bfrom mac, android or iphone\b", text, re.I):
        hits.add("macos")
    if re.search(r"\bfrom mac, android or iphone\b|\bon the phone\b", text, re.I):
        if re.search(r"\bandroid\b", text, re.I) and not ANDROID_SUBJECT.search(text):
            hits.add("android")
        if re.search(r"\biphone\b|\bios\b", text, re.I) and not IOS_SOURCE.search(text):
            hits.add("ios")
    if TOOL_WEB.search(text) and not WEB_SUBJECT.search(text):
        hits.add("web")
    return _ordered(hits)


README_HEADING = re.compile(
    r"^#{1,6}\s*(?:(?:\d+[.\d]*\)\s*)?(?:supported platforms|platform-specific[^\n]*)|"
    r"windows|linux|macos|mac\s*os|android|ios|"
    r"in the browser|browser)\b",
    re.I | re.M,
)

README_SUPPORT_SPAN = re.compile(
    r"(?:runs? natively on|runs? on|running on|play(?:s)? on|"
    r"packages are available for|"
    r"linux and windows downloads|"
    r"natively on|"
    r"cross-platform without emulation|"
    r"modern operating systems)\s*([^\n.]{0,240})",
    re.I,
)

README_SUPPORT_BLOCK = re.compile(
    r"(?:currently |official(?:ly)? )?supported platforms(?: at this time)? are:\s*((?:\n[^\n]*){1,12})",
    re.I,
)

README_TABLE_PLATFORM = re.compile(
    r"^\|\s*\**\s*(windows|linux|macos|mac\s*os|android|ios)\b",
    re.I | re.M,
)

README_PAREN_LIST = re.compile(
    r"\((?:windows|linux|macos|mac)(?:\s*/\s*|\s*,\s*|\s+and\s+|\s*&\s+)[^)]{0,80}\)",
    re.I,
)

README_REQUIREMENTS = re.compile(
    r"requirements?:\s*((?:windows|linux|macos|mac\s*os)[^\n]{0,120})",
    re.I,
)

README_BULLET_OS = re.compile(
    r"^[-*]\s*(?:linux|windows|macos|mac\s*os|android|ios)\b[^\n]{0,160}",
    re.I | re.M,
)


def _names_in(blob: str) -> set[str]:
    hits: set[str] = set()
    if re.search(r"\bwindows\b|\bwin32\b|\bwin64\b", blob, re.I):
        hits.add("windows")
    if re.search(r"\blinux\b|\bsteam\s*deck\b", blob, re.I):
        hits.add("linux")
    if re.search(r"\bmacos\b|\bmac\s*os\b|\bos x\b", blob, re.I):
        hits.add("macos")
    if re.search(r"\bandroid\b", blob, re.I):
        hits.add("android")
    if re.search(r"\bios\b|\biphone\b", blob, re.I):
        hits.add("ios")
    if re.search(r"\bbrowser\b|\bwebgpu\b", blob, re.I) and not WEB_SUBJECT.search(blob):
        hits.add("web")
    if PS5_RUNTIME.search(blob):
        hits.add("ps5")
    return hits


def extract_readme_support(text: str) -> list[str]:
    """Conservative extra pass over a project README / release notes."""
    if not text:
        return []
    head = text[:16000]
    hits: set[str] = set()
    for match in README_HEADING.finditer(head):
        title = match.group(0).lower()
        if "windows" in title:
            hits.add("windows")
        elif re.search(r"\blinux\b", title):
            hits.add("linux")
        elif "macos" in title or "mac os" in title:
            hits.add("macos")
        elif "android" in title:
            hits.add("android")
        elif re.search(r"\bios\b", title):
            hits.add("ios")
        elif "browser" in title:
            hits.add("web")
    for match in README_SUPPORT_SPAN.finditer(head):
        hits.update(_names_in(match.group(0) + " " + match.group(1)))
    for match in README_SUPPORT_BLOCK.finditer(head):
        hits.update(_names_in(match.group(0) + " " + match.group(1)))
    for match in README_PAREN_LIST.finditer(head):
        blob = match.group(0)
        hits.update(_names_in(blob))
        if re.search(r"(?<![a-z])mac(?![a-z])", blob, re.I):
            hits.add("macos")
    for match in README_BULLET_OS.finditer(head):
        hits.update(_names_in(match.group(0)))
    for match in README_TABLE_PLATFORM.finditer(head):
        hits.update(_names_in(match.group(1)))
    for match in README_REQUIREMENTS.finditer(head):
        hits.update(_names_in(match.group(0) + " " + match.group(1)))
    if re.search(
        r"(?:play|plays|runs?|running|game|build|port)\s+in the browser|"
        r"webgpu browser|browser build|for the browser",
        head,
        re.I,
    ):
        hits.add("web")
    return _ordered(hits)


def infer_entry(entry, descriptions, extra_text: str = "") -> dict:
    text = catalog_text(entry, descriptions)
    kind = row_kind(entry, text)
    if kind == "playable":
        systems = extract_playable(text)
        source = "catalog"
        evidence = "Catalog note and English description name these runtimes."
        if extra_text:
            extra = extract_readme_support(extra_text)
            if extra:
                merged = _ordered(list(systems) + extra)
                if merged != systems:
                    systems = merged
                    source = "catalog+readme"
                    evidence = "Catalog text plus the project's README/support list."
                else:
                    systems = merged
    elif kind == "tool":
        systems = extract_tool(text)
        source = "catalog"
        evidence = "Catalog text names the tool's own runtime, not an analysis subject."
        if not systems and extra_text:
            # Tools: only accept explicit "this application runs on".
            extra = extract_tool(extra_text[:8000])
            if extra:
                systems = extra
                source = "readme"
                evidence = "Project README names the tool's own runtime."
    else:
        systems = []
        source = "catalog"
        evidence = "Research/decomp/source-only row, or no named runtime."

    if not systems:
        evidence = (
            "No named target runtime in the catalog note, English description"
            + (", or fetched project README" if extra_text else "")
            + "."
        )
        if kind == "research" and ASPIRATIONAL.search(text):
            evidence = "Aspirational or source-only; not a current runnable target."
        elif kind == "tool" and not systems:
            evidence = "Tool/analysis row with no explicit host runtime."
    return {
        "systems": systems,
        "kind": kind,
        "source": source,
        "evidence": evidence,
    }
