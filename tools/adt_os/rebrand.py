#!/usr/bin/env python3
"""Rename the product shown to people from "Javis OS" / "Javis" to "ADT-OS", and swap the original mascot star.

    python tools/adt_os/rebrand.py            # list what would change, write nothing
    python tools/adt_os/rebrand.py --write    # change the files of this checkout

ADT-OS is built from Javis OS (MIT, see LICENSE). Run it again after pulling a newer Javis OS release.
Pictures (logo, icons) are drawn by brand_assets.py. Texts change only in what the Docker image shows: dashboard/, server/, system/, .claude/skills/ (and tests/, so they follow).
These stay as they are on purpose:
  - technical names: JAVIS_* settings, javis_* tools, X-Javis-* headers, window.Javis* objects, .javis folders;
  - the `Javis/` folder inside a brain, so existing brains still open;
  - services of the Javis OS author: javisos.com, the "Javis OS" GitHub App, the author name on packs that author sells or publishes;
  - LICENSE, third_party/ and the changelogs.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ONLY = ("dashboard/", "server/", "system/", ".claude/skills/", "tests/")
SKIP_PREFIX = ("README.md", "server/improvement_harness2_compose.py", "third_party/", "tools/myorion/", "changelog.d/", ".github/", "dashboard/vendor/", "docs/superpowers/",
               "docs/myorion/", "server/brand.py", "ANNOUNCEMENTS.json", "HANDOFF.md",
               # what speech recognition hears: people still say "Javis" until they pick another assistant name
               "server/stt_gate.py",
               # checked byte for byte by the app itself or by its qualification records
               "server/claude_sdk_engine.py", "server/improvement_generation_protocol.py",
               "server/claude_app_name.py",   # it looks for the old name
               "server/improvement_trial_dashboard.py",
               # tests that read files outside ONLY, or speak the name
               *(f"tests/python/test_{t}.py" for t in ("desktop_installer", "image_tools",
                                                       "dictation_mixed_speech", "dictation_speed", "dien_giai_thuat_ngu",
                                                       "bot_sessions_in_agent_history")))
# only the edits in BARE and ALSO: the first hears "Javis", the second reads files outside ONLY
ONLY_LISTED = ("server/nghe_sua.py", "tests/python/test_engine_ngang_quyen.py")
SKIP_NAME = ("LICENSE", "CHANGELOG.md", "CHANGELOG.en.md", "_ten_nghe_sua.py",
             # tests that use the old name on purpose
             *(f"test_{t}.py" for t in ("nghe_sua", "phien_am", "stt_route", "transcript_fix", "transcript_rewrite",
                                        "voice_ear_select", "voice_ten_javis", "voice_transcript_integrity",
                                        "voice_turn_integrity", "voice_live_followup", "hidden_unicode",
                                        "resonance_mvp_core", "remote_tunnel", "javis_core", "tai_lieu_song_ngu")),
             # these speak to the assistant by its spoken name, "Javis"
             "test_voice_attention.js", "test_voice_capture_lifecycle.js", "test_voice_ear_upload.js",
             "test_voice_turn.js", "test_composer_dictate.js", "test_dictate_background.js",
             "known_failures.json")
TEXT = {".py", ".js", ".mjs", ".cjs", ".html", ".css", ".json", ".md", ".txt", ".ps1", ".bat", ".vbs", ".sh", ".iss", ".yml",
        ".yaml", ".command", ".plist", ".service", ".toml", ".svg", ".example", ""}
# i18n lines that name the author's GitHub App, which GitHub itself shows as "Javis OS".
# Lines that credit the original program or its author keep its name, and so does the Windows start-up entry, which
# packaging/ (left alone) removes by that name.
KEEP_LINE = re.compile(r"_AUTOSTART_NAME = |Nguy[eễ]n Minh Qu[yý]|Javis OS author|built from Javis OS")
KEEP_APP_NAME = re.compile(r'^\s*"gh\.(signin_how|pick_repos_how)"')

RULES = [
    (re.compile(r"JAVIS <i>OS</i>"), "ADT-OS"),
    (re.compile(r"JavisOS(?!\w|\.com)"), "ADT-OS"),
    (re.compile(r"(?:JAVIS OS|Javis OS)(?!\w|\.(?:app|bat|command|exe|lnk))"), "ADT-OS"),
    # The product name in prose. Not a path (Javis/...), a header (X-Javis-...), a bare "Javis" literal (those are
    # folder names), or one of the author's services.
    (re.compile(r"""(?<![\w/\\.-])(?<!["'`])Javis(?![\w/\\-])(?! (?:Store|Business|Foundation)\b)"""), "ADT-OS"),
    (re.compile(r"""(?<=["'`])Javis(?![\w/\\"'`-])(?! (?:Store|Business|Foundation)\b)"""), "ADT-OS"),
    (re.compile(r"(?<=\\n)Javis(?![\w/\\\"'`-])(?! (?:Store|Business|Foundation)\b)"), "ADT-OS"),   # after a \\n in a literal
    (re.compile(r"(?<![\w/\\.-])JAVIS(?![\w/\\-])(?!\[| ?\[_)(?!\\s)"), "ADT-OS"),
]

