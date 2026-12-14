#!/usr/bin/env python3
"""Phase 0 Lesson 7: tiny LOCAL-only teaching web app (Python standard library).

The intentionally limited YAML reader below handles the two files shipped with
this lab; it is NOT a general YAML parser. In real applications use a YAML library.
"""

from __future__ import annotations

import argparse
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib
from pathlib import Path
import re
import sys
import traceback
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent


class LabConfigurationError(Exception):
    """A student-editable file is missing or malformed."""


def scalar(raw: str, line_no: int):
    """Read the small YAML scalar subset used in this exercise."""
    value = raw.strip()
    if not value:
        raise LabConfigurationError(f"line {line_no}: a value is missing")
    if value.startswith('"'):
        if len(value) < 2 or not value.endswith('"'):
            raise LabConfigurationError(f"line {line_no}: missing closing quote")
        # Classroom text needs only quotes with optional escaped quote/backslash.
        try:
            import json
            return json.loads(value)
        except ValueError as exc:
            raise LabConfigurationError(f"line {line_no}: invalid quoted text") from exc
    if value in ("true", "false"):
        return value == "true"
    if re.fullmatch(r"[0-9]+", value):
        return int(value)
    if value.startswith("'") or value.startswith("[") or value.startswith("{"):
        raise LabConfigurationError(f"line {line_no}: unsupported value for this small lab")
    return value


def clean_lines(path: Path):
    if not path.is_file():
        raise LabConfigurationError(f"required file is missing: {path}")
    for num, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise LabConfigurationError(f"{path.name}, line {num}: use spaces, not tabs")
        yield num, raw.rstrip()


def read_settings(path: Path):
    """Parse top-level maps and their 2-space-indented scalar entries."""
    result: dict[str, dict] = {}
    section: str | None = None
    for num, line in clean_lines(path):
        if not line.startswith(" "):
            if not re.fullmatch(r"[a-z_]+:", line):
                raise LabConfigurationError(f"{path.name}, line {num}: expected section:")
            section = line[:-1]
            if section in result:
                raise LabConfigurationError(f"{path.name}, line {num}: duplicate section {section}")
            result[section] = {}
        elif line.startswith("  ") and not line.startswith("   "):
            if section is None or ":" not in line:
                raise LabConfigurationError(f"{path.name}, line {num}: expected key: value")
            key, raw_value = line.strip().split(":", 1)
            if not re.fullmatch(r"[a-z_]+", key):
                raise LabConfigurationError(f"{path.name}, line {num}: invalid setting name")
            if key in result[section]:
                raise LabConfigurationError(f"{path.name}, line {num}: duplicate key {key}")
            result[section][key] = scalar(raw_value, num)
        else:
            raise LabConfigurationError(f"{path.name}, line {num}: unexpected indentation")
    return result


def read_lessons(path: Path):
    """Parse lessons: followed by entries with title and completed properties."""
    lessons: list[dict] = []
    opened = False
    current: dict | None = None
    for num, line in clean_lines(path):
        if line == "lessons:":
            if opened:
                raise LabConfigurationError(f"{path.name}, line {num}: duplicate lessons list")
            opened = True
        elif line.startswith("  - ") and opened:
            raw = line[4:]
            if not raw.startswith("title:"):
                raise LabConfigurationError(f"{path.name}, line {num}: expected '- title: ...'")
            current = {"title": scalar(raw.split(":", 1)[1], num)}
            lessons.append(current)
        elif line.startswith("    ") and not line.startswith("     ") and current is not None:
            raw = line.strip()
            if not raw.startswith("completed:") or "completed" in current:
                raise LabConfigurationError(f"{path.name}, line {num}: expected 'completed: true/false'")
            current["completed"] = scalar(raw.split(":", 1)[1], num)
        else:
            raise LabConfigurationError(f"{path.name}, line {num}: unexpected content or indentation")
    if not opened or not lessons:
        raise LabConfigurationError(f"{path.name}: expected a nonempty lessons: list")
    for n, item in enumerate(lessons, 1):
        if not isinstance(item.get("title"), str) or not isinstance(item.get("completed"), bool):
            raise LabConfigurationError(f"{path.name}: lesson {n} needs a title and completed: true/false")
    return lessons


