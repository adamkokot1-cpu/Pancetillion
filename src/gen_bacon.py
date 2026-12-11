"""Generuje symbole SVG bekonu dla każdego tieru: nieregularny kształt, warstwy mięsa/tłuszczu, marmurkowanie."""
import math, random

VB_W, VB_H = 130, 52

TIERS = {
    #          amp  meat       meat_dark  fat        fat_shade  rim        gloss  ragged
    "raw":    (4.5, "#ec7b8a", "#c9505f", "#fbe6e1", "#efc9c3", None,      0.55, 0.08),
    "medium": (6.0, "#d9614a", "#a8392a", "#f8d2b2", "#e9b28c", "#a8492c", 0.35, 0.12),
    "cooked": (7.8, "#a8471f", "#6e2a10", "#eba869", "#c97f40", "#5a240c", 0.28, 0.2),
    "burnt":  (8.8, "#3b2119", "#1c0e0a", "#6b4635", "#4e3125", "#120807", 0.12, 0.3),
}


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def smooth_noise(rng, n, scale):
    """Gładki szum: suma kilku sinusów z losowymi fazami."""
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    fr = [rng.uniform(1.5, 2.5), rng.uniform(3.5, 5.5), rng.uniform(7, 10)]
    return [scale * (0.6 * math.sin(fr[0] * t * 6.28 / n + ph[0]) + 0.3 * math.sin(fr[1] * t * 6.28 / n + ph[1])
                     + 0.1 * math.sin(fr[2] * t * 6.28 / n + ph[2])) for t in range(n)]


def strip(tier, seed):
    amp, meat, meat_d, fat, fat_s, rim, gloss, ragged = TIERS[tier]
    rng = random.Random(seed)
    N = 80
    xs = [8 + (VB_W - 16) * i / (N - 1) for i in range(N)]
    ph1, ph2, ph3 = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    lam1, lam2 = rng.uniform(44, 52), rng.uniform(21, 27)
    cy = [VB_H / 2 + amp * (0.68 * math.sin(6.28 * x / lam1 + ph1) + 0.27 * math.sin(6.28 * x / lam2 + ph2)
                            + 0.05 * math.sin(6.28 * x / 9 + ph3)) for x in xs]
    half = [8.4 + 1.0 * math.sin(6.28 * x / 61 + ph2) for x in xs]
    # falbanki brzegów: drobna fala (mocniejsza im bardziej usmażony) + lekkie postrzępienie
    rip_amp = {"raw": .35, "medium": .6, "cooked": .95, "burnt": 1.2}[tier]
    rp1, rp2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    def sm(v):
        return [(v[max(0, i - 1)] + 2 * v[i] + v[min(len(v) - 1, i + 1)]) / 4 for i in range(len(v))]
    lam_r = rng.uniform(6.5, 8)
    rip_t = sm([rip_amp * math.sin(6.28 * x / lam_r + rp1) * (0.7 + 0.3 * math.sin(x / 9)) + ragged * rng.uniform(-1, 1) for x in xs])
    rip_b = sm([rip_amp * math.sin(6.28 * x / (lam_r * 1.1) + rp2) * (0.7 + 0.3 * math.cos(x / 11)) + ragged * rng.uniform(-1, 1) for x in xs])
    ty = [cy[i] - half[i] - rip_t[i] for i in range(N)]
    by = [cy[i] + half[i] + rip_b[i] for i in range(N)]
    # skośnie ucięte końce
    cut_l, cut_r = rng.uniform(-3, 3), rng.uniform(-3, 3)

    def X(i, frac):
        if i == 0: return xs[0] + cut_l * (1 - 2 * frac)
        if i == N - 1: return xs[-1] + cut_r * (1 - 2 * frac)
        return xs[i]

    def pt(i, frac):
        return X(i, frac), ty[i] + (by[i] - ty[i]) * frac

    def edge(fracs):
        return [pt(i, fracs[i]) for i in range(N)]

    def poly(upper, lower):
        pts = upper + lower[::-1]
        return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"

    def line(pts):
        return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)

    top, bot = edge([0.0] * N), edge([1.0] * N)
    outline = poly(top, bot)
    out = [f'<path d="{outline}" fill="{fat}"/>']
    out.append(f'<path d="{poly(edge([0.74 + n for n in smooth_noise(rng, N, 0.05)]), bot)}" fill="{fat_s}"/>')
    bands = [(0.14, 0.45), (0.57, 0.87)] if tier != "burnt" else [(0.1, 0.5), (0.56, 0.92)]
    for a, b in bands:
        na, nb = smooth_noise(rng, N, 0.07), smooth_noise(rng, N, 0.07)
        up = edge([min(max(a + na[i], 0.05), 0.95) for i in range(N)])
        lo = edge([min(max(b + nb[i], 0.05), 0.95) for i in range(N)])
        out.append(f'<path d="{poly(up, lo)}" fill="{meat}"/>')
        for _ in range(4):
            st = rng.randint(2, N - 20); en = st + rng.randint(7, 16)
            fr = rng.uniform(a + 0.08, b - 0.08); ph = rng.uniform(0, 6)
            seg = [pt(i, fr + 0.035 * math.sin(i * 0.6 + ph)) for i in range(st, min(en, N - 1))]
            out.append(f'<path d="{line(seg)}" fill="none" stroke="{meat_d}" stroke-width="{f(rng.uniform(0.6, 1.2))}" stroke-linecap="round" opacity=".65"/>')
        for _ in range(2):
            st = rng.randint(4, N - 14); en = st + rng.randint(5, 10)
            fr = rng.uniform(a + 0.1, b - 0.1)
            seg = [pt(i, fr) for i in range(st, min(en, N - 1))]
            out.append(f'<path d="{line(seg)}" fill="none" stroke="{fat}" stroke-width=".8" stroke-linecap="round" opacity=".7"/>')
    if rim:
        out.append(f'<path d="{outline}" fill="none" stroke="{rim}" stroke-width="{1.6 if tier == "medium" else 2.6}" stroke-linejoin="round" opacity="{.5 if tier == "medium" else .85}"/>')
    if tier in ("medium", "cooked"):
        for _ in range(9 if tier == "cooked" else 5):
            i = rng.randint(3, N - 4); fr = rng.choice([0.07, 0.5, 0.93])
            x, y = pt(i, fr)
            out.append(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rng.uniform(.6, 1.1))}" ry="{f(rng.uniform(.4, .7))}" fill="#fff6d8" opacity=".85"/>')
    if tier == "burnt":
        for _ in range(8):
            i = rng.randint(4, N - 5); x, y = pt(i, rng.uniform(0.2, 0.8))
            out.append(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rng.uniform(1.2, 2.6))}" ry="{f(rng.uniform(0.7, 1.4))}" fill="#050202" opacity=".8" transform="rotate({rng.randint(-30, 30)} {f(x)} {f(y)})"/>')
        for _ in range(5):
            i = rng.randint(4, N - 5); x, y = pt(i, rng.uniform(.2, .8))
            out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r=".7" fill="#ff7a2a" opacity=".85"/>')
    gl = [pt(i, 0.25 + 0.03 * math.sin(i * 0.45)) for i in range(N)]
    for st in range(4, N - 9, 15):
        seg = gl[st:st + rng.randint(5, 9)]
        out.append(f'<path d="{line(seg)}" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round" opacity="{gloss}"/>')
    out.append(f'<path d="{outline}" fill="none" stroke="#140906" stroke-width="2" stroke-linejoin="round"/>')
    return f'<symbol id="b-{tier}" viewBox="0 0 {VB_W} {VB_H}">' + "".join(out) + "</symbol>"


