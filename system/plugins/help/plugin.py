"""Help: the ADT-OS user guide, one static page and its pictures. It reads only its own folder and changes nothing."""
from pathlib import Path

from starlette.responses import FileResponse

HERE = Path(__file__).resolve().parent


def _serve(path: Path, media_type: str, cache: str):
    def handler(request, ctx):
        return FileResponse(path, media_type=media_type, headers={"Cache-Control": cache})
    return handler


def register(ctx):
    # The page is checked again on every open, so a new version shows at once.
    ctx.register_http("", _serve(HERE / "index.html", "text/html; charset=utf-8", "no-cache"))
    # One exact route per picture: nothing else in the folder can be read from the web.
    for pic in sorted((HERE / "img").glob("*.webp")):
        ctx.register_http(f"img/{pic.name}", _serve(pic, "image/webp", "private, max-age=86400"))