# Interface texts are pure display: every "Javis" goes, the store label too. Only folder paths and "Javis Business"
# (a paid product people buy from its author) keep the name.
I18N_RULE = re.compile(r"(?<![\w/\\.-])Javis(?: OS)?(?![\w/\\])(?! Business\b)|(?<=\\n)Javis(?: OS)?(?![\w/\\])")


# "Javis Business" and folder names inside the interface texts.
I18N_ALSO = [("Mua Javis Business", "Mua gói Business"), ("Buy Javis Business", "Buy the Business pack"),
             ("Xem Javis Business", "Xem gói Business"), ("See Javis Business", "See the Business pack"),
             ("Javis Business đã", "Gói Business đã"), ("Javis Business is", "The Business pack is"),
             ('"lock.pill_business": "Javis Business"', '"lock.pill_business": "Business"'),
             ("javis.tencuaban.com", "adt.tencuaban.com"), ("javis.yourdomain.com", "adt.yourdomain.com"),
             ("ban/javis-brain-backup", "ban/adt-brain-backup"), ("account/javis-brain-backup", "account/adt-brain-backup"),
             ("cài app Javis OS vào", "cài ứng dụng GitHub đó vào"), ("install the Javis OS app on", "install that GitHub app on")]


def convert(text: str, keep_app: bool = False) -> str:
    if keep_app:
        for old, new in I18N_ALSO:
            text = text.replace(old, new)
    out = []
    for line in text.splitlines(keepends=True):
        if keep_app and KEEP_APP_NAME.match(line):
            line = re.sub(r"Javis(?! OS)\b", "ADT-OS", line)
        elif not KEEP_LINE.search(line):
            if keep_app:
                line = I18N_RULE.sub("ADT-OS", line)
            for rx, new in RULES:
                line = rx.sub(new, line)
        out.append(line)
    return "".join(out)


