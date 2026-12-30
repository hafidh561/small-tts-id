"""CLI entry point: compile hand-built Indonesian weights and pack into tts.py."""

import ast
import importlib
from pathlib import Path

from .acoustics import PHONES, build_acoustic_matrix_a, build_basis_matrices, indonesian_phoneme_specs
from .prosody import build_prosody_matrix_h
from .rans import rans_encode

ROOT = Path(__file__).resolve().parents[1]


def _replace_weight_assignment(tts_path: Path, assignment: str) -> None:
    source = tts_path.read_text()
    (node,) = (
        stmt
        for stmt in ast.parse(source).body
        if isinstance(stmt, ast.Assign)
        and isinstance(stmt.value, ast.Call)
        and isinstance(stmt.value.func, ast.Name)
        and stmt.value.func.id == "unpack"
    )
    lines = source.splitlines(keepends=True)
    lines[node.lineno - 1 : node.end_lineno] = [assignment + "\n"]
    tts_path.write_text("".join(lines))


def _report_reconstruction_mae(tts_mod) -> list[str]:
    specs = indonesian_phoneme_specs()
    errs = []
    for ch in ("A", "i", "u", "e", "@", "o", "s", "m"):
        idx = PHONES.index(ch)
        _, x_pred, _ = tts_mod.spectrum(ch, 0.5, 0, tts_mod.predict(0, idx, 0, 0, 0, 0, 0, 0.0))
        x_tgt = specs[ch][1]
        mae_db = sum(abs(a - b) for a, b in zip(x_pred, x_tgt, strict=True)) / 40.0 * 6.0206
        errs.append(f"{ch}:{mae_db:.2f}")
    return errs


def _sync_js_weights(js_path: Path, data: str, freq: list[int]) -> None:
    if not js_path.exists():
        return
    src = js_path.read_text()
    begin = "// WEIGHTS_BEGIN\n"
    end = "  // WEIGHTS_END"
    i, j = src.index(begin) + len(begin), src.index(end)
    chunks = [f'    "{data[k : k + 120]}"' for k in range(0, len(data), 120)]
    block = "  const [A, U, O, H] = unpack(\n" + " +\n".join(chunks) + ",\n    " + str(freq) + "\n  );\n"
    js_path.write_text(src[:i] + block + src[j:])


def compile_and_pack() -> None:
    u_mat, o_mat, centers = build_basis_matrices()
    a_mat = build_acoustic_matrix_a(o_mat, centers)
    h_mat = build_prosody_matrix_h()
    weights = [a_mat, u_mat, o_mat, h_mat]

    assignment = rans_encode(weights)

    import tts

    args = ast.parse(assignment).body[0].value.args
    data_bytes, freq = (ast.literal_eval(arg) for arg in args)
    decoded = tts.unpack(data_bytes, freq)
    if decoded != weights:
        raise RuntimeError("rANS round-trip mismatch")

    tts_path = ROOT / "tts.py"
    _replace_weight_assignment(tts_path, assignment)
    _sync_js_weights(ROOT / "docs" / "tts.js", data_bytes.decode("ascii"), freq)

    importlib.reload(tts)
    errs = _report_reconstruction_mae(tts)
    non_zero = sum(1 for mat in weights for row in mat for v in row if v != 0)
    total = sum(len(row) for mat in weights for row in mat)
    print(f"Compiled {total} hand-built weights ({non_zero} non-zero, {100 * non_zero / total:.1f}% dense)")
    print(f"Packed into {tts_path.name}: {tts_path.stat().st_size} bytes")
    print("Spectral reconstruction MAE (dB):", ", ".join(errs))


if __name__ == "__main__":
    compile_and_pack()
