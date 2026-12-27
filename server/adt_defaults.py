"""The ADT look of a fresh install.

The sidebar mark and the floating button draw the mascot saved in settings (dashboard.pet). A new install has none and
would show the original star, so the ADT logo is saved there once. Whatever the owner chose afterwards is left alone.
"""
from pathlib import Path

import avatar_upload
import config

PICTURE = Path(__file__).resolve().parents[1] / "dashboard" / "adt-mascot.webp"


def apply() -> bool:
    """True when the ADT mascot was put in place."""
    if (config.read_settings().get("dashboard") or {}).get("pet"):
        return False
    name = avatar_upload.luu(PICTURE.read_bytes())
    config.update_settings({"dashboard": {"pet": {"enabled": True, "shape": "circle", "palette": "custom", "color": "#cc0000",
                                                  "favicon": False, "image": name}}})
    return True