# A bare "Javis" is usually a folder name, so the ones shown to people are listed one by one.
BARE = {
    "dashboard/view-as.js": ['"Javis") + "'],
    "dashboard/set-password.js": ['text: "Javis"'],
    "dashboard/pet-menu.js": ['"Javis Store"'],
    "dashboard/index.html": ['alt="Javis"', 'value="Javis"'],
    "dashboard/pet.js": ['aria-label="Javis"'],
    "dashboard/chat-lenh.js": ['sess.title || "Javis"', ': "Javis")'],
    "dashboard/setup.js": ['|| "Javis"', '?? "Javis"'],
    "dashboard/sw.js": ['d.title || "Javis"'],
    "dashboard/chat-pins.js": ['return n || "Javis"'],
    "dashboard/manifest.json": ['"short_name": "Javis"'],
    "dashboard/console.js": ["Javis Store"],
    "dashboard/workspace.js": ["Javis Store"],
    "dashboard/console-apps.js": ["Javis Store"],
    "system/plugins/javis-improve/plugin.py": ["Javis's code"],
    "server/main.py": ['nhan_javis="Javis"', 'title, body = "Javis"', 'if title else "Javis"', '"Javis", localefmt.chu('],
    "server/agent_notices.py": ['or "Javis"'],
    "server/conversations.py": ['sender_name="Javis"'],
    "server/share_render.py": ['nhan_javis: str = "Javis"'],
    "server/pack_updates.py": ['label="Javis Store"'],
    "server/totp.py": ['or "Javis"'],
    "server/voice_brain.py": ['ai = "Javis"'],
    "server/voice_persona.py": ["'Javis'"],
    "tests/python/test_engine_ngang_quyen.py": ["MCP Javis"],
    "tests/python/test_goi_chay_ma.py": ['"Javis Store"', "'Javis Store'"],
    # assertions that read the interface texts
    "tests/js/test_inbox_row_menu.js": ["/Javis/.test(VI"],
    "tests/js/test_login_vault_ui.js": ["cho Javis/"],
    "tests/js/test_models_order.js": ["dùng Javis/"],
    "tests/js/test_tab_model_local.js": ["/Javis chưa"],
    "tests/js/test_tasks_stats_0428.js": ["/Javis Core/"],
    "server/compaction.py": ['else "Javis"'],
}


