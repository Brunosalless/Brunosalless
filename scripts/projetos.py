"""Gera o painel PROJETOS.LIST com dados reais dos repositórios (linguagens, estrelas, última atualização).

No GitHub Actions: GITHUB_TOKEN=... python3 scripts/projetos.py saida.svg
Teste local:       python3 scripts/projetos.py saida.svg dados.json
Só usa a biblioteca padrão do Python.
"""
import json, math, os, sys, urllib.request
from datetime import datetime, timezone
from xml.sax.saxutils import escape

DONO = "Brunosalless"
PROJETOS = [
    ("lembrai", "Lembr.AI", "Lembretes pelo WhatsApp: lê texto, áudio e foto de boleto e avisa na hora certa.", "em desenvolvimento", "#fbbf24"),
    ("NutriScan", "NutriScan", "API que analisa a foto da refeição com IA e estima as calorias do dia.", "em desenvolvimento", "#fbbf24"),
    ("PoupaKids", "PoupaKids", "Educação financeira para crianças com jogos. Fiz o frontend e a identidade visual.", "projeto integrador", "#a78bfa"),
    ("api-reserva-salas", "Reserva de Salas", "API em grupo para reservar salas e laboratórios, com pull requests.", "faculdade", "#a78bfa"),
]
CORES = {"Java": "#b07219", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5", "CSS": "#563d7c",
         "HTML": "#e34c26", "Shell": "#89e051", "SQL": "#e38c00", "PLpgSQL": "#336790", "Kotlin": "#A97BFF", "Dockerfile": "#384d54"}
CYAN, TXT, MUTED, BG = "#22e5ff", "#e6f1ff", "#7b8aa6", "#060a13"
MONO = "DejaVu Sans Mono,Consolas,Menlo,monospace"