def load_project(root: Path):
    settings = read_settings(root / "config" / "portal.yaml")
    lessons = read_lessons(root / "config" / "lessons.yaml")
    for section, name, kind in (
        ("app", "name", str), ("app", "version", str),
        ("app", "port", int), ("progress", "enabled", bool),
        ("lessons", "show_completed_only", bool), ("report", "enabled", bool),
    ):
        val = settings.get(section, {}).get(name)
        if type(val) is not kind:
            raise LabConfigurationError(f"portal.yaml: {section}.{name} must be {kind.__name__}")
    if not 1024 <= settings["app"]["port"] <= 65535:
        raise LabConfigurationError("portal.yaml: app.port must be between 1024 and 65535")
    return settings, lessons


def summarize(settings, lessons):
    completed = sum(item["completed"] for item in lessons)
    total = len(lessons)
    visible = [item for item in lessons if item["completed"] or not settings["lessons"]["show_completed_only"]]
    return completed, total, visible


def check_release(root: Path):
    try:
        settings, lessons = load_project(root)
    except (OSError, LabConfigurationError) as exc:
        print(f"[FAIL] Configuration could not be loaded: {exc}")
        return 1
    print("[PASS] Portal configuration and lesson data are readable.")
    completed, total, visible = summarize(settings, lessons)
    passed = True
    if completed == 6 and total == 8 and settings["progress"]["enabled"]:
        print("[PASS] Progress tracker: 6 of 8 lessons completed (75%).")
    else:
        print(f"[FAIL] Progress tracker: found {completed} of {total}; expected 6 of 8 and enabled.")
        passed = False
    if len(visible) == 8:
        print("[PASS] Existing lesson list: all 8 lessons remain visible.")
    else:
        print(f"[FAIL] Regression: lesson list shows {len(visible)} of 8 lessons.")
        passed = False
    if settings["app"]["version"] == "v1.1":
        print("[PASS] Release version: v1.1.")
    else:
        print(f"[FAIL] Release version is {settings['app']['version']}; expected v1.1.")
        passed = False
    if not settings["report"]["enabled"]:
        print("[PASS] Report feature is outside the v1.1 release scope.")
    else:
        print("[FAIL] Report feature must remain disabled for v1.1.")
        passed = False
    if passed:
        print("\nRelease validation PASSED. Package creation is allowed.")
        return 0
    print("\nRelease validation FAILED. Fix the cause before building.")
    return 1


def render_home(settings, lessons):
    completed, total, visible = summarize(settings, lessons)
    app_name = html.escape(settings["app"]["name"])
    version = html.escape(settings["app"]["version"])
    progress = ""
    if settings["progress"]["enabled"]:
        pct = round(completed / total * 100) if total else 0
        progress = (f'<section class="panel"><h2>Course progress</h2>'
                    f'<p class="big">{completed} / {total} lessons completed — {pct}%</p>'
                    f'<div class="meter"><div style="width:{pct}%"></div></div></section>')
    cards = "".join(
        f'<li><span>{html.escape(item["title"])}</span>'
        f'<strong class="{("done" if item["completed"] else "pending")}">'
        f'{("Completed" if item["completed"] else "Upcoming")}</strong></li>'
        for item in visible
    )
    report = ('<section class="panel"><h2>Student progress report</h2>'
              '<p>Generate a summary of completed lessons.</p>'
              '<a class="button" href="/report">Generate report</a></section>') if settings["report"]["enabled"] else ""
    content = (f'<section class="panel"><h1>Welcome to DevOps</h1>'
               f'<p>Explore your pre-course journey and track your progress.</p></section>'
               f'{progress}<section class="panel"><h2>Pre-course lessons '
               f'<small>Showing {len(visible)} of {total}</small></h2>'
               f'<ul class="lessons">{cards}</ul></section>{report}')
    return html_page(app_name, version, content)


