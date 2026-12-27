#!/usr/bin/env python3
"""Turn a rebranded checkout into the ADT-OS install package.

    python tools/adt_os/package.py

Run it after rebrand.py --write and brand_assets.py. It is safe to run again. It
  - removes the installers, workflows and compose files that would download the original Javis OS;
  - makes updates come from this repository (git remote "origin") and stops the release check at git.javisos.com;
  - stops the daily install count sent to the original author;
  - gives a fresh install the ADT look that used to live only in the data folder (adt_defaults.py, star-nudge.css);
  - puts the ADT-OS name in the Windows start-up scripts.
A replacement whose original text is gone stops the run: a newer Javis OS changed that spot, so look at it by hand.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REMOVE = (".github", "packaging", "changelog.d", "pilot", "JAVIS OS.app", "Start JAVIS OS.command", "Stop JAVIS OS.command",
          "reset-auth.command", "HANDOFF.md", "REVIEW.md", "s.png", "README.en.md", "QUICKSTART.md", "QUICKSTART.en.md",
          "DEPLOY.md", "DEPLOY.en.md", "CONTRIBUTING.md", "CONTRIBUTING.en.md", "CODE_OF_CONDUCT.md", "ANNOUNCEMENTS.json",
          "install.sh", "update.sh", "watchdog.sh", "javis.service", "docker-compose.build.yml", "docker-compose.cloud.yml",
          "docker-compose.google.yml", "docker-compose.hostinger.yml", "docker-compose.https.yml", "docker-compose.multi.yml",
          "docker-compose.proxy.yml", "tools/mirror", "tools/image")

HIDE = """
/* ADT-OS: no line of the original publisher, no "give a star" button, invitation or card. */
.rail-foot .rf-author, .rail-foot .rf-star, .sn-wrap, .sn-ho { display: none !important; }
"""

# file: [(original, new)]
PATCH = {
    "server/updater.py": [('    return "https://git.javisos.com/javis-os.git", "main"', '    return "origin", "main"   # ADT-OS: the repository this copy was cloned from')],
    "server/release_feed.py": [('BASE = "https://git.javisos.com/javis-os/raw"', 'BASE = ""   # ADT-OS: never ask the original author\'s release address, those releases are Javis OS')],
    "server/install_ping.py": [('PING_URL = "https://api.javisos.com/api/ping"', 'PING_URL = ""   # ADT-OS: do not report installs to the original author')],
    "server/self_upgrade.py": [('SOURCE_REPO = "blogminhquy/javis-os"', 'SOURCE_REPO = "dev-adt/adt-os"')],
    "server/main.py": [
        ('RELEASE_RAW = "https://git.javisos.com/javis-os/raw"', 'RELEASE_RAW = ""   # ADT-OS: updates come from git "origin"'),
        ("    source = None\n    try:\n        import httpx\n        async with httpx.AsyncClient(timeout=8) as client:\n            r = await client.get(f\"{RELEASE_RAW}/server/plugin_api.py\")\n            if r.status_code == 200:",
         "    source = None\n    try:\n        import httpx\n        async with httpx.AsyncClient(timeout=8) as client:\n            r = await client.get(f\"{RELEASE_RAW}/server/plugin_api.py\") if RELEASE_RAW else None\n            if r is not None and r.status_code == 200:"),
        ("    try:\n        _env_admin = cfgmod.provision_admin_from_env()\n",
         "    try:\n        import adt_defaults\n        adt_defaults.apply()\n    except Exception as e:\n        print(f\"[adt defaults] {e}\", file=_sys.stderr)\n"
         "    try:\n        _env_admin = cfgmod.provision_admin_from_env()\n")],
    "Dockerfile": [
        ('org.opencontainers.image.title="Javis OS"', 'org.opencontainers.image.title="ADT-OS"'),
        ('''      org.opencontainers.image.url="https://git.javisos.com/javis-os" \\
      org.opencontainers.image.source="https://git.javisos.com/javis-os" \\
      org.opencontainers.image.documentation="https://git.javisos.com/javis-os/blob/docs/README.md" \\
      org.opencontainers.image.licenses="MIT" \\
      com.hostinger.documentation="https://git.javisos.com/javis-os/blob/docs/README.md" \\
      com.hostinger.quickstart="https://git.javisos.com/javis-os/blob/QUICKSTART.md"
''', '''      org.opencontainers.image.source="https://github.com/dev-adt/adt-os" \\
      org.opencontainers.image.licenses="MIT"
''')],
    "env.example": [("WORKSPACE_NAME=Javis OS", "WORKSPACE_NAME=ADT-OS")],
}
# Words shown by the Windows scripts. Names other code looks up (JavisOS, "JAVIS OS.lnk", Brain Default\Javis) stay.
WINDOWS = ("*.bat", "*.ps1", "*.vbs")
KEEP = re.compile(r'\$Lnk = |\$Name = |\$TaskName = |Brain Default|Javis\\|javis-autostart\.ps1 o goc|WINDOWTITLE')
NAME = re.compile(r"JAVIS OS(?!\.(?:bat|lnk|app))|Javis OS|(?<![\w\\/.$-])Javis(?![\w\\/-])")


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def main() -> int:
    for rel in REMOVE:
        path = ROOT / rel
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
    for rel, edits in PATCH.items():
        text = read(ROOT / rel)
        for old, new in edits:
            if new in text:
                continue
            if text.count(old) != 1:
                print(f"STOP: {rel} no longer holds this text once:\n{old}")
                return 1
            text = text.replace(old, new)
        (ROOT / rel).write_bytes(text.encode("utf-8"))
    css = ROOT / "dashboard/star-nudge.css"
    if HIDE not in read(css):
        css.write_bytes((read(css).rstrip("\n") + "\n" + HIDE).encode("utf-8"))
    (ROOT / "ANNOUNCEMENTS.json").write_text(json.dumps({"format_version": 1, "announcements": []}, indent=2) + "\n", encoding="utf-8")
    if (ROOT / "JAVIS OS.bat").exists():
        (ROOT / "JAVIS OS.bat").replace(ROOT / "MO-ADT-OS.bat")
    for pattern in WINDOWS:
        for path in ROOT.glob(pattern):
            lines = read(path).splitlines(keepends=True)
            path.write_bytes("".join(x if KEEP.search(x) else NAME.sub("ADT-OS", x) for x in lines).encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