# The call by voice keeps "Javis" and also answers to the new name, as speech recognition writes it.
ALSO = {
    "dashboard/voice-attention.js": [("(?:javis|jarvis)(?=", r"(?:javis|jarvis|adt(?:[\s-]*os)?)(?=")],
    "dashboard/voice-turn.js": [
        ('"javis", "ơi", "nghen"', '"javis", "adt os", "adt", "ơi", "nghen"'),
        ('var LEAD = [', 'var LEAD = ["adt os ơi", "adt ơi", "ê adt os", "này adt os", "hey adt os", "adt os", "adt", '),
        ("/^(javis|jarvis)( ơi)?$/", "/^(javis|jarvis|adt( os)?)( ơi)?$/")],
    # sentences the server recognises: the name in them is now also the new one
    **{f: [(old, old.replace("javis", "javis|adt[- ]?os")) for old in olds] for f, olds in {
        "server/lexicon/vi.py": ["minh|javis)", "toi|javis)"],
        "server/context_compiler.py": ["minh|javis)"],
        "server/engine.py": ["(?:javis|em|"],
        "server/fast_path_runtime.py": ["minh|javis|a|"],
        "server/notice_text.py": ["tớ|javis)"],
        "server/voice_live.py": ["bạn|javis)"]}.items()},
    "server/lexicon/en.py": [(r"\bjavis\s+", r"\b(?:javis|adt[- ]?os)\s+")],
    # the plan its author sells under the name "Javis Business" is called by what it is; who sells it stays on its card
    "server/locked_slots.py": [
        ("Javis Business đã ra mắt", "Gói Business đã ra mắt"), ("Javis Business is out", "The Business pack is out"),
        ("có trong Javis Business. Bấm", "có trong gói Business. Bấm"), ("now in Javis Business. Press", "now in the Business pack. Press"),
        ('label="Javis Business"', 'label="Business"')],
    "server/paid_packs.py": [('{"vi": "Javis Business", "en": "Javis Business"}', '{"vi": "Gói Business", "en": "Business pack"}')],
    "dashboard/packs.js": [(': "Javis Business"', ': "Business"')],
    "server/routes/packs.py": [
        ('"author": {"name": "Javis"},\n                "category": nhom', '"author": {"name": "ADT-OS"},\n                "category": nhom'),
        ("Javis Store", "ADT-OS Store")],
    **{f: [("Javis Store", "ADT-OS Store")] for f in ("server/packs_fetch.py", "server/plugin_install.py",
                                                      "server/pack_updates.py", "server/voice_brain.py")},
    "server/main.py": [("Trạng thái Javis", "Trạng thái ADT"), ('"# Javis\\n', '"# ADT\\n')],
    "server/brain_seed_i18n.py": [('"# Javis\\n', '"# ADT\\n')],
    "server/chat_bridge.py": [('xem kết quả Javis\\"', 'xem kết quả ADT\\"'), ("            \"Javis', 'ADT-OS xong", "            \"ADT', 'ADT-OS xong"),
                              ("            \"Javis', 'Javis xong", "            \"ADT', 'ADT-OS xong")],
    # claude_sdk_engine.py stays byte for byte, so the name in its messages is changed as they are worded
    "server/claude_exit_reason.py": [
        ("    cls = eng.ClaudeSDK\n", "    import claude_app_name\n    claude_app_name.install()\n    cls = eng.ClaudeSDK\n")],
    # the folder is still called Javis on disk (the app looks it up by that name); lists and the brain map say ADT
    "dashboard/app.js": [("escapeHtml(c.name.toUpperCase())", 'escapeHtml(c.name === "Javis" ? "ADT" : c.name.toUpperCase())'),
                         ('spotlight_cluster", { ten: c.name }', 'spotlight_cluster", { ten: c.name === "Javis" ? "ADT" : c.name }')],
    "dashboard/agent-avatar.js": [
        ("    const o = opts || {};\n    const svg = svgOf(a, o);",
         '    // The app\'s own assistant wears the brand logo until a picture or a shape is chosen for it.\n'
         '    if (agent && agent.slug === "javis-core" && a.shape === "cloud" && /^(rose|cocoa)$/.test(a.palette) && !a.eye) {   // cloud, rose: its automatic look\n'
         '      return \'<span class="agent-avatar has-img" data-state="\' + esc(state) + \'" style="--avatar-size:\' + Number(size) + \'px">\' +\n'
         '        \'<img src="/brand-logo" alt="" decoding="async" draggable="false"></span>\';\n'
         '    }\n'
         "    const o = opts || {};\n    const svg = svgOf(a, o);")],
    "dashboard/console.js": [
        ('  const esc = (s) => (s || "").toString()', '  const folderLabel = (name) => (name === "Javis" ? "ADT" : name);   // shown name only, paths keep the real one\n'
         '  const esc = (s) => (s || "").toString()'),
        ('<span class="vt-name">${esc(it.name)}', '<span class="vt-name">${esc(isDir ? folderLabel(it.name) : it.name)}'),
        ('<span class="fm-name">${esc(it.name)}', '<span class="fm-name">${esc(it.type === "dir" ? folderLabel(it.name) : it.name)}'),
        ('data-p="${esc(acc)}">${esc(p)}</a>`', 'data-p="${esc(acc)}">${esc(folderLabel(p))}</a>`'),
        ('id="chatHello"><img src="/static/logo.svg"', 'id="chatHello"><img src="/brand-logo"')],
    # pictures: the logo in use (an uploaded one included), and new addresses so browsers drop the old files
    "dashboard/tasks-stats.js": [('src="/static/logo.svg"', 'src="/brand-logo"')],
    "dashboard/manifest.json": [("192.png?v=3", "192.png?v=4"), ("512.png?v=3", "512.png?v=4"),
                                ("maskable-192.png?v=1", "maskable-192.png?v=2"), ("maskable-512.png?v=1", "maskable-512.png?v=2")],
    "dashboard/index.html": [("setup-bay.svg?v=2", "setup-bay.svg?v=3"), ("javis.tencuaban.com", "adt.tencuaban.com")],
    "server/routes/domain.py": [("javis.tencuaban.com", "adt.tencuaban.com"), ("javis.yourdomain.com", "adt.yourdomain.com")],
    "dashboard/install-nudge.js": [('src="/static/icon-192.png"', 'src="/brand-logo"')],
    "dashboard/star-nudge.css": [
        ("/* Linh vật: ngôi sao cam của logo Javis OS (logo.svg), màu cố định như logo ở cả hai tông */",
         "/* Ngôi sao 5 cánh của các popup hướng dẫn: vàng, viền đậm hơn để rõ trên cả nền sáng lẫn nền tối */"),
        ("""fill: #FD6100; }
.sn-vien { fill: none; stroke: #FBBA9C; stroke-width: 6.5; stroke-linejoin: round; }
""", """fill: #FFC233; stroke: #F09A00; stroke-width: 5; stroke-linejoin: round; }
"""), (".sn-tim { fill: #fff; stroke: #1F1F1F; stroke-width: 2.4; stroke-linejoin: round; }", ".sn-tim { fill: #fff; }")],
    "dashboard/tasks.css": [
        (""".nv-star .je { fill: #201e1e; }
.nv-star .pl { fill: none; stroke: #201e1e; stroke-width: 7; stroke-linecap: round; stroke-linejoin: round; }
""", ".nv-star .st { fill: #FFC233; stroke: #F09A00; stroke-width: 5; stroke-linejoin: round; }\n")],
    # the editor block this file strips is written by the dashboard, under the new name
    "server/nghe_sua.py": [("trình sửa của Javis:", "trình sửa của ADT-OS:")],
    "tests/js/test_linh_vat.js": [(r"JAVIS <i>OS<\/i>", "ADT-OS")],
    # the logo, the star and the plan's name in the tests that describe them
    "tests/js/test_chat_hello_empty_state.js": [(r'src="\/static\/logo\.svg"', r'src="\/brand-logo"')],
    "tests/js/test_tasks_stats_0428.js": [(r'src="\/static\/logo\.svg"', r'src="\/brand-logo"')],
    "tests/js/test_home_icon_maskable.js": [
        ("if (p[0] > 230 && p[1] > 80 && p[1] < 120 && p[2] < 30) orange++;   // the star body, #FD6100",
         "if (p[0] > 240 && p[1] > 240 && p[2] > 240) white++;   // the letters of the logo"),
        ("orange = 0;", "white = 0;"),
        ("the star body is the logo's orange\", orange > size * size * 0.15, orange", "the letters of the logo are there\", white > size * size * 0.08, white"),
        ("reach > 0.37", "reach > 0.33")],
    "tests/js/test_star_nudge_ui.js": [
        ("""const saoLogo = (LOGO.match(/<path d="(M145 81[^"]+)"/) || [])[1];
const saoThe = (SN.match(/var SAO_JAVIS = ([\\s\\S]*?);\\n/) || [])[1];
const noiChuoi = saoThe ? saoThe.replace(/"\\s*\\+\\s*"/g, "").replace(/^"|"$/g, "").trim() : "";
check("đường hình sao trùng logo.svg", !!saoLogo && noiChuoi === saoLogo, noiChuoi.slice(0, 40));
check("màu thân và viền của logo", /fill: #FD6100/.test(CSS) && /stroke: #FBBA9C/.test(CSS));""",
         """const saoThe = (SN.match(/var SAO = "([^"]+)"/) || [])[1];
check("ngôi sao 5 cánh trùng tasks.js và setup-bay.svg", !!saoThe && (saoThe.match(/Q/g) || []).length === 10
  && rd("dashboard/tasks.js").includes(saoThe) && rd("dashboard/setup-bay.svg").includes(saoThe));
check("sao vàng, viền đậm hơn", /fill: #FFC233; stroke: #F09A00/.test(CSS));"""),
        ("const LOGO = rd(\"dashboard/logo.svg\");\n", "")],
    "tests/js/test_logo_linh_vat.js": [
        ('check("logo.svg vẽ ĐÚNG đường ngôi sao của linh vật", dSao.length > 50 && svg.split(dSao).length - 1 === 2,\n'
         '  "số lần xuất hiện: " + (svg.split(dSao).length - 1));\n'
         'check("thân logo cùng màu thân bảng Cam", !!cam[1] && svg.includes(\'fill="\' + cam[1] + \'"\'), cam[1]);\n'
         'check("viền logo cùng màu vành bảng Cam", !!cam[2] && svg.includes(\'stroke="\' + cam[2] + \'"\'), cam[2]);\n',
         'check("logo.svg là logo ADT, không còn ngôi sao của linh vật", /<circle [^>]*#CC0000/.test(svg) && dSao.length > 50 && !svg.includes(dSao));\n'),
        ('const dMat = (/<path d="(M[^"]+)"\\s+fill="none" stroke="#1F1F1F"/.exec(svg) || [])[1] || "";\n'
         'check("logo có đôi mắt cười ^^ (đúng hai cung, đầu bo tròn)", (dMat.match(/Q/g) || []).length === 2 && /stroke-linecap="round"/.test(svg), dMat);\n', "")],
    "tests/python/test_locked_slots.py": [('"Javis Business" in notices()[0]["title"]', '"Business" in notices()[0]["title"]')],
    "tests/python/test_paid_builtin.py": [('{"id": PID, "name": "Javis Business"', '{"id": PID, "name": "Gói Business"')],
    # the name is one letter longer than "Javis" in every start-up file
    "tests/js/test_startup_bundle_single_page.js": [("CEILING = 2888 ", "CEILING = 2892 ")],
}


