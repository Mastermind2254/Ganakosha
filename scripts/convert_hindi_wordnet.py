#!/usr/bin/env python3
"""Convert IIT Bombay Hindi WordNet text synsets to a simple UTF-8 JSON dataset.

The source lexicon is licensed under GNU Free Documentation License (GNU FDL),
according to the official Hindi WordNet website. This script is original
conversion glue; it does not change the source dataset's license.
"""
from __future__ import annotations
import argparse, json, re, zipfile
from pathlib import Path

POS = {"01": "noun", "02": "adjective", "03": "verb", "04": "adverb"}

def parse_line(line: str):
    if not line.strip():
        return None
    if " | " in line:
        left, gloss = line.split(" | ", 1)
    else:
        left, gloss = line, ""
    fields = left.split()
    if len(fields) < 4:
        return None
    offset, pos_code, word_count_raw = fields[:3]
    try:
        word_count = int(word_count_raw)
    except ValueError:
        return None
    # The data format stores the word list as one colon-separated field when
    # present. A zero-word synset has no word-list field.
    if word_count > 0:
        if len(fields) < 5:
            return None
        words = fields[3].split(":")
    else:
        words = []
    # Definitions and examples are separated by a colon immediately before
    # the quoted example in this corpus.
    definition, example = gloss.strip(), ""
    split = re.split(r':(?=\s*\")', gloss.strip(), maxsplit=1)
    if len(split) == 2:
        definition, example = split[0].strip(), split[1].strip().strip('"')
    return {
        "id": offset,
        "pos": POS.get(pos_code, f"unknown-{pos_code}"),
        "pos_code": pos_code,
        "words": [w.replace("_", " ") for w in words if w],
        "definition": definition,
        "example": example,
        "source": "Hindi WordNet (IIT Bombay)",
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zipfile", help="Path to HindiWN_1_5.zip")
    ap.add_argument("-o", "--output", default="hindi-wordnet.json")
    args = ap.parse_args()
    records = []
    with zipfile.ZipFile(args.zipfile) as zf:
        candidates = [n for n in zf.namelist() if n.endswith("/database/data_txt")]
        if not candidates:
            raise SystemExit("Could not find database/data_txt in the ZIP")
        raw = zf.read(candidates[0]).decode("utf-8-sig")
    for line in raw.splitlines():
        item = parse_line(line)
        if item and item["words"]:
            records.append(item)
    records.sort(key=lambda x: x["id"])
    out = {
        "metadata": {
            "name": "Hindi WordNet",
            "creator": "CFILT, IIT Bombay",
            "source_version_in_readme": "1.4",
            "archive_name": "HindiWN_1_5.zip",
            "record_type": "synset",
            "record_count": len(records),
            "data_license": "GNU Free Documentation License (GNU FDL)",
            "license_url": "https://www.gnu.org/licenses/fdl-1.3.html",
            "attribution": "Hindi WordNet, CFILT, IIT Bombay",
        },
        "synsets": records,
    }
    Path(args.output).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {len(records):,} synsets to {args.output}")
    print(f"File size: {Path(args.output).stat().st_size:,} bytes")

if __name__ == "__main__":
    main()
