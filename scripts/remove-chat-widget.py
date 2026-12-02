#!/usr/bin/env python3
"""Remove the LazusAI receptionist chat widget (iMessage-style hero chat card)
from the bundled Framer front-end pages.

Removes exactly two spans per page, both injected by
scripts/fix-frontend-fullwidth-chat.py:

  1. the widget CSS block inside the /*lazusai-injector*/ stylesheet string
     (from the "iMessage-style hero chat widget" comment up to the
     "desktop width unlock" comment, which is KEPT)
  2. the /*lazusai-chat-widget*/ IIFE (up to /*lazusai-a11y*/, which is KEPT)

Desktop width unlock, mobile fix, a11y and favicon injections are untouched.
Idempotent: files that no longer carry the widget are skipped.
"""
import pathlib
import sys

FRONTEND = pathlib.Path(__file__).resolve().parent.parent / "frontend"
PAGES = sorted(FRONTEND.glob("*.html"))

CSS_START = "/* --- LAZUSAI iMessage-style hero chat widget"
CSS_END = "/* --- LAZUSAI desktop width unlock"
JS_START = "/*lazusai-chat-widget*/"
JS_END = "/*lazusai-a11y*/"


def strip_widget(src: str) -> str:
    if JS_START not in src:
        return src
    assert src.count(JS_START) == 1, "multiple widget markers"

    # 1. CSS block (inside the injector's template string)
    a = src.find(CSS_START)
    b = src.find(CSS_END, a + 1) if a != -1 else -1
    if a != -1 and b != -1 and CSS_START.count("\n") == 0:
        assert a < b
        src = src[:a] + src[b:]

    # 2. widget IIFE
    i = src.find(JS_START)
    j = src.find(JS_END, i)
    assert j != -1 and j > i, "widget IIFE end marker missing"
    src = src[:i] + src[j:]
    return src


def main() -> int:
    changed = []
    for p in PAGES:
        src = p.read_text(encoding="utf-8")
        if JS_START not in src:
            continue
        before = len(src)
        new = strip_widget(src)
        assert "lazusai-chat-widget" not in new
        assert "#lzc-" not in new and "#lzc-" not in new
        assert "local-ai.bookistudios.com" not in new
        assert "lazusai-a11y" in new and CSS_END in new
        p.write_text(new, encoding="utf-8")
        changed.append((p.name, before, len(new)))
    if not changed:
        print("nothing to do (widget already removed)")
        return 0
    for name, b, a in changed:
        print(f"{name}: {b} -> {a} bytes (-{b - a})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