# Second pass (2026-12-27): a brand spot shows the ADT logo, and the guide popups show a plain five-pointed star
# instead of the original mascot. One path, in the coordinates the original star used (centre 160 160).
OLD_STAR = "M145 81 Q160 59.4 175 81 L177.9 85.1 Q195.8 110.7 225.8 119.9 L230.6 121.3 Q255.7 128.9 239.8 149.8 L236.8 153.8 Q217.9 178.8 218.5 210.1 L218.6 215.1 Q219.1 241.4 194.3 232.8 L189.6 231.1 Q160 220.8 130.4 231.1 L125.7 232.8 Q100.9 241.4 101.4 215.1 L101.5 210.1 Q102.1 178.8 83.2 153.8 L80.2 149.8 Q64.3 128.9 89.4 121.3 L94.2 119.9 Q124.2 110.7 142.1 85.1 Z"
STAR = "M150.8 83.8 Q160.0 67.0 169.2 83.8 L185.6 114.0 Q190.5 123.0 200.6 124.9 L234.4 131.2 Q253.2 134.7 240.1 148.6 L216.4 173.6 Q209.4 181.1 210.7 191.2 L215.1 225.3 Q217.6 244.3 200.3 236.1 L169.2 221.3 Q160.0 216.9 150.8 221.3 L119.7 236.1 Q102.4 244.3 104.9 225.3 L109.3 191.2 Q110.6 181.1 103.6 173.6 L79.9 148.6 Q66.8 134.7 85.6 131.2 L119.4 124.9 Q129.5 123.0 134.4 114.0 Z"
STAR_FILL, STAR_EDGE = "#FFC233", "#F09A00"


