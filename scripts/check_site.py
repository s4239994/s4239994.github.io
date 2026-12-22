"""Fails if index.html points at a local file that doesn't exist or has unbalanced tags.

Usage: python scripts/check_site.py
"""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Checker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.stack, self.errors = [], [], []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.refs.append((self.getpos()[0], value))
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            self.errors.append(f"line {self.getpos()[0]}: unexpected </{tag}>")
            return
        self.stack.pop()


def main():
    checker = Checker()
    checker.feed((ROOT / "index.html").read_text(encoding="utf8"))
    errors = list(checker.errors)
    errors += [f"line {line}: <{tag}> never closed" for tag, line in checker.stack]
    for line, ref in checker.refs:
        url = urlparse(ref)
        if url.scheme or ref.startswith(("#", "//")):
            continue  # external links and in-page anchors
        if not (ROOT / url.path.lstrip("/")).exists():
            errors.append(f"line {line}: missing file {ref}")
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"ok: {len(checker.refs)} links checked, tags balanced")


if __name__ == "__main__":
    main()
