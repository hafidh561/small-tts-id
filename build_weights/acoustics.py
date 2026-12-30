"""Indonesian acoustic phonetics: 3-zone Klatt formants and matrices A, U, O."""

import math

PHONES = " iIeaAOoUuV@REywrlmnNszSZfvTDhpbtdkgYWQBC"
EDGES = [
    *range(0, 3201, 100),
    3500,
    3800,
    4150,
    4600,
    5200,
    5900,
    6700,
    7600,
    8000,
]
FREQS = EDGES[1:41]
TILT = [min((i + 1) * 0.39 + 1.75, 6.3) for i in range(40)]


def clamp_int(x: float, limit: int) -> int:
    return max(-limit, min(limit, round(x)))


def safe_atanh(x: float, cap: float = 0.94) -> float:
    x = max(-cap, min(cap, x))
    return 0.5 * math.log((1.0 + x) / (1.0 - x))


def resonator_amp(f: float, fc: float, bw: float) -> float:
    """2-pole acoustic resonator linear magnitude response (normalized to 1 at fc)."""
    r = f / fc
    q_inv = bw / fc
    denom = math.sqrt((1.0 - r * r) ** 2 + (q_inv * r) ** 2)
    return q_inv / max(denom, 1e-4)


def formant_spectrum(
    formants: list[tuple[float, float, float]],
    zeros: list[tuple[float, float]] = (),
    level: float = 0.7,
    glottal_slope: float = -0.55,
    hi_cut_start_hz: float = 3600.0,
) -> list[float]:
    """3-zone Klatt parallel formant resonator log2 spectrum."""
    spec = []
    for f in FREQS:
        mag = 0.0012
        for fc, bw, amp in formants:
            mag += amp * resonator_amp(f, fc, bw)
        glottal = glottal_slope * math.log2(max(f, 180.0) / 200.0)
        air_cut = -2.2 * max(0.0, (f - hi_cut_start_hz) / 1000.0)
        val = level + math.log2(mag) + glottal + air_cut
        for fz, bz in zeros:
            val -= 1.4 * math.log2(1.0 + 3.0 * resonator_amp(f, fz, bz))
        spec.append(max(-11.0, min(2.6, val)))
    return spec


def noise_spectrum(
    peak_hz: float,
    width_hz: float,
    level: float = -2.0,
    low_cut_hz: float = 1600.0,
) -> list[float]:
    """40-band log2 spectral envelope for fricative or plosive burst noise."""
    spec = []
    for f in FREQS:
        bell = -(((f - peak_hz) / width_hz) ** 2) * 1.4
        low_att = -5.5 * max(0.0, (low_cut_hz - f) / low_cut_hz) ** 1.6
        spec.append(max(-9.5, min(0.5, level + bell + low_att)))
    return spec


def _macro_band_weights(b: int) -> tuple[int, int, int, int]:
    low = 15 if b < 10 else clamp_int(15 * (13 - b) / 3.0, 15) if b < 13 else 0
    mid = 12 if 9 <= b <= 30 else 0
    high = 15 if b >= 26 else clamp_int(15 * (b - 20) / 6.0, 15) if b >= 21 else 0
    return 15, low, mid, high


def build_basis_matrices() -> tuple[list[list[int]], list[list[int]], list[float]]:
    """Construct analytical U (40x44) and O (41x40) spectral reconstruction matrices."""
    u_mat = [[15 if i == k else 0 for i in range(44)] for k in range(40)]
    o_mat = [[0] * 40 for _ in range(41)]
    o_mat[0][:4] = [15, 15, 15, 15]

    centers = [i * 39.0 / 31.0 for i in range(32)]
    for b in range(40):
        for idx, c in enumerate(centers):
            dist = abs(b - c)
            if dist < 1.85:
                o_mat[1 + b][4 + idx] = clamp_int(15.0 * (1.0 - dist / 1.85) ** 0.85, 15)
        o_mat[1 + b][36:40] = list(_macro_band_weights(b))

    return u_mat, o_mat, centers