def star_nudge(text: str) -> str:
    """dashboard/star-nudge.js: the drawing of the invitation, and a heart on the thank-you page."""
    a, b = text.find("  // ── Linh vật: đúng ngôi sao cam"), text.find("  // ── Hình minh hoạ: đúng chỗ nút Star")
    if a < 0 or b < 0:
        return text
    return text[:a] + f'''  // ── Ngôi sao 5 cánh của các popup hướng dẫn (cùng đường hình với tasks.js và setup-bay.svg) ──
  var SAO = "{STAR}";
  function linhVat(mat) {{
    var tim = mat === "thuong" ? \'<path class="sn-tim" transform="translate(160 172) scale(2.3)" \'
      + \'d="M0 13C-4-1-15-1-13-7C-11.5-12-4-12 0-5C4-12 11.5-12 13-7C15-1 4-1 0 13Z"/>\' : "";
    return \'<svg class="sn-sao" viewBox="50 54 220 212" aria-hidden="true"><g class="sn-than"><path class="sn-hinh" d="\' + SAO + \'"/>\' + tim + "</g></svg>";
  }}

''' + text[b:]


def tasks_star(text: str) -> str:
    """dashboard/tasks.js: the coach's star without a face, and the logo where the star stood for the app itself."""
    a, b = text.find("  var PET_EYES = {"), text.find('  var FLAME = ')
    if a < 0 or b < 0:
        return text
    return text[:a] + '''  // The app itself in the add form: the brand logo.
  function jmini() { return \'<img class="nv-jmini" src="/brand-logo" alt="" aria-hidden="true">\'; }
  // The star beside a tip: plain, no face; the mood only sets how it moves (tasks.css).
  function jstar(mood) {
    return \'<svg class="nv-star m-\' + mood + \'" viewBox="50 54 220 212" aria-hidden="true"><path class="st" d="\' + PET_STAR + \'"/>\'
      + (mood === "sleepy" ? \'<g class="zz"><text class="z1" x="222" y="100">z</text><text class="z2" x="240" y="72">Z</text></g>\' : "") + "</svg>";
  }
''' + text[b:]


