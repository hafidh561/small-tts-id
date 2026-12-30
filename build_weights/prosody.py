"""Indonesian syllable-timed prosody weight compiler (matrix H, 141x18)."""

import math

from .acoustics import PHONES, clamp_int, safe_atanh

DUR_FRAMES: dict[str, int] = {
    " ": 10,
    "A": 18,
    "a": 18,
    "V": 18,
    "i": 17,
    "I": 15,
    "u": 17,
    "U": 15,
    "e": 17,
    "E": 17,
    "o": 17,
    "O": 17,
    "@": 11,
    "R": 11,
    "Y": 23,
    "W": 23,
    "Q": 23,
    "r": 7,
    "l": 12,
    "w": 12,
    "y": 12,
    "m": 13,
    "n": 12,
    "N": 14,
    "p": 12,
    "t": 12,
    "k": 12,
    "b": 11,
    "d": 11,
    "g": 11,
    "B": 15,
    "C": 14,
    "s": 16,
    "S": 16,
    "f": 14,
    "T": 14,
    "h": 12,
    "z": 14,
    "Z": 14,
    "v": 13,
    "D": 13,
}


def build_prosody_matrix_h() -> list[list[int]]:
    """Compile H (141x18) analytically for Indonesian syllable-timed prosody."""
    h_mat = [[0] * 18 for _ in range(141)]

    # Output projection weights (logdur, pitch_start, pitch_end)
    h_mat[138][0], h_mat[138][1], h_mat[138][2] = 31, 10, 5
    h_mat[139][3], h_mat[139][4], h_mat[139][5], h_mat[139][8] = 18, 18, 8, 4
    h_mat[140][3], h_mat[140][6], h_mat[140][7], h_mat[140][5], h_mat[140][8] = 16, -14, 28, 6, 4

    for idx, ch in enumerate(PHONES):
        target_n = DUR_FRAMES.get(ch, 13)
        logdur = 1.7 * math.log2(max(target_n - 1.5, 4.0) / 16.0)
        h0_val = logdur / (31.0 / 16.0)
        h_mat[idx][0] = clamp_int(safe_atanh(h0_val, cap=0.90) * 16.0, 31)
        if ch in "iuIwy":
            h_mat[idx][8] = 10
        elif ch in "AaV":
            h_mat[idx][8] = -5

    # Context circuits (phrase-final lengthening, prominence, declination, question rise)
    context_wiring = [
        (9, 1, 10),
        (10, 1, 8),
        (13, 1, 4),
        (5, 2, 10),
        (4, 2, -8),
        (14, 3, 14),
        (7, 3, -14),
        (8, 3, 6),
        (12, 4, 20),
        (12, 7, 28),
        (5, 5, 12),
        (4, 5, -8),
        (0, 5, 4),
        (10, 6, 12),
        (9, 6, 8),
        (11, 6, -16),
    ]
    for g_idx, unit, weight in context_wiring:
        h_mat[123 + g_idx][unit] = weight

    return h_mat
