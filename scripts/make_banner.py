"""Gera os banners do README do perfil (claro/escuro, EN/PT).

Uso: python scripts/make_banner.py
Saída: assets/banner-{dark,light}{,-pt}.svg
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

W, H = 1200, 360
FONT = "ui-monospace, SFMono-Regular, 'Cascadia Code', Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", fg="#e6edf3", muted="#8b949e",
                 accent="#f5b400", dot="#21262d", disc="#161b22", ring="#30363d",
                 body="#0a0c10", outline="#3d444d", belly="#f0f3f6",
                 bubble="#161b22"),
    "light": dict(bg="#ffffff", border="#d0d7de", fg="#1f2328", muted="#59636e",
                  accent="#b07800", dot="#eaeef2", disc="#f6f8fa", ring="#d0d7de",
                  body="#1f2328", outline="#1f2328", belly="#ffffff",
                  bubble="#ffffff"),
}

TEXT = {
    "en": dict(line1="ADS student @ FATEC Ipiranga  ·  Full-stack developer",
               line2="LLM apps & multi-agent systems  ·  Linux enjoyer",
               hi="hi!"),
    "pt": dict(line1="Estudante de ADS na FATEC Ipiranga  ·  Dev full-stack",
               line2="Apps com LLM e sistemas multiagente  ·  Usuário de Linux",
               hi="olá!"),
}

# Fonte bitmap 5x7 só com as letras do nome.
GLYPHS = {
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    " ": ["     "] * 7,
}

# Pinguim pixel-art original. K corpo, W barriga, E olho, P pupila,
# Y bico/pés, S cachecol, s sombra do cachecol.
PENGUIN = [
    "......KKKKKK......",
    "....KKKKKKKKKK....",
    "...KKKKKKKKKKKK...",
    "..KKKEEKKKKEEKKK..",
    "..KKEPEKKKKEPEKK..",
    "..KKEPEKKKKEPEKK..",
    "..KKKKKYYYYKKKKK..",
    "..KKKKYYYYYYKKKK..",
    "..KKKKKYYYYKKKKK..",
    "..KSSSSSSSSSSSSK..",
    "..KsssssssssSSsK..",
    ".KKWWWWWWWWWSSKK..",
    ".KKWWWWWWWWWSsKK..",
    "KKWWWWWWWWWWWWWKK.",
    "KKWWWWWWWWWWWWWKK.",
    "KKWWWWWWWWWWWWWKK.",
    ".KKWWWWWWWWWWWKK..",
    "..KKWWWWWWWWWKK...",
    "...YYYKKKKKKYYY...",
    "..YYYYY....YYYYY..",
]

# Asa direita: parada e acenando (dois quadros).
WING_DOWN = [(17, 13), (17, 14), (16, 15), (17, 15)]
WING_UP = [(17, 10), (18, 9), (18, 8), (19, 8), (19, 7), (20, 7), (20, 6), (19, 9)]


def rect_run(cells, px, ox, oy, fill):
    return "".join(
        f'<rect x="{ox + x * px}" y="{oy + y * px}" width="{px}" height="{px}" fill="{fill}"/>'
        for x, y in cells
    )


def name_svg(text, px, ox, oy, fill):
    out, cx = [], ox
    for ch in text:
        rows = GLYPHS[ch]
        cells = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"]
        # um retângulo por linha contínua deixa o arquivo menor
        for y, r in enumerate(rows):
            x = 0
            while x < len(r):
                if r[x] == "#":
                    s = x
                    while x < len(r) and r[x] == "#":
                        x += 1
                    out.append(f'<rect x="{cx + s * px}" y="{oy + y * px}" '
                               f'width="{(x - s) * px}" height="{px}" fill="{fill}"/>')
                else:
                    x += 1
        cx += 6 * px
    return "".join(out)


def penguin_svg(t, px, ox, oy):
    color = dict(K=t["body"], W=t["belly"], E="#ffffff", P="#0a0c10",
                 Y="#f5b400", S="#2f81f7", s="#1f6feb")
    eyes, rest = [], []
    for y, row in enumerate(PENGUIN):
        for x, c in enumerate(row):
            if c == ".":
                continue
            r = (f'<rect x="{ox + x * px}" y="{oy + y * px}" width="{px}" '
                 f'height="{px}" fill="{color[c]}"/>')
            (eyes if c in "EP" else rest).append(r)
    # olhos num grupo próprio para piscar
    eye_box_y = oy + 3 * px
    return (
        f'<g class="bob">'
        f'{"".join(rest)}'
        f'<g class="blink" style="transform-origin: 0 {eye_box_y + 1.5 * px}px">{"".join(eyes)}</g>'
        f'<g class="wing-down">{rect_run(WING_DOWN, px, ox, oy, t["body"])}</g>'
        f'<g class="wing-up">{rect_run(WING_UP, px, ox, oy, t["body"])}</g>'
        f"</g>"
    )


def banner(theme, lang):
    t = THEMES[theme]
    s = {k: escape(v) for k, v in TEXT[lang].items()}
    px_name, px_peng = 13, 10
    peng_w = len(PENGUIN[0]) * px_peng
    peng_x, peng_y = 930, 70
    disc_cx, disc_cy = peng_x + peng_w // 2 - 5, peng_y + 100

    style = f"""
    .blink {{ animation: blink 5s steps(1) infinite; }}
    @keyframes blink {{ 0%, 92%, 100% {{ transform: scaleY(1); }} 94% {{ transform: scaleY(0.15); }} }}
    .wing-up, .hi {{ animation: waveA 3s steps(1) infinite; }}
    .wing-down {{ animation: waveB 3s steps(1) infinite; }}
    @keyframes waveA {{ 0%, 55% {{ opacity: 0; }} 60%, 68%, 78% {{ opacity: 1; }} 64%, 73% {{ opacity: 0; }} 85%, 100% {{ opacity: 0; }} }}
    @keyframes waveB {{ 0%, 55% {{ opacity: 1; }} 60%, 68%, 78% {{ opacity: 0; }} 64%, 73% {{ opacity: 1; }} 85%, 100% {{ opacity: 1; }} }}
    .bob {{ animation: bob 1.6s steps(2) infinite; }}
    @keyframes bob {{ 0% {{ transform: translateY(0); }} 100% {{ transform: translateY(-8px); }} }}
    .cursor {{ animation: cur 1.1s steps(1) infinite; }}
    @keyframes cur {{ 0%, 50% {{ opacity: 1; }} 51%, 100% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .blink, .bob, .cursor, .wing-up, .wing-down, .hi {{ animation: none; }}
      .wing-up, .hi {{ opacity: 0; }}
    }}"""

    prompt = "caio@tux:~$ whoami"
    prompt_w = len(prompt) * 13.2  # ~largura de um caractere mono a 22px

    bubble_x, bubble_y = peng_x + peng_w + 4, peng_y - 26
    bubble_w = 22 + len(s["hi"]) * 13

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title" shape-rendering="crispEdges">
  <title id="title">Caio Rosa: {s['line1']}. {s['line2']}.</title>
  <style>{style}
  </style>
  <defs>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <rect x="11" y="11" width="2" height="2" fill="{t['dot']}"/>
    </pattern>
  </defs>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="2"/>
  <rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="13" fill="url(#dots)"/>

  <text x="64" y="80" font-family="{FONT}" font-size="22" fill="{t['muted']}"><tspan fill="{t['accent']}">caio@tux</tspan>:~$ whoami</text>
  <rect class="cursor" x="{64 + prompt_w + 6}" y="62" width="12" height="22" fill="{t['muted']}"/>

  {name_svg("CAIO ROSA", px_name, 64, 112, t['fg'])}
  <rect x="64" y="226" width="{6 * px_name * 4 - px_name}" height="6" fill="{t['accent']}"/>

  <text x="64" y="276" font-family="{FONT}" font-size="21" fill="{t['fg']}">{s['line1']}</text>
  <text x="64" y="310" font-family="{FONT}" font-size="21" fill="{t['muted']}">{s['line2']}</text>

  <circle shape-rendering="geometricPrecision" cx="{disc_cx}" cy="{disc_cy}" r="125" fill="{t['disc']}" stroke="{t['ring']}" stroke-width="2" stroke-dasharray="6 8"/>
  <rect x="{peng_x - 6}" y="{peng_y + len(PENGUIN) * px_peng + 4}" width="{peng_w + 12}" height="8" rx="4" fill="{t['border']}" opacity="0.7"/>
  {penguin_svg(t, px_peng, peng_x, peng_y)}

  <g class="hi">
    <rect x="{bubble_x}" y="{bubble_y}" width="{bubble_w}" height="36" rx="8" fill="{t['bubble']}" stroke="{t['fg']}" stroke-width="2"/>
    <rect x="{bubble_x + 10}" y="{bubble_y + 34}" width="8" height="8" fill="{t['fg']}"/>
    <text x="{bubble_x + 11}" y="{bubble_y + 25}" font-family="{FONT}" font-size="20" font-weight="700" fill="{t['fg']}">{s['hi']}</text>
  </g>
</svg>
"""


def main():
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for lang in TEXT:
            suffix = "" if lang == "en" else "-pt"
            path = OUT / f"banner-{theme}{suffix}.svg"
            path.write_text(banner(theme, lang), encoding="utf-8")
            print("wrote", path.name)


if __name__ == "__main__":
    main()
