#!/usr/bin/env python3
"""Transcribe Hebrew audio/video files with faster-whisper (ivrit.ai model).

Each input file is decoded as a stream and split into fixed-length chunks
(10 minutes by default), so memory use stays low even for very long
recordings. Each chunk is written to its own text file, one line per segment
with a timestamp:

    <out>/<name>/raw/000.txt   ->   [00:00:00] text...

Chunks that already exist are skipped, so an interrupted run can simply be
started again and it will continue where it stopped.

Usage:
    python transcribe.py INPUT [INPUT ...] --out WORKDIR [options]

INPUT can be an audio/video file or a folder (all media files inside it).
"""
import argparse
import os
import sys
import time

import numpy as np

MEDIA_EXT = {".mp3", ".mp4", ".m4a", ".wav", ".ogg", ".opus", ".flac", ".aac",
             ".webm", ".mkv", ".mov", ".avi", ".wma", ".mpeg", ".mpga"}
SR = 16000


def find_inputs(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                full = os.path.join(p, name)
                if os.path.isfile(full) and os.path.splitext(name)[1].lower() in MEDIA_EXT:
                    files.append(full)
        elif os.path.isfile(p):
            files.append(p)
        else:
            print(f"WARNING: not found: {p}", file=sys.stderr)
    return files


def iter_chunks(path, seconds):
    """Yield (index, float32 mono 16 kHz numpy array) per chunk, streaming."""
    import av

    target = int(seconds * SR)
    container = av.open(path)
    stream = container.streams.audio[0]
    resampler = av.AudioResampler(format="s16", layout="mono", rate=SR)
    buf, n, idx = [], 0, 0

    def frames():
        for frame in container.decode(stream):
            yield from resampler.resample(frame)
        yield from resampler.resample(None)  # flush

    for f in frames():
        a = f.to_ndarray().reshape(-1)
        buf.append(a)
        n += a.size
        while n >= target:
            allb = np.concatenate(buf)
            yield idx, allb[:target].astype(np.float32) / 32768.0
            idx += 1
            rest = allb[target:]
            buf, n = [rest], rest.size
    if n > SR // 2:  # ignore a trailing fragment shorter than half a second
        yield idx, np.concatenate(buf).astype(np.float32) / 32768.0
    container.close()


def ts(sec):
    sec = int(sec)
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True, help="work folder for results")
    ap.add_argument("--model", default="ivrit-ai/whisper-large-v3-turbo-ct2",
                    help="Hugging Face model id or local folder (default: ivrit.ai Hebrew turbo)")
    ap.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"])
    ap.add_argument("--compute-type", default=None,
                    help="default: float16 on cuda, int8 on cpu")
    ap.add_argument("--threads", type=int, default=0, help="CPU threads (0 = automatic)")
    ap.add_argument("--beam", type=int, default=1, help="beam size (1 = fastest, 5 = slightly more accurate)")
    ap.add_argument("--chunk", type=int, default=600, help="chunk length in seconds (default 600)")
    ap.add_argument("--language", default="he")
    args = ap.parse_args()

    files = find_inputs(args.inputs)
    if not files:
        sys.exit("No media files found.")

    from faster_whisper import WhisperModel

    device = args.device
    if device == "auto":
        try:
            import ctranslate2
            device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:
            device = "cpu"
    compute = args.compute_type or ("float16" if device == "cuda" else "int8")
    print(f"Loading model {args.model} on {device} ({compute}) ...", flush=True)
    model = WhisperModel(args.model, device=device, compute_type=compute, cpu_threads=args.threads)

    for path in files:
        name = os.path.splitext(os.path.basename(path))[0]
        raw_dir = os.path.join(args.out, name, "raw")
        os.makedirs(raw_dir, exist_ok=True)
        print(f"=== {name}", flush=True)
        for idx, audio in iter_chunks(path, args.chunk):
            out_file = os.path.join(raw_dir, f"{idx:03d}.txt")
            if os.path.exists(out_file):
                print(f"{name} {idx:03d} already done, skipping", flush=True)
                continue
            offset = idx * args.chunk
            t0 = time.time()
            segments, _ = model.transcribe(
                audio, language=args.language, beam_size=args.beam,
                vad_filter=True, vad_parameters={"min_silence_duration_ms": 700},
            )
            lines = [f"[{ts(offset + s.start)}] {s.text.strip()}" for s in segments if s.text.strip()]
            tmp = out_file + ".part"
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            os.replace(tmp, out_file)
            dur = audio.size / SR
            print(f"{name} {idx:03d}: {dur:.0f}s audio in {time.time() - t0:.0f}s", flush=True)
        print(f"DONE {name}", flush=True)


if __name__ == "__main__":
    main()