def encode_spectrum_to_h1_preact(
    voicing: float,
    spec40: list[float],
    o_mat: list[list[int]],
    centers: list[float],
) -> list[float]:
    """Analytically invert O and U to obtain h1 pre-activations."""
    target = [s + t for s, t in zip(spec40, TILT, strict=True)]

    g_global = max(-0.92, min(0.92, sum(target) / 40.0 / 2.2))
    rem = [x - (o_mat[1 + b][36] * 1.7 / 15.0) * g_global for b, x in enumerate(target)]

    g_low = max(-0.92, min(0.92, sum(rem[:10]) / 10.0 / 2.2))
    rem = [x - (o_mat[1 + b][37] * 1.7 / 15.0) * g_low for b, x in enumerate(rem)]

    g_high = max(-0.92, min(0.92, sum(rem[26:]) / 14.0 / 2.2))
    rem = [x - (o_mat[1 + b][39] * 1.7 / 15.0) * g_high for b, x in enumerate(rem)]

    g_mid = max(-0.88, min(0.88, sum(rem[10:26]) / 16.0 / 2.0))
    rem = [x - (o_mat[1 + b][38] * 1.7 / 15.0) * g_mid for b, x in enumerate(rem)]

    local_h2 = []
    for c in centers:
        b0 = int(c)
        b1 = min(39, b0 + 1)
        frac = c - b0
        val = rem[b0] * (1.0 - frac) + rem[b1] * frac
        k_sum = sum(o_mat[1 + round(c)][4:36]) * 1.7 / 15.0
        local_h2.append(val / max(k_sum, 1.0))

    v_h2 = 7.0 * (voicing - 0.5) / (4.0 * 1.7)
    h2 = [v_h2] * 4 + local_h2 + [g_global, g_low, g_mid, g_high]

    pre = [safe_atanh(safe_atanh(v, 0.92) / 1.45, 0.92) / (2.2 / 15.0) for v in h2]
    pre.extend([0.0] * 4)
    return pre


def _mix(s1: list[float], s2: list[float], alpha: float = 0.5) -> list[float]:
    return [a * (1.0 - alpha) + b * alpha for a, b in zip(s1, s2, strict=True)]


def _diff(s_end: list[float], s_start: list[float], scale: float = 0.5) -> list[float]:
    return [(b - a) * scale for a, b in zip(s_start, s_end, strict=True)]


def _vowel_specs() -> dict[str, tuple]:
    v_a = formant_spectrum([(760, 75, 1.05), (1400, 95, 1.15), (2750, 150, 0.55), (3700, 220, 0.16)], level=0.8)
    v_i = formant_spectrum([(300, 55, 0.90), (2450, 100, 1.25), (3150, 150, 0.70), (3850, 220, 0.18)], level=0.7)
    v_ih = formant_spectrum([(400, 65, 0.95), (2100, 100, 1.15), (2950, 150, 0.55), (3800, 220, 0.16)], level=0.7)
    v_u = formant_spectrum([(320, 60, 1.00), (820, 80, 0.95), (2550, 150, 0.35), (3600, 220, 0.12)], level=0.7)
    v_uh = formant_spectrum([(420, 70, 1.00), (980, 90, 1.00), (2600, 150, 0.38), (3650, 220, 0.12)], level=0.7)
    v_e = formant_spectrum([(450, 65, 0.95), (2180, 95, 1.25), (2950, 150, 0.60), (3800, 220, 0.16)], level=0.75)
    v_ax = formant_spectrum([(500, 85, 0.85), (1520, 110, 0.95), (2720, 160, 0.45), (3700, 220, 0.14)], level=0.45)
    v_o = formant_spectrum([(460, 65, 1.00), (900, 85, 1.05), (2620, 150, 0.42), (3650, 220, 0.14)], level=0.75)
    v_ao = formant_spectrum([(560, 75, 1.00), (1020, 90, 1.05), (2680, 150, 0.45), (3650, 220, 0.14)], level=0.75)
    return {
        "A": (0.98, v_a, None, None),
        "a": (0.98, v_a, None, None),
        "V": (0.98, v_a, None, None),
        "i": (0.98, v_i, None, None),
        "I": (0.98, v_ih, None, None),
        "u": (0.98, v_u, None, None),
        "U": (0.98, v_uh, None, None),
        "e": (0.98, v_e, None, None),
        "E": (0.98, v_e, None, None),
        "@": (0.95, v_ax, None, None),
        "R": (0.95, v_ax, None, None),
        "o": (0.98, v_o, None, None),
        "O": (0.98, v_ao, None, None),
        "Y": (0.98, _mix(v_a, v_i), _diff(v_i, v_a, 0.55), None),
        "W": (0.98, _mix(v_a, v_u), _diff(v_u, v_a, 0.55), None),
        "Q": (0.98, _mix(v_o, v_i), _diff(v_i, v_o, 0.55), None),
    }


