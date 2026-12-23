"""Esquema de los tres sensores del depredador ante las mismas presas (posiciones ilustrativas, no simuladas). Rótulos en inglés.
uso: python3 scripts/figuras/fig_sensores.py   (desde la raíz del repo)"""
import math, shutil, subprocess
AZUL, TX, TX2, REJ = "#257de0", "#191919", "#666666", "#c8c8c8"
PRESAS = [(-52, .80), (-22, .52), (-18, .78), (-9, .66), (8, .88), (38, .72), (43, .90)]     # (ángulo, distancia / alcance)
CERCA = min(PRESAS, key=lambda p: p[1])
PW, GAP, R, W, H, CY = 160, 12, 74, 504, 138, 104
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" font-family="Times New Roman, Times, STIX Two Text, serif" font-size="9" fill="{TX}">', f'<rect width="{W}" height="{H}" fill="#fff"/>']
T = lambda x, y, s, **k: o.append(f'<text x="{x:.1f}" y="{y:.1f}"' + "".join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + f'>{s}</text>')
sector = lambda a: int((a + 90) // 15)
for i, (l, t, s) in enumerate((("A", "Exact information", "exact direction and distance, number seen"), ("B", "Sector sensor", "sector of the nearest prey only"), ("C", "Binary retina (Olson et al.)", "every sector that contains prey"))):
    x0 = i * (PW + GAP); cx = x0 + PW / 2; Q = lambda a, r: (cx + R * r * math.sin(math.radians(a)), CY - R * r * math.cos(math.radians(a)))
    T(x0 + 2, 11, l, font_weight="bold", font_size=11); T(x0 + 14, 11, t, font_weight="bold")
    act = {sector(CERCA[0])} if l == "B" else {sector(a) for a, _ in PRESAS} if l == "C" else set()
    for k in act:
        (x1, y1), (x2, y2) = Q(-90 + 15 * k, 1), Q(-75 + 15 * k, 1); o.append(f'<path d="M{cx} {CY}L{x1:.1f} {y1:.1f}A{R} {R} 0 0 1 {x2:.1f} {y2:.1f}Z" fill="{AZUL}" opacity=".28"/>')
    if l != "A":
        for k in range(1, 12): x, y = Q(-90 + 15 * k, 1); o.append(f'<line x1="{cx}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="{REJ}" stroke-width=".6"/>')
    o.append(f'<path d="M{cx-R} {CY}A{R} {R} 0 0 1 {cx+R} {CY}Z" fill="none" stroke="{TX2}" stroke-width=".8"/>')
    if l == "A": x, y = Q(*CERCA); o.append(f'<line x1="{cx}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="{AZUL}" stroke-width="1.8"/>')
    for p in PRESAS:
        x, y = Q(*p); o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{TX if p == CERCA else "#fff"}" stroke="{TX}" stroke-width="1"/>')
    o.append(f'<polygon points="{cx},{CY-7} {cx+5},{CY+5} {cx-5},{CY+5}" fill="{TX}" stroke="#fff" stroke-width=".8"/>')
    T(cx, CY + 16, s, text_anchor="middle", fill=TX2)
o.append(f'<circle cx="{W/2-92}" cy="{H-4.6}" r="2.6"/>'); T(W/2-86, H - 2, "nearest visible prey"); o.append(f'<circle cx="{W/2+14}" cy="{H-4.6}" r="2.6" fill="#fff" stroke="{TX}"/>'); T(W/2+20, H - 2, "other visible prey")
o.append("</svg>")
open("figuras/fig_sensores.svg", "w").write("\n".join(o))
if shutil.which("rsvg-convert"):
    for a in (["-f", "pdf", "-o", "figuras/fig_sensores.pdf"], ["-z", "3", "-o", "figuras/fig_sensores.png"]): subprocess.run(["rsvg-convert", *a, "figuras/fig_sensores.svg"], check=True)
