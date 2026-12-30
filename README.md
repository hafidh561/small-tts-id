# small-tts-id

Offline Indonesian text-to-speech in one Python file ([tts.py](tts.py), ~14.6 KiB including weights).
Runs completely offline with **zero `import` statements** and **zero training** — all 15,178 weights are analytically hand-built from Indonesian acoustic phonetics and prosody physics.

```sh
echo 'Hujan sudah berhenti, dan matahari mulai bersinar kembali.' | python3 -I -S tts.py
```

Listen to the [sample](sample.wav). The command writes `voice.wav` (or `voice1.wav`, `voice2.wav`, etc. if it already exists). Run `python3 tts.py` interactively or `python3 tts.py < story.txt` to read from a file.

From Python, `tts.speak("Halo.")` returns raw 16 kHz mono PCM, signed 16-bit little-endian. The entire recording is buffered in memory, so split long documents by paragraph.

## Live GitHub Pages Demo

Try it directly in your browser (100% client-side, zero dependencies):
**[https://hafidh561.github.io/small-tts-id/](https://hafidh561.github.io/small-tts-id/)**

The demo in [docs/](docs/) (`docs/index.html` + `docs/tts.js`) is a bit-exact JavaScript port of `tts.py` with the same rANS-packed weights.

## Project Structure

```text
small-tts-id/
├── tts.py                       # Standalone Indonesian TTS runtime (0 imports, ~14.6 KiB)
├── sample.wav                   # Default Indonesian audio sample
├── docs/                        # GitHub Pages live browser demo (100% client-side JS)
│   ├── index.html               # Interactive web UI with presets, WAV download & G2P preview
│   └── tts.js                   # 1:1 pure-JS port of tts.py (auto-synced by compiler)
├── tests/
│   └── test_tts.py              # Unit tests (G2P, weights, audio, AST zero-import check)
├── build_weights/               # Analytical hand-built weight compiler (no training)
│   ├── acoustics.py             # 3-zone Klatt parallel formant physics (matrices A, U, O)
│   ├── prosody.py               # Indonesian syllable-timed prosody circuits (matrix H)
│   ├── rans.py                  # Base-92 rANS entropy coder
│   └── compile.py               # CLI: python3 -m build_weights.compile
├── eval/                        # Evaluation corpora & DSP runner
│   ├── sentences_100.txt        # 100 sentences across 10 phonetic/vowel/accent categories
│   ├── sentences_nusantara.txt  # 60 sentences from Sabang to Merauke
│   └── runner.py                # CLI: python3 -m eval.runner
└── outputs/                     # Generated evaluation audio (gitignored)
```

## How It Works (Hand-Built Weights, No Training)

Inspired by analytical hand-built neural network weights (no gradient descent, no least-squares fitting, no copied pretrained weights), all **15,178 integer weights** (`A` 210x44, `U` 40x44, `O` 41x40, `H` 141x18) are compiled deterministically from domain physics via [build_weights/](build_weights/):

- **Indonesian G2P (`words`, `rules`, `read`)**: Small exception dictionary (distinguishing Indonesian *e-taling* `/e/` vs *e-pepet* `/ə/` and common loanwords), productive affix stripping (`me-/pe-/ber-/ter-/di-/ke-/se-`, `-nya/-lah/-kah/-pun/-kan/-an`), digraphs (`ng, ny, sy, kh, dz`), final diphthongs (`ai, au, oi`), and digit-by-digit reading.
- **Prosody Network (`H`, 6-bit)**: Explicit circuits for Indonesian syllable-timed durations (including short ~35 ms alveolar tap `/ɾ/`), gentle phrase declination, penultimate stress lift, and rising question intonation.
- **Acoustic Network (`A, U, O`, 5-bit)**: Derived via exact `atanh` inversion from a 3-zone Klatt parallel formant resonator model — crisp F1/F2/F3 Indonesian monophthong vowels, dynamic diphthongs (`t`), alveolar tap `/ɾ/` (`t^2`), unaspirated stops (`p, t, k, b, d, g`), antiformant nasals (`m, n, ng`), local coarticulation, and steep high-frequency glottal roll-off above 3.6 kHz — packed with base-92 rANS.
- **Vocoder**: Manual 256-point Radix-2 FFT + minimum-phase real-cepstrum filter driven by a mixed pulse train and Lehmer PRNG noise.

The voice sounds like a classic formant synthesizer. Uncommon loanwords or proper names are best-effort. Digits are read one at a time.

## Testing, Rebuilding & Evaluation

```sh
# Run unit tests (includes AST zero-import and isolated python3 -I -S check)
python3 -m unittest discover -s tests -v

# Recompile all 15,178 hand-built weights into tts.py and docs/tts.js
python3 -m build_weights.compile

# Run evaluation suites (requires numpy)
python3 -m eval.runner --suite 100
python3 -m eval.runner --suite nusantara --individual
```

## Credits

Inference engine architecture and rANS packing format adapted 1:1 from [rockyfellr/small-tts](https://github.com/rockyfellr/small-tts).