def _sonorant_specs() -> dict[str, tuple]:
    r_open = formant_spectrum([(430, 80, 0.90), (1620, 115, 0.85), (2600, 175, 0.35)], level=0.2)
    r_tap = formant_spectrum(
        [(280, 85, 0.55), (1550, 170, 0.30)], level=-3.5, glottal_slope=-1.4, hi_cut_start_hz=2000.0
    )
    return {
        "y": (0.96, formant_spectrum([(280, 60, 0.95), (2450, 105, 0.78), (3150, 165, 0.35)], level=0.3), None, None),
        "w": (0.96, formant_spectrum([(310, 65, 0.95), (720, 85, 0.75), (2500, 165, 0.18)], level=0.3), None, None),
        "l": (
            0.95,
            formant_spectrum([(350, 70, 0.95), (1680, 110, 0.65), (2850, 175, 0.30)], zeros=[(2250, 200)], level=0.1),
            None,
            None,
        ),
        "r": (0.88, r_tap, None, _diff(r_open, r_tap, 1.0)),
        "m": (
            0.96,
            formant_spectrum(
                [(270, 65, 1.00), (1150, 160, 0.35), (2450, 200, 0.16)],
                zeros=[(950, 190)],
                level=-0.2,
                glottal_slope=-1.2,
                hi_cut_start_hz=2400.0,
            ),
            None,
            None,
        ),
        "n": (
            0.96,
            formant_spectrum(
                [(280, 65, 1.00), (1550, 160, 0.42), (2650, 200, 0.18)],
                zeros=[(1850, 210)],
                level=-0.2,
                glottal_slope=-1.15,
                hi_cut_start_hz=2600.0,
            ),
            None,
            None,
        ),
        "N": (
            0.96,
            formant_spectrum(
                [(270, 65, 1.00), (1250, 165, 0.32), (2300, 210, 0.15)],
                zeros=[(2900, 260)],
                level=-0.3,
                glottal_slope=-1.25,
                hi_cut_start_hz=2400.0,
            ),
            None,
            None,
        ),
    }


