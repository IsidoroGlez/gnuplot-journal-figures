#!/usr/bin/env python3
"""Check a colour palette for colour-blind and grayscale readers, and generate core/palette.gpt.

For each colour the palette is shown as seen in normal vision, in grayscale and with
protanopia, deuteranopia and tritanopia (Vienot-Brettel-Mollon dichromat model), together
with the matrix of colour differences (Delta E) between every pair. The same variants are what
`core/palette.gpt` stores for PALETTE = 0..4, so the file is generated from here:

    python3 tools/palette_check/palette_check.py --gpt core/palette.gpt

Examples:
    palette_check.py                               # check the default palette
    palette_check.py --colors "#000000,#E69F00,#56B4E9" --png out/ --json out/report.json
    palette_check.py --check --min-de 10           # exit status 1 if two colours are too close
    palette_check.py --de 2000                     # use CIEDE2000 instead of CIE76

Needs numpy; matplotlib only for --png / --show.
"""
import argparse
import json
import math
import sys

import numpy as np

# Default palette: Okabe-Ito (colour-blind friendly) with the original yellow replaced by
# WINE 0x882255 (from Paul Tol's "muted" palette): yellow has very little contrast on white
# (WCAG ~1.3) and is the worst separated colour under colour blindness. These are c1..c8 of
# core/palette.gpt; c9 (white) is added by the generator because it is only meant for use over
# other colours.
DEFAULT_PALETTE = [
    ("BLACK", (0x00, 0x00, 0x00)),           # c1
    ("ORANGE", (0xE6, 0x9F, 0x00)),          # c2
    ("SKY BLUE", (0x56, 0xB4, 0xE9)),        # c3
    ("BLUISH GREEN", (0x00, 0x9E, 0x73)),    # c4
    ("WINE", (0x88, 0x22, 0x55)),            # c5 (Okabe-Ito yellow in the original)
    ("BLUE", (0x00, 0x72, 0xB2)),            # c6
    ("VERMILION", (0xD5, 0x5E, 0x00)),       # c7
    ("REDDISH PURPLE", (0xCC, 0x79, 0xA7)),  # c8
]

# Order = value of PALETTE in core/palette.gpt
VARIANTS = ["normal", "gray", "protan", "deutan", "tritan"]
GPT_LABELS = {"normal": "", "gray": " # GRAYSCALE", "protan": " # PROTANOPIA",
              "deutan": " # DEUTERANOPIA", "tritan": " # TRITANOPIA"}

GAMMA = 2.4
# sRGB (D65) -> XYZ and XYZ <-> LMS, as in https://mk.bcgsc.ca/colorblind/math.mhtml
RGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                       [0.2126729, 0.7151522, 0.0721750],
                       [0.0193339, 0.1191920, 0.9503041]])
XYZ_TO_LMS = np.array([[0.4002, 0.7076, -0.0808],
                       [-0.2263, 1.1653, 0.0457],
                       [0.0, 0.0, 0.9182]])
LMS_TO_XYZ = np.array([[1.8600666, -1.1294801, 0.2198983],
                       [0.3612229, 0.6388043, 0.0],
                       [0.0, 0.0, 1.089087]])
XYZ_TO_RGB = np.array([[3.24045484, -1.5371389, -0.49853155],
                       [-0.96926639, 1.8760109, 0.04155608],
                       [0.05564342, -0.2040259, 1.05722516]])
# Dichromat projections in LMS space
DICHROMAT = {
    "protan": np.array([[0.0, 1.05118294, -0.05116099], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]),
    "deutan": np.array([[1.0, 0.0, 0.0], [0.9513092, 0.0, 0.04866992], [0.0, 0.0, 1.0]]),
    "tritan": np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [-0.86744736, 1.86727089, 0.0]]),
}
D65 = np.array([0.95047, 1.0, 1.08883])


# --- colour conversions -------------------------------------------------------------------

def parse_hex(text):
    """'#RRGGBB' or 'RRGGBB' -> (r, g, b)."""
    t = text.strip().lstrip("#")
    if len(t) != 6:
        raise ValueError(f"not a #RRGGBB colour: {text!r}")
    return tuple(int(t[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def _decode(rgb):
    """sRGB 0-255 -> linear RGB 0-1."""
    c = np.array(rgb, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** GAMMA)


def _encode(lin):
    """Linear RGB 0-1 -> sRGB 0-255 (truncated, as the stored palette.gpt values were made)."""
    c = np.clip(lin, 0.0, 1.0)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1.0 / GAMMA) - 0.055)
    return tuple(int(v * 255.0) for v in c)


def to_gray(rgb):
    g = int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])
    return (g, g, g)


