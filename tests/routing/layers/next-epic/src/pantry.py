"""Pantry: what is in the kitchen, on one page."""

import html
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

STORE = Path(os.environ.get("PANTRY_STORE", Path.home() / ".pantry.json"))


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def add(name, quantity):
    """Store the item, or add to it. Returns the message when it is refused."""
    if not name:
        return "Give the item a name."
    items = load()
    new, old = (re.fullmatch(r"(\d+)(\w*)", q) for q in (quantity, items.get(name, quantity)))
    if not new or new[2] != old[2]:
        return "Use the same unit as before."
    total = int(new[1]) + (int(old[1]) if name in items else 0)
    STORE.write_text(json.dumps({**items, name: f"{total}{new[2]}"}))
    return ""


def page(message="", name="", quantity=""):
    rows = "".join(f"<li><b>{html.escape(n)}</b> {html.escape(q)}</li>" for n, q in load().items())
    return f"""<!doctype html><title>Pantry</title><h1>Pantry</h1>
{f"<ul>{rows}</ul>" if rows else "<p>Nothing in the pantry yet.</p>"}
<p>{message}</p><form method="post" action="/items">
<label>Item <input name="name" value="{html.escape(name)}"></label>
<label>Quantity <input name="quantity" value="{html.escape(quantity)}"></label>
<button>Add</button></form>"""


class Handler(BaseHTTPRequestHandler):
    def answer(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        self.answer(page())

    def do_POST(self):
        form = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
        name, quantity = (form.get(key, [""])[0].strip() for key in ("name", "quantity"))
        message = add(name, quantity)
        self.answer(page(message, name, quantity) if message else page())


def main(argv):
    if argv[:1] == ["list"]:
        for name, quantity in load().items():
            print(name, quantity)
    elif argv[:1] == ["serve"]:
        HTTPServer(("127.0.0.1", int(argv[1])), Handler).serve_forever()


if __name__ == "__main__":
    main(sys.argv[1:])
