"""The app's name in what the Claude Code engine tells people.

claude_sdk_engine.py is pinned byte for byte to the source the native trial path qualified, so its messages still say
the original product name. They are all worded through `localefmt.chu`; this gives that module a `localefmt` that puts
the name in use. Only the wording changes: headers, tool names and folders never pass through here.
"""
import re

NAME = "ADT-OS"
_OLD = re.compile(r"(?<![\w/.-])Javis(?: OS)?(?![\w/-])")


class _Named:
    def __init__(self, module):
        self._module = module

    def chu(self, *args, **kwargs):
        text = self._module.chu(*args, **kwargs)
        return _OLD.sub(NAME, text) if isinstance(text, str) else text

    def __getattr__(self, name):
        return getattr(self._module, name)


def install() -> bool:
    """Idempotent."""
    import claude_sdk_engine as eng
    if not isinstance(eng.localefmt, _Named):
        eng.localefmt = _Named(eng.localefmt)
    return True
