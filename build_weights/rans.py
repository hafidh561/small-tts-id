"""Base-92 rANS encoder matching tts.unpack."""

ALPHABET = "".join(chr(i) for i in range(33, 127) if i not in (34, 92))
TOTAL = 4096


def _build_frequency_table(symbols: list[int]) -> tuple[list[int], list[int]]:
    counts = [0] * 63
    for s in symbols:
        counts[s] += 1

    total_syms = len(symbols)
    target = [1.0 + c * (TOTAL - 63) / total_syms for c in counts]
    freq = [int(t) for t in target]
    rem = TOTAL - sum(freq)
    for idx in sorted(range(63), key=lambda i: freq[i] - target[i])[:rem]:
        freq[idx] += 1

    start: list[int] = []
    acc = 0
    for f in freq:
        start.append(acc)
        acc += f
    return freq, start


def rans_encode(weights: list[list[list[int]]]) -> str:
    """Encode the four integer matrices into a Python assignment using base-92 rANS."""
    values = [v for mat in weights for row in mat for v in row]
    symbols = [v + 31 for v in values]
    freq, start = _build_frequency_table(symbols)

    state = 1 << 24
    digits: list[str] = []

    def emit(x: int) -> int:
        x, d = divmod(x, len(ALPHABET))
        digits.append(ALPHABET[d])
        return x

    for sym in reversed(symbols):
        width = freq[sym]
        while state >= TOTAL * len(ALPHABET) * width:
            state = emit(state)
        block, offset = divmod(state, width)
        state = block * TOTAL + offset + start[sym]
    while state:
        state = emit(state)

    data = "".join(reversed(digits))
    chunks = [f' b"{data[i : i + 120]}"' for i in range(0, len(data), 120)]
    return "A,U,O,H = unpack(\n" + "\n".join(chunks) + ",\n " + str(freq) + ")"
