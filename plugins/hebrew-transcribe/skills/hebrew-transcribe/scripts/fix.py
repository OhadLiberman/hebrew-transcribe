#!/usr/bin/env python3
"""Proofreading helpers for a transcription work folder.

Folder layout for one recording (WORK = <out>/<name>):
    raw/CCC.txt     output of transcribe.py (never edited)
    clean/CCC.txt   raw + fixed dictionary corrections        (fix.py dict)
    fixes/CCC.json  per-chunk corrections written by Claude     (by hand / by Claude)
    final/CCC.txt   clean + per-chunk corrections               (fix.py chunk)
    transcript.txt  all chunks merged (final if present, else clean)  (fix.py merge)

Corrections are JSON lists of [old, new] pairs, applied as exact text
replacements (all occurrences), in order.

Usage:
    python fix.py dict  WORK [--dict FILE ...]   # default: all files in ../dictionaries
    python fix.py chunk WORK CCC                 # apply fixes/CCC.json to clean/CCC.txt
    python fix.py merge WORK
    python fix.py status WORK
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DICT_DIR = os.path.join(HERE, "..", "dictionaries")


def load_pairs(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict):  # allow {"_comment": ..., "fixes": [...]}
        data = data.get("fixes", [])
    pairs = []
    for item in data:
        if isinstance(item, list) and len(item) == 2 and item[0]:
            pairs.append((item[0], item[1]))
    return pairs


def apply(text, pairs):
    missing = []
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
        else:
            missing.append(old)
    return text, missing


def chunk_ids(work, sub):
    return sorted(os.path.splitext(os.path.basename(p))[0]
                  for p in glob.glob(os.path.join(work, sub, "*.txt")))


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def cmd_dict(args):
    dicts = args.dict or sorted(glob.glob(os.path.join(DEFAULT_DICT_DIR, "*.json")))
    pairs = []
    for d in dicts:
        pairs += load_pairs(d)
    print(f"{len(pairs)} dictionary corrections from {len(dicts)} file(s)")
    for cid in chunk_ids(args.work, "raw"):
        text, _ = apply(read(os.path.join(args.work, "raw", cid + ".txt")), pairs)
        write(os.path.join(args.work, "clean", cid + ".txt"), text)
    print(f"clean/: {len(chunk_ids(args.work, 'clean'))} chunk(s)")


def cmd_chunk(args):
    src = os.path.join(args.work, "clean", args.cid + ".txt")
    if not os.path.exists(src):
        sys.exit(f"missing {src} - run 'fix.py dict' first")
    fx = os.path.join(args.work, "fixes", args.cid + ".json")
    pairs = load_pairs(fx) if os.path.exists(fx) else []
    text, missing = apply(read(src), pairs)
    for m in missing:
        print(f"NOT FOUND: {m}")
    write(os.path.join(args.work, "final", args.cid + ".txt"), text)
    print(f"{args.cid}: applied {len(pairs) - len(missing)} of {len(pairs)}")


def cmd_merge(args):
    parts = []
    ids = chunk_ids(args.work, "clean") or chunk_ids(args.work, "raw")
    for cid in ids:
        for sub in ("final", "clean", "raw"):
            p = os.path.join(args.work, sub, cid + ".txt")
            if os.path.exists(p):
                parts.append(read(p).strip())
                break
    write(os.path.join(args.work, "transcript.txt"), "\n".join(parts) + "\n")
    print(f"transcript.txt written from {len(parts)} chunk(s)")


def cmd_status(args):
    raw = chunk_ids(args.work, "raw")
    final = set(chunk_ids(args.work, "final"))
    todo = [c for c in raw if c not in final]
    print(f"raw: {len(raw)}  proofread: {len(final)}  remaining: {' '.join(todo) or '-'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("dict"); p.add_argument("work"); p.add_argument("--dict", action="append")
    p.set_defaults(func=cmd_dict)
    p = sp.add_parser("chunk"); p.add_argument("work"); p.add_argument("cid")
    p.set_defaults(func=cmd_chunk)
    p = sp.add_parser("merge"); p.add_argument("work"); p.set_defaults(func=cmd_merge)
    p = sp.add_parser("status"); p.add_argument("work"); p.set_defaults(func=cmd_status)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