def setup_scene(text: str) -> str:
    """dashboard/setup-bay.svg: the same star over the bay of the setup wizard."""
    a = text.find(' <use href="#star" fill="url(#skin)"')
    if a < 0:
        return text
    b = text.find("\n</g>\n</g>", a)
    text = text[:a] + f' <use href="#star" fill="url(#skin)" stroke="{STAR_EDGE}" stroke-width="4" stroke-linejoin="round"/>' + text[b:]
    return re.sub(r'<radialGradient id="skin".*?</radialGradient>',
                  f'<linearGradient id="skin" x2="0" y2="1"><stop stop-color="#FFD968"/><stop offset="1" stop-color="{STAR_FILL}"/></linearGradient>', text)


DRAW = {"dashboard/star-nudge.js": star_nudge, "dashboard/tasks.js": tasks_star, "dashboard/setup-bay.svg": setup_scene}


def bare(rel: str, text: str) -> str:
    if rel in DRAW:
        text = DRAW[rel](text)
    if rel.startswith("dashboard/"):
        text = text.replace(OLD_STAR, STAR)
    for old in BARE.get(rel, ()):
        text = text.replace(old, re.sub(r"Javis\b", "ADT-OS", old))
    for old, new in ALSO.get(rel, ()):
        if old not in new or new not in text:   # a replacement that contains the original is done once
            text = text.replace(old, new)
    return text


def tracked():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def pin_goal_source() -> None:
    """The app only shows its Goal tool when this file's hash matches; the rename changes the file, so pin it again."""
    pin = ROOT / "server/improvement_trial_plugins.py"
    src = (ROOT / "system/plugins/javis-goal/plugin.py").read_text(encoding="utf-8")
    text = pin.read_text(encoding="utf-8")
    new = re.sub(r'(_GOAL_SOURCE_HASH = ")[0-9a-f]{64}"', lambda m: m[1] + hashlib.sha256(src.encode("utf-8")).hexdigest() + '"', text)
    if new != text:
        pin.write_bytes(new.encode("utf-8"))


def main() -> int:
    check = "--write" not in sys.argv
    n = 0
    for rel in tracked():
        if not rel.startswith(ONLY) or rel.startswith(SKIP_PREFIX) or Path(rel).name in SKIP_NAME:
            continue
        p = ROOT / rel
        if not p.is_file() or p.is_symlink() or p.suffix.lower() not in TEXT:
            continue
        raw = p.read_bytes()
        try:
            old = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        new = bare(rel, old) if rel in ONLY_LISTED else convert(bare(rel, old), keep_app="/i18n/" in rel)
        if new != old:
            n += 1
            if check:
                print(rel)
            else:
                if rel.endswith(".json"):
                    json.loads(new.lstrip("\ufeff"))   # never write a broken file
                p.write_bytes(new.encode("utf-8"))
    if not check:
        pin_goal_source()
    print(f"{n} files {'would change' if check else 'changed'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