def api(path):
    req = urllib.request.Request("https://api.github.com/" + path,
                                 headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"})
    return json.load(urllib.request.urlopen(req))


def coletar():
    dados = {}
    for slug, *_ in PROJETOS:
        r = api(f"repos/{DONO}/{slug}")
        dados[slug] = {"langs": api(f"repos/{DONO}/{slug}/languages"), "stars": r["stargazers_count"], "pushed": r["pushed_at"]}
    return dados


def quando(iso, agora):
    d = (agora - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if d <= 0: return "atualizado hoje"
    if d == 1: return "atualizado ontem"
    if d < 30: return f"atualizado há {d} dias"
    m = d // 30
    return f"atualizado há {m} {'mês' if m == 1 else 'meses'}"


def quebrar(txt, n):
    linhas, atual = [], ""
    for p in txt.split():
        if len(atual) + len(p) + (1 if atual else 0) > n:
            linhas.append(atual); atual = p
        else:
            atual = (atual + " " + p).strip()
    return linhas + [atual] if atual else linhas


def anel(cx, cy, langs):
    total = sum(langs.values()) or 1
    r, sw, circ = 26, 7, 2 * math.pi * 26
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#1e293b" stroke-width="{sw}"/>']
    ini = 0
    for nome, b in sorted(langs.items(), key=lambda x: -x[1]):
        frac = b / total
        if frac < .005: continue
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CORES.get(nome, "#64748b")}" stroke-width="{sw}" '
                   f'stroke-dasharray="{frac * circ:.2f} {circ:.2f}" stroke-dashoffset="{-ini * circ:.2f}" transform="rotate(-90 {cx} {cy})" class="rg"/>')
        ini += frac
    topo = max(langs.items(), key=lambda x: x[1]) if langs else ("—", 0)
    pct = round(100 * topo[1] / total) if langs else 0
    out.append(f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-size="12" font-weight="700" fill="{TXT}">{pct}%</text>')
    return "".join(out), topo[0]


def build(dados, agora):
    W, H = 1000, 520
    CW, CH, GX, GY, X0, Y0 = 452, 176, 32, 24, 32, 100
    s = []
    s.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{CYAN}" stroke-opacity=".5"/>')
    s.append(f'<text x="32" y="50" font-size="13" font-weight="700" letter-spacing="2" fill="{CYAN}">PROJETOS.LIST</text>')
    s.append(f'<text x="200" y="50" font-size="12.5" fill="{TXT}" fill-opacity=".8">./projetos.sh --all</text>')
    s.append(f'<text x="{W - 32}" y="50" font-size="12.5" text-anchor="end" fill="{CYAN}">{len(PROJETOS)} projetos</text>')
    s.append(f'<path d="M32 70H{W - 32}" stroke="{CYAN}" stroke-opacity=".3"/>')
    for i, (slug, nome, desc, tag, cor) in enumerate(PROJETOS):
        d = dados[slug]
        x = X0 + (i % 2) * (CW + GX); y = Y0 + (i // 2) * (CH + GY)
        g = [f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="10" fill="#0a1424" fill-opacity=".85" stroke="{CYAN}" stroke-opacity=".55"/>',
             f'<path d="M{x} {y + 30}H{x + CW}" stroke="{CYAN}" stroke-opacity=".25"/>',
             f'<rect x="{x + 16}" y="{y + 13}" width="4" height="4" fill="{CYAN}"/>',
             f'<text x="{x + 28}" y="{y + 20}" font-size="11" fill="{CYAN}">{escape(slug)}</text>',
             f'<text x="{x + CW - 30}" y="{y + 20}" font-size="10" text-anchor="end" fill="{cor}">{escape(tag)}</text>',
             f'<circle cx="{x + CW - 18}" cy="{y + 16}" r="4" fill="{cor}" class="pu"/>',
             f'<text x="{x + 20}" y="{y + 60}" font-size="17" font-weight="700" fill="{TXT}">{escape(nome)} <tspan fill="{CYAN}" class="cu">_</tspan></text>']
        for j, l in enumerate(quebrar(desc, 44)[:2]):
            g.append(f'<text x="{x + 20}" y="{y + 84 + j * 17}" font-size="11.5" fill="{CYAN}" fill-opacity=".85">{escape(l)}</text>')
        ring, lang = anel(x + CW - 56, y + 92, d["langs"])
        g.append(ring)
        cw = len(lang) * 7.2 + 18
        g.append(f'<rect x="{x + 20}" y="{y + CH - 52}" width="{cw:.0f}" height="20" rx="10" fill="{CORES.get(lang, CYAN)}" fill-opacity=".14" stroke="{CORES.get(lang, CYAN)}" stroke-opacity=".7"/>')
        g.append(f'<text x="{x + 29}" y="{y + CH - 38}" font-size="11" fill="{TXT}">{escape(lang)}</text>')
        g.append(f'<text x="{x + 20}" y="{y + CH - 14}" font-size="11.5" fill="{MUTED}">{quando(d["pushed"], agora)}</text>')
        s.append(f'<g class="cd" style="animation-delay:{i * .2:.1f}s">' + "".join(g) + "</g>")
    s.append(f'<text x="{W - 32}" y="{H - 18}" font-size="10.5" text-anchor="end" fill="{MUTED}">clique nos botões abaixo para abrir cada projeto</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{MONO}" role="img" aria-label="Painel com os projetos Lembr.AI, NutriScan, PoupaKids e Reserva de Salas">
<title>PROJETOS.LIST</title>
<defs><radialGradient id="bg" cx="25%" cy="0%" r="110%"><stop offset="0" stop-color="#0b2a33"/><stop offset=".55" stop-color="#07111c"/><stop offset="1" stop-color="{BG}"/></radialGradient></defs>
<style>.cd{{animation:up .8s ease-out both}}@keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
.cu{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}
.pu{{animation:pu 1.8s ease-in-out infinite both}}@keyframes pu{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.rg{{animation:rg 1.4s ease-out both}}@keyframes rg{{from{{opacity:0}}to{{opacity:1}}}}</style>
{"".join(s)}
</svg>'''


if __name__ == "__main__":
    dados = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else coletar()
    out = sys.argv[1]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w", encoding="utf-8").write(build(dados, datetime.now(timezone.utc)))
    print("ok", out)