def _obstruent_specs() -> dict[str, tuple]:
    sil = [-11.0] * 40
    vbar = formant_spectrum([(220, 65, 0.85)], level=-1.2, glottal_slope=-2.2, hi_cut_start_hz=800.0)
    b_p = noise_spectrum(1100, 850, level=-2.6, low_cut_hz=350)
    b_t = noise_spectrum(4300, 1600, level=-1.9, low_cut_hz=2000)
    b_k = noise_spectrum(2200, 950, level=-2.0, low_cut_hz=1000)
    f_ch = noise_spectrum(3600, 1450, level=-1.6, low_cut_hz=1900)
    f_jh = [max(a, b) for a, b in zip(vbar, noise_spectrum(3400, 1450, level=-2.0, low_cut_hz=1800), strict=True)]
    f_f = (0.0, noise_spectrum(4200, 2600, level=-3.2, low_cut_hz=1600), None, None)
    f_v = (
        0.75,
        [max(a, b) for a, b in zip(vbar, noise_spectrum(3800, 2400, level=-3.4, low_cut_hz=1600), strict=True)],
        None,
        None,
    )
    return {
        " ": (0.0, sil, None, None),
        "s": (0.0, noise_spectrum(5800, 1700, level=-1.4, low_cut_hz=3400), None, None),
        "S": (0.0, noise_spectrum(3300, 1500, level=-1.6, low_cut_hz=1800), None, None),
        "f": f_f,
        "T": f_f,
        "h": (0.10, noise_spectrum(1900, 1900, level=-3.1, low_cut_hz=600), None, None),
        "z": (
            0.72,
            [max(a, b) for a, b in zip(vbar, noise_spectrum(5600, 1700, level=-2.1, low_cut_hz=3300), strict=True)],
            None,
            None,
        ),
        "Z": (
            0.72,
            [max(a, b) for a, b in zip(vbar, noise_spectrum(3200, 1500, level=-2.3, low_cut_hz=1800), strict=True)],
            None,
            None,
        ),
        "v": f_v,
        "D": f_v,
        "p": (0.0, _mix(sil, b_p, 0.28), _diff(b_p, sil, 0.62), None),
        "t": (0.0, _mix(sil, b_t, 0.28), _diff(b_t, sil, 0.62), None),
        "k": (0.0, _mix(sil, b_k, 0.28), _diff(b_k, sil, 0.62), None),
        "b": (0.85, _mix(vbar, b_p, 0.30), _diff(b_p, vbar, 0.58), None),
        "d": (0.85, _mix(vbar, b_t, 0.30), _diff(b_t, vbar, 0.58), None),
        "g": (0.85, _mix(vbar, b_k, 0.30), _diff(b_k, vbar, 0.58), None),
        "B": (0.0, _mix(sil, f_ch, 0.35), _diff(f_ch, sil, 0.62), None),
        "C": (0.68, _mix(vbar, f_jh, 0.35), _diff(f_jh, vbar, 0.58), None),
    }


def indonesian_phoneme_specs() -> dict[str, tuple]:
    """Return (voicing, center_spec, linear_delta, quad_delta) for all 41 symbols."""
    return {**_vowel_specs(), **_sonorant_specs(), **_obstruent_specs()}


def _encode_dynamics(
    a_mat: list[list[int]],
    idx: int,
    spec: tuple,
    pre_c: list[float],
    o_mat: list[list[int]],
    centers: list[float],
) -> None:
    voicing, center_s, lin_s, quad_s = spec
    if lin_s is not None:
        s_end = [c + d for c, d in zip(center_s, lin_s, strict=True)]
        s_start = [c - d for c, d in zip(center_s, lin_s, strict=True)]
        pre_end = encode_spectrum_to_h1_preact(voicing, s_end, o_mat, centers)
        pre_start = encode_spectrum_to_h1_preact(voicing, s_start, o_mat, centers)
        a_mat[41 + idx] = [clamp_int((e - s) * 0.5, 15) for e, s in zip(pre_end, pre_start, strict=True)]
    if quad_s is not None:
        s_edge = [c + d for c, d in zip(center_s, quad_s, strict=True)]
        pre_edge = encode_spectrum_to_h1_preact(voicing, s_edge, o_mat, centers)
        a_mat[82 + idx] = [clamp_int(e - c, 15) for e, c in zip(pre_edge, pre_c, strict=True)]


def build_acoustic_matrix_a(o_mat: list[list[int]], centers: list[float]) -> list[list[int]]:
    """Compile A (210x44) analytically from phoneme specs and coarticulation loci."""
    a_mat = [[0] * 44 for _ in range(210)]
    specs = indonesian_phoneme_specs()
    base_pre: dict[int, list[float]] = {}

    for idx, ch in enumerate(PHONES):
        voicing, center_s, _, _ = specs[ch]
        pre_c = encode_spectrum_to_h1_preact(voicing, center_s, o_mat, centers)
        base_pre[idx] = pre_c
        a_mat[idx] = [clamp_int(v, 15) for v in pre_c]
        _encode_dynamics(a_mat, idx, specs[ch], pre_c, o_mat, centers)

    for idx, ch in enumerate(PHONES):
        if ch not in " ptkbdgBC":
            pull = [0] * 4 + [clamp_int(v * 0.18, 4) for v in base_pre[idx][4:36]] + [0] * 8
            a_mat[123 + idx] = pull
            a_mat[164 + idx] = pull

    return a_mat
