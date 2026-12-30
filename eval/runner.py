"""Unified CLI runner for Indonesian TTS evaluation suites.

Usage:
    python3 -m eval.runner --suite 100
    python3 -m eval.runner --suite nusantara --individual
"""

import argparse
import re
import wave
from pathlib import Path

import numpy as np

import tts

ROOT = Path(__file__).resolve().parents[1]
SUITES = {
    "100": ROOT / "eval" / "sentences_100.txt",
    "nusantara": ROOT / "eval" / "sentences_nusantara.txt",
}


def load_sentences(path: Path) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    group = "default"
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            group = line[2:]
        else:
            items.append((group, line))
    return items


def slug(text: str) -> str:
    return "_".join(re.findall(r"[a-z0-9]+", text.lower())[:4])


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm)


def _count_phones(text: str, oov_e: set[tuple[str, str]]) -> int:
    total = 0
    for ws, _ in tts.phrases(text):
        for w in ws:
            ph = tts.read(w)
            total += len(ph)
            if "e" in w and w not in tts.words:
                oov_e.add((w, ph))
    return total


def _print_summary(name: str, items: list[tuple[str, str]], rows: list[tuple], oov_count: int) -> None:
    print(f"=== SUITE: {name} ({len(items)} sentences) ===")
    for group in dict.fromkeys(g for g, _ in items):
        vals = np.array([r[1:] for r in rows if r[0] == group], dtype=np.float64)
        dur_m, rms_m, clip_s, rate_m = vals[:, 0].mean(), vals[:, 1].mean(), int(vals[:, 2].sum()), vals[:, 3].mean()
        print(
            f"{group[:46]:46s} | n={len(vals):2d} | dur={dur_m:4.2f}s | "
            f"rms={rms_m:.3f} | clip={clip_s} | ph/s={rate_m:4.1f}"
        )
    all_vals = np.array([r[1:] for r in rows], dtype=np.float64)
    print(
        f"Total audio: {all_vals[:, 0].sum():.1f}s | "
        f"clipping: {int(all_vals[:, 2].sum())}/{len(rows)} | OOV 'e' words: {oov_count}"
    )


def run_suite(name: str, individual: bool, out_dir: Path) -> None:
    items = load_sentences(SUITES[name])
    rows = []
    oov_e: set[tuple[str, str]] = set()

    for idx, (group, text) in enumerate(items, 1):
        n_phones = _count_phones(text, oov_e)
        pcm = tts.speak(text)
        arr = np.frombuffer(pcm, "<i2").astype(np.float32) / 32768.0
        dur = len(arr) / 16000.0
        rms = float(np.sqrt(np.mean(arr**2)))
        clipped = int(np.any(np.abs(arr) >= 0.99))
        rows.append((group, dur, rms, clipped, n_phones / max(dur, 0.1)))
        if individual:
            write_wav(out_dir / f"{idx:02d}_{slug(text)}.wav", pcm)

    _print_summary(name, items, rows, len(oov_e))
    if individual:
        print(f"Saved {len(items)} WAV files to {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=sorted(SUITES), default="nusantara")
    parser.add_argument("--individual", action="store_true", help="Write one WAV per sentence to outputs/<suite>/")
    args = parser.parse_args()
    run_suite(args.suite, args.individual, ROOT / "outputs" / args.suite)


if __name__ == "__main__":
    main()