def roll(seed=7):
    """Plaster pancety arrotolata: różowe mięso, cienka spirala tłuszczu, obręcz tłuszczu i skórka z pieprzem."""
    rng = random.Random(seed)
    cx = cy = 30
    out = ['<circle cx="30" cy="30" r="27" fill="#3a1f16"/>',
           '<circle cx="30" cy="30" r="24.6" fill="#fbe9e2"/>',
           '<circle cx="30" cy="30" r="22.4" fill="#d9505f"/>']
    # jaśniejsze/ciemniejsze plamy mięsa
    for _ in range(7):
        a = rng.uniform(0, 6.28); r = rng.uniform(4, 17)
        out.append(f'<ellipse cx="{f(cx + r * math.cos(a))}" cy="{f(cy + r * math.sin(a))}" rx="{f(rng.uniform(2.5, 5))}" ry="{f(rng.uniform(1.5, 3))}" fill="{rng.choice(["#e46a77", "#c23f4e"])}" opacity=".55" transform="rotate({rng.randint(0, 180)} {f(cx + r * math.cos(a))} {f(cy + r * math.sin(a))})"/>')
    # spirala tłuszczu
    turns, steps = 3.1, 260
    pts = []
    for k in range(steps + 1):
        t = k / steps
        ang = t * turns * 6.28 + 1.1
        r = 2.0 + t * 19.6 + 1.3 * math.sin(ang * 1.6 + 0.5) + 0.6 * math.sin(ang * 3.7)
        pts.append((cx + r * math.cos(ang), cy + 0.93 * r * math.sin(ang)))
    # spirala jako seria odcinków o zmiennej grubości (tłuszcz raz grubszy, raz prawie znika)
    for k in range(0, steps, 6):
        seg = pts[k:k + 7]
        w = 0.5 + 1.3 * (0.5 + 0.5 * math.sin(k * 0.09 + 1.3))
        out.append('<path d="M' + " L".join(f"{f(x)},{f(y)}" for x, y in seg) + f'" fill="none" stroke="#fbe9e2" stroke-width="{f(w)}" stroke-linecap="round"/>')
    # cienkie żyłki
    for _ in range(5):
        a0 = rng.uniform(0, 6.28); r = rng.uniform(6, 19)
        seg = [(cx + r * math.cos(a0 + j * .08), cy + r * math.sin(a0 + j * .08)) for j in range(10)]
        out.append('<path d="M' + " L".join(f"{f(x)},{f(y)}" for x, y in seg) + '" fill="none" stroke="#fbe9e2" stroke-width=".6" opacity=".8"/>')
    # pieprz
    for _ in range(34):
        a = rng.uniform(0, 6.28); r = rng.uniform(25, 27)
        out.append(f'<circle cx="{f(cx + r * math.cos(a))}" cy="{f(cy + r * math.sin(a))}" r="{f(rng.uniform(.45, .9))}" fill="#0c0605"/>')
    out.append('<path d="M14,40 Q11,29 18,19" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".4"/>')
    out.append('<circle cx="30" cy="30" r="27" fill="none" stroke="#140906" stroke-width="2"/>')
    return '<symbol id="roll" viewBox="0 0 60 60">' + "".join(out) + "</symbol>"


def all_symbols():
    seeds = {"raw": 11, "medium": 23, "cooked": 37, "burnt": 41}
    return "\n    ".join([strip(t, s) for t, s in seeds.items()] + [roll()])


if __name__ == "__main__":
    s = all_symbols()
    open(__import__("os").path.join(__import__("os").path.dirname(__file__), "bacon_symbols.svg"), "w").write(s)
    print(len(s), "bytes")