def html_page(app_name, version, content):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{app_name} {version}</title>
<style>
:root{{color-scheme:light}}*{{box-sizing:border-box}}body{{margin:0;font:16px/1.5 Arial,sans-serif;background:#f4f4f1;color:#191919}}
header{{background:#50e657;padding:18px 30px;border-bottom:3px solid #202020}}header .brand{{font-weight:800;font-size:22px}}
header small{{float:right;font-size:14px;margin-top:6px}}main{{max-width:850px;margin:26px auto;padding:0 18px}}
.panel{{background:#fff;border:1px solid #dadad6;border-radius:12px;margin-bottom:17px;padding:20px 24px}}
h1{{margin:0 0 4px;font-size:28px}}h2{{font-size:19px;margin:0 0 12px}}h2 small{{font-size:13px;font-weight:normal;color:#666;margin-left:8px}}
p{{margin:8px 0;color:#4b4b4b}}.big{{font-size:20px;font-weight:700;color:#171717}}.meter{{height:15px;background:#ebebeb;border-radius:20px;overflow:hidden}}.meter div{{height:100%;background:#2da951}}
.lessons{{padding:0;margin:0;list-style:none}}.lessons li{{display:flex;gap:15px;align-items:center;justify-content:space-between;border-top:1px solid #eee;padding:11px 0}}
.lessons strong{{font-size:13px;white-space:nowrap}}.done{{color:#227843}}.pending{{color:#6750b0}}
.button{{display:inline-block;margin-top:12px;background:#161616;color:#fff;text-decoration:none;padding:10px 17px;border-radius:7px}}
footer{{text-align:center;color:#666;margin:28px}}@media(max-width:550px){{header small{{float:none;display:block}}.lessons li{{align-items:flex-start;flex-direction:column;gap:3px}}}}
</style></head><body><header><div class="brand">{app_name}<small>Local lab release {version}</small></div></header>
<main>{content}</main><footer>Phase 0 · Lesson 7 · Local classroom demonstration</footer></body></html>'''


def serve(root: Path):
    settings, lessons = load_project(root)
    port = settings["app"]["port"]
    version = settings["app"]["version"]

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/":
                body = render_home(settings, lessons).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/report" and settings["report"]["enabled"]:
                try:
                    feature = importlib.import_module("report_feature")
                    report_text = feature.generate_report(lessons)
                    body = html_page(html.escape(settings["app"]["name"]), version, report_text).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                except Exception:
                    print("[ERROR] Report feature raised an unhandled exception:", file=sys.stderr, flush=True)
                    traceback.print_exc()
                    print("[FATAL] Course Portal process is stopping. Release is unavailable.", file=sys.stderr, flush=True)
                    # Deliberate teaching simulation: one unhandled feature error stops
                    # this simple application. Real web servers can isolate failures.
                    raise SystemExit(1)
            self.send_error(404, "Not found")

        def log_message(self, fmt, *args):
            print(f"[INFO] {self.address_string()} {fmt % args}", flush=True)

    try:
        server = HTTPServer(("127.0.0.1", port), Handler)
    except OSError as exc:
        print(f"[ERROR] Cannot start on 127.0.0.1:{port}: {exc}", file=sys.stderr)
        print("[HINT] Stop the other Course Portal with Ctrl+C before retrying.", file=sys.stderr)
        return 2
    print(f"[INFO] Course Portal {version} started on http://127.0.0.1:{port}", flush=True)
    print("[INFO] Open the address in the browser INSIDE Lubuntu. Ctrl+C stops the server.", flush=True)
    try:
        server.serve_forever(poll_interval=0.1)
    except KeyboardInterrupt:
        print("\n[INFO] Server stopped by Ctrl+C.", flush=True)
    finally:
        server.server_close()
    return 0


def main():
    parser = argparse.ArgumentParser(description="Phase 0 Lesson 7 local Course Portal")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="Check a proposed v1.1 release")
    group.add_argument("--serve", action="store_true", help="Run the local portal")
    args = parser.parse_args()
    try:
        return check_release(ROOT) if args.check else serve(ROOT)
    except (OSError, LabConfigurationError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