def simulate_dichromat(rgb, kind):
    lms = XYZ_TO_LMS @ (RGB_TO_XYZ @ _decode(rgb))
    return _encode(XYZ_TO_RGB @ (LMS_TO_XYZ @ (DICHROMAT[kind] @ lms)))


def variant(colors, name):
    """The palette as seen in `name` (one of VARIANTS)."""
    if name == "normal":
        return [tuple(c) for c in colors]
    if name == "gray":
        return [to_gray(c) for c in colors]
    return [simulate_dichromat(c, name) for c in colors]


def rgb_to_lab(rgb):
    xyz = (RGB_TO_XYZ @ _decode(rgb)) / D65
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16.0 / 116.0)
    return (116.0 * f[1] - 16.0, 500.0 * (f[0] - f[1]), 200.0 * (f[1] - f[2]))


# --- colour differences ---------------------------------------------------------------------

def delta_e76(lab1, lab2):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(lab1, lab2)))


def delta_e2000(lab1, lab2):
    """CIEDE2000 (Sharma, Wu, Dalal 2005)."""
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    Cb = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360 if (b1 or a1p) else 0.0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360 if (b2 or a2p) else 0.0
    dLp, dCp = L2 - L1, C2p - C1p
    if C1p * C2p == 0:
        dhp = 0.0
    else:
        dhp = h2p - h1p
        dhp = dhp - 360 if dhp > 180 else dhp + 360 if dhp < -180 else dhp
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbp = (h1p + h2p) / 2
    else:
        hbp = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hbp - 30)) + 0.24 * math.cos(math.radians(2 * hbp))
         + 0.32 * math.cos(math.radians(3 * hbp + 6)) - 0.20 * math.cos(math.radians(4 * hbp - 63)))
    dtheta = 30 * math.exp(-(((hbp - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / math.sqrt(20 + (Lbp - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cbp, 1 + 0.015 * Cbp * T
    Rt = -math.sin(math.radians(2 * dtheta)) * Rc
    return math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2
                     + Rt * (dCp / Sc) * (dHp / Sh))


METHODS = {"76": delta_e76, "2000": delta_e2000}


def delta_e_matrix(colors, method="76"):
    fn = METHODS[method]
    labs = [rgb_to_lab(c) for c in colors]
    n = len(labs)
    m = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            m[i, j] = m[j, i] = fn(labs[i], labs[j])
    return m


# --- analysis and output ----------------------------------------------------------------------

def analyze(colors, method="76", min_de=10.0):
    """Per variant: simulated colours, Delta E matrix, smallest difference and the pairs below min_de."""
    result = {}
    for name in VARIANTS:
        seen = variant(colors, name)
        m = delta_e_matrix(seen, method)
        n = len(seen)
        pairs = sorted((float(m[i, j]), i + 1, j + 1) for i in range(n) for j in range(i + 1, n))
        result[name] = {
            "colors": [to_hex(c) for c in seen],
            "matrix": m.round(3).tolist(),
            "min_de": round(pairs[0][0], 3) if pairs else None,
            "pairs_below": [[f"c{i}", f"c{j}", round(d, 3)] for d, i, j in pairs if d < min_de],
        }
    return result


def gpt_text(names, colors):
    """Contents of core/palette.gpt: colorSet/colorGet helpers and one block per PALETTE value."""
    out = ["############################",
           "# ColorBlind friendly palette",
           "# GENERATED by tools/palette_check/palette_check.py --gpt; edit the palette there.",
           "############################",
           'colorSet(name, rgb) = sprintf("color_\\%s = \\%d", name, rgb)',
           'colorGet(name) = value(sprintf("color_\\%s", name))',
           ""]
    white = len(colors) + 1
    for k, name in enumerate(VARIANTS):
        out.append(f"if (PALETTE == {k} ){{{GPT_LABELS[name]}")
        for i, c in enumerate(variant(colors, name), start=1):
            label = names[i - 1] if i - 1 < len(names) and names[i - 1] else ""
            out.append(f'   eval colorSet("c{i}", 0x{c[0]:02X}{c[1]:02X}{c[2]:02X})'
                       + (f"  # {label}" if label else ""))
        out.append(f'   eval colorSet("c{white}", 0xFFFFFF)  # WHITE (only use over other colors!!)')
        out.append("}")
    return "\n".join(out) + "\n"


def _font_color(de):
    return "red" if de < 1 else "orange" if de < 2 else "black" if de < 10 else "green"


def plot_variant(colors, matrix, title, path=None, show=False):
    """One figure: the colours on top, then one row of Delta E per colour."""
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(colors)
    fig, ax = plt.subplots(n + 1, 1, figsize=(n * 2, (n + 1) * 2))
    ax[0].set_title(title)
    for k, a in enumerate(ax):
        a.axis("off")
        a.set_xlim(0, n)
        a.set_ylim(0, 1)
        a.set_aspect("equal")
        for idx, rgb in enumerate(colors):
            if k == 0:
                a.add_patch(plt.Rectangle((idx, 0), 1, 1, color=to_hex(rgb)))
                a.text(idx + 0.5, 0.5, f"{rgb}\n{to_hex(rgb)}", ha="center", va="center", fontsize=8,
                       color="black" if sum(rgb) > 400 else "white")
            else:
                a.add_patch(plt.Rectangle((idx, 0), 1, 1, color="#FFFFFF"))
                a.text(idx + 0.5, 0.5, f"{matrix[k - 1][idx]:.2f}", ha="center", va="center",
                       fontsize=14, color=_font_color(matrix[k - 1][idx]))
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=100)
    if not show:
        plt.close(fig)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("--colors", help='comma-separated #RRGGBB list (default: the repository palette)')
    p.add_argument("--de", choices=sorted(METHODS), default="76", help="colour difference: CIE76 or CIEDE2000")
    p.add_argument("--min-de", type=float, default=10.0, help="smallest acceptable difference between two colours")
    p.add_argument("--check", action="store_true",
                   help="exit with status 1 if two colours are closer than --min-de in normal vision, "
                        "protanopia, deuteranopia or tritanopia")
    p.add_argument("--check-gray", action="store_true", help="include the grayscale variant in --check")
    p.add_argument("--json", metavar="FILE", help="write the full report as JSON")
    p.add_argument("--png", metavar="DIR", help="write one PNG per variant into DIR")
    p.add_argument("--show", action="store_true", help="open one window per variant")
    p.add_argument("--gpt", metavar="FILE", help="write the gnuplot palette file (core/palette.gpt)")
    args = p.parse_args(argv)

    if args.colors:
        palette = [("", parse_hex(c)) for c in args.colors.split(",") if c.strip()]
    else:
        palette = DEFAULT_PALETTE
    names = [n for n, _ in palette]
    colors = [c for _, c in palette]

    report = analyze(colors, args.de, args.min_de)
    method = "CIE76" if args.de == "76" else "CIEDE2000"
    print(f"{len(colors)} colours, difference = {method}, threshold {args.min_de:g}")
    for name in VARIANTS:
        r = report[name]
        pairs = ", ".join(f"{a}-{b} {d:.1f}" for a, b, d in r["pairs_below"]) or "none"
        print(f"  {name:7s} min {r['min_de']:6.1f}   pairs below threshold: {pairs}")

    if args.json:
        with open(args.json, "w") as f:
            json.dump({"method": method, "min_de_threshold": args.min_de,
                       "palette": [{"name": n, "hex": to_hex(c)} for n, c in palette],
                       "variants": report}, f, indent=2)
    if args.gpt:
        with open(args.gpt, "w") as f:
            f.write(gpt_text(names, colors))
    if args.png or args.show:
        import os
        if args.png:
            os.makedirs(args.png, exist_ok=True)
        for name in VARIANTS:
            seen = variant(colors, name)
            plot_variant(seen, report[name]["matrix"], name,
                         os.path.join(args.png, f"{name}.png") if args.png else None, args.show)
        if args.show:
            import matplotlib.pyplot as plt
            plt.show()

    if args.check:
        checked = [v for v in VARIANTS if v != "gray" or args.check_gray]
        bad = [v for v in checked if report[v]["pairs_below"]]
        if bad:
            print("FAIL: colours too close in: " + ", ".join(bad), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
