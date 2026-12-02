#!/usr/bin/env python3
"""Estimate the voice-over duration of each line (no speech model needed).

Same rules as estimateSeconds in the website runner: Chinese and Japanese about 4.5 characters per second; Thai, Lao, Burmese,
Khmer and Tibetan about 11 letters per second; other languages about 2.5 words per second; at least 0.8 s per line.
The user does the real voice-over on the website (system speech / recording / imported audio), which uploads the actual duration
of each line, so these numbers only pace the render check; use save_shot's lineMinSeconds for actions that need longer.

Usage: python tts.py script.json [--language en] [--speed 1.0] > durations.json
script.json may be {"shots":[...]} or the full response of get_project (with "script").
"""
import argparse
import json
import re
import sys
import unicodedata


# Southeast Asian scripts and Tibetan, written without spaces between words
UNSPACED = re.compile("[\u0e00-\u0eff\u0f00-\u109f\u1780-\u17ff]+")


def estimate_seconds(spoken: str, language: str = "zh-CN", speed: float = 1.0) -> float:
    if re.match(r"(zh|ja|yue)\b", language):
        n = len(re.sub(r"\s+", "", spoken))
        sec = max(0.8, n / 4.5)
    else:
        letters = sum(1 for run in UNSPACED.findall(spoken) for c in run if unicodedata.category(c).startswith("L"))
        words = len(UNSPACED.sub(" ", spoken).split())
        sec = max(0.8, letters / 11 + words / 2.5)
    return sec / max(0.25, speed)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--language", default=None)
    ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    data = json.load(open(a.script, encoding="utf-8"))
    script = data.get("script", data)
    lang = a.language or (data.get("config") or {}).get("language") or "zh-CN"
    out = {}
    for shot in script["shots"]:
        for line in shot["lines"]:
            out[line["id"]] = round(estimate_seconds(line["spoken"], lang, a.speed), 3)
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
    print(f"\n# {len(out)} lines, about {sum(out.values()):.1f} s in total (estimate; pronunciation not checked)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
