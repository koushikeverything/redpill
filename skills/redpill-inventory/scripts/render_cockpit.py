#!/usr/bin/env python3
"""Render the Red Pill cockpit from an engine report.json.

The cockpit is a fixed template (assets/cockpit_template.html) + one data
injection. It performs NO business calculations — every number on the page
comes from report.json (SPEC.md §0). Row-level what-if sliders are the one
exception by design (G11): they recompute a single hypothetical row client-side
using the same published formulas, clearly labelled, and never touch plan totals.

Usage:
    python render_cockpit.py report.json [-o cockpit.html]
    python render_cockpit.py --run-dir runs/2026-08-11   # reads/writes in the run dir
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "cockpit_template.html")
PLACEHOLDER = "__REPORT_JSON__"


ARTIFACT_LIMIT_BYTES = 16 * 1024 * 1024   # largest page most surfaces will publish
# The only unmapped file columns the cockpit template reads (see attr() there).
SHOWN_COLUMNS = {"style", "style_name", "colour", "color", "size", "supplier",
                 "system_status", "status", "reported_status"}


def render(report_path, out_path):
    if not os.path.isfile(report_path):
        sys.exit(f"report not found: '{report_path}'. Run redpill_engine.py first "
                 f"(with --run-dir) so there is a report.json to render.")
    try:
        with open(report_path, encoding="utf-8") as f:
            report = json.load(f)   # validate before injecting
    except ValueError as e:
        sys.exit(f"'{report_path}' is not valid JSON ({e}) — rerun the engine.")
    if not isinstance(report, dict) or "kpis" not in report or "rows" not in report:
        verdict = (report.get("run", {}) if isinstance(report, dict) else {}).get("verdict")
        sys.exit(f"'{report_path}' has no plan to show (run verdict: {verdict or 'unknown'}). "
                 f"A blocked run produces no cockpit — relay its verdict_reasons instead.")
    if not os.path.isfile(TEMPLATE):
        sys.exit(f"cockpit template missing at {TEMPLATE} — reinstall the skill.")
    with open(TEMPLATE, encoding="utf-8") as f:
        tpl = f.read()
    if PLACEHOLDER not in tpl:
        sys.exit("cockpit template is damaged (no __REPORT_JSON__ placeholder) — "
                 "reinstall the Red Pill skill/plugin.")
    # The page is what gets published and shared, so it carries only what it
    # displays: file columns the cockpit never shows, and profile settings other
    # than the currency symbol, stay in report.json on the user's machine.
    page = dict(report)
    page["rows"] = [
        dict(r, passthrough={k: v for k, v in (r.get("passthrough") or {}).items()
                             if re.sub(r"[^a-z0-9]+", "_", str(k).lower()) in SHOWN_COLUMNS})
        for r in report["rows"]]
    run = dict(report.get("run") or {})
    if "config" in run:
        cur = (run["config"] or {}).get("currency") if isinstance(run["config"], dict) else None
        run["config"] = {"currency": cur} if isinstance(cur, str) else {}
    page["run"] = run
    # Same data, compact encoding (no indentation): the page is a third smaller.
    data = json.dumps(page, ensure_ascii=False, separators=(",", ":"))
    # "</" would end the <script> block early; "<!--" would open an HTML comment state.
    data = data.replace("</", "<\\/").replace("<!--", "<\\u0021--")
    html = tpl.replace(PLACEHOLDER, data)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    size = os.path.getsize(out_path)
    print(f"cockpit -> {out_path} ({size / 1048576:.1f} MB)")
    if size > ARTIFACT_LIMIT_BYTES:
        print(f"warning: cockpit is {size / 1048576:.0f} MB — too large to publish as an "
              f"artifact (limit ~16 MB). Open the file locally in a browser, or split "
              f"the input (e.g. by region) and run each part.", file=sys.stderr)
    return out_path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", nargs="?", default="report.json")
    p.add_argument("-o", "--out", default=None)
    p.add_argument("--run-dir", help="use RUN_DIR/report.json -> RUN_DIR/cockpit.html")
    a = p.parse_args()
    for stream in (sys.stdout, sys.stderr):      # non-UTF-8 consoles must not crash
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    if a.run_dir:
        report = os.path.join(a.run_dir, "report.json")
        out = a.out or os.path.join(a.run_dir, "cockpit.html")
    else:
        report, out = a.report, a.out or "cockpit.html"
    render(report, out)


if __name__ == "__main__":
    main()
