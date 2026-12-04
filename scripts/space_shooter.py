"""Gera assets/space-shooter.svg a partir do gráfico de contribuições do GitHub.

Uso no GitHub Actions: GITHUB_TOKEN=... python3 scripts/space_shooter.py Brunosalless saida.svg
Uso local de teste:   python3 scripts/space_shooter.py --exemplo saida.svg
Só usa a biblioteca padrão do Python.
"""
import json, os, random, sys, urllib.request

CELL, GAP, TOP, LEFT = 13, 3, 34, 22
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
COLORS = ["#12202f", "#0e7490", "#06b6d4", "#22e5ff", "#a5f3fc"]


def fetch(login):
    q = """query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions
      weeks{contributionDays{contributionLevel weekday}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": q, "variables": {"l": login}}).encode(),
                                 headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"],
                                          "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    grid = []
    for w in cal["weeks"]:
        col = [0] * 7
        for d in w["contributionDays"]:
            col[d["weekday"]] = LEVELS.get(d["contributionLevel"], 0)
        grid.append(col)
    return grid, cal["totalContributions"]


def sample():
    rnd = random.Random(7)
    grid = [[(rnd.random() < .45) * rnd.randint(1, 4) for _ in range(7)] for _ in range(53)]
    return grid, None


def build(grid, total):
    cols = len(grid)
    W = LEFT * 2 + cols * (CELL + GAP) - GAP
    gridH = 7 * (CELL + GAP) - GAP
    shipY = TOP + gridH + 92
    H = shipY + 40
    cx = lambda c: LEFT + c * (CELL + GAP) + CELL / 2
    cy = lambda r: TOP + r * (CELL + GAP) + CELL / 2
    targets = [(c, r) for c in range(cols) for r in range(6, -1, -1) if grid[c][r] > 0]
    n = max(len(targets), 1)
    dt = min(.35, max(.07, 26 / n))
    play = n * dt
    T = play + 3.0                      # pausa no fim antes de recomeçar
    pct = lambda t: f"{100 * t / T:.3f}%"
    css, cells = [], []
    hit_at = {}
    for i, (c, r) in enumerate(targets):
        hit_at[(c, r)] = i * dt + dt * .75
    for c in range(cols):
        for r in range(7):
            lv = grid[c][r]
            x, y = LEFT + c * (CELL + GAP), TOP + r * (CELL + GAP)
            if (c, r) in hit_at:
                k = f"k{c}_{r}"; h = hit_at[(c, r)]
                css.append(f"@keyframes {k}{{0%,{pct(h)}{{opacity:1;fill:{COLORS[lv]}}}"
                           f"{pct(h + .04)}{{opacity:1;fill:#fff}}{pct(h + .25)},{pct(T - .4)}{{opacity:0}}100%{{opacity:1}}}}"
                           f".{k}{{animation:{k} {T:.2f}s linear infinite}}")
                cells.append(f'<rect class="{k}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{COLORS[lv]}"/>')
            else:
                cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{COLORS[0]}"/>')
    # nave: anda até a coluna de cada alvo
    sx, kt = [], []
    for i, (c, r) in enumerate(targets):
        t0 = i * dt
        sx += [cx(c), cx(c)]; kt += [t0 + dt * .1, t0 + dt * .9]
    if not targets:
        sx, kt = [W / 2, W / 2], [0, play]
    sx = [sx[0]] + sx + [sx[-1], sx[0]]; kt = [0] + kt + [T - .4, T]
    kts = ";".join(f"{min(max(k / T, 0), 1):.4f}" for k in kt)
    xs = ";".join(f"{v:.1f} {shipY}" for v in sx)
    # tiro: sobe da nave até o alvo
    bx, by, bo, bk = [], [], [], []
    for i, (c, r) in enumerate(targets):
        t0 = i * dt
        for t, yv, o in [(t0 + dt * .15, shipY - 14, 0), (t0 + dt * .2, shipY - 14, 1), (t0 + dt * .75, cy(r), 1), (t0 + dt * .8, cy(r), 0)]:
            bx.append(cx(c)); by.append(yv); bo.append(o); bk.append(t)
    bullet = ""
    if targets:
        bk2 = [0] + bk + [T]; bx2 = [bx[0]] + bx + [bx[-1]]; by2 = [by[0]] + by + [by[-1]]; bo2 = [0] + bo + [0]
        kk = ";".join(f"{min(max(k / T, 0), 1):.4f}" for k in bk2)
        bullet = (f'<rect width="3" height="12" x="-1.5" y="-6" rx="1.5" fill="#fbbf24">'
                  f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"{a:.1f} {b:.1f}" for a, b in zip(bx2, by2))}" keyTimes="{kk}" dur="{T:.2f}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="{";".join(str(o) for o in bo2)}" keyTimes="{kk}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    rnd = random.Random(3)
    stars = "".join(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, H):.0f}" r="{rnd.choice([.6, .8, 1.1])}" fill="#cbd5e1" class="tw{rnd.randint(0, 2)}"/>' for _ in range(90))
    ship = ('<g><path d="M0 -12 L5 -3 L12 4 L12 8 L4 5 L0 9 L-4 5 L-12 8 L-12 4 L-5 -3 Z" fill="#22e5ff"/>'
            '<path d="M0 -7 L2 -2 L-2 -2 Z" fill="#e6f1ff"/><path d="M-3 9 L0 15 L3 9 Z" fill="#fbbf24" class="fl"/>'
            f'<animateTransform attributeName="transform" type="translate" values="{xs}" keyTimes="{kts}" dur="{T:.2f}s" repeatCount="indefinite"/></g>')
    label = "contribuições do último ano" + (f" · {total}" if total is not None else "")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Gráfico de contribuições em forma de jogo de nave">
<title>Space Shooter das contribuições</title>
<style>
.tw0{{animation:tw 2.4s ease-in-out infinite}}.tw1{{animation:tw 3.1s ease-in-out .8s infinite}}.tw2{{animation:tw 4s ease-in-out 1.6s infinite}}
@keyframes tw{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
.fl{{animation:fl .15s steps(2) infinite}}@keyframes fl{{50%{{opacity:.3}}}}
{"".join(css)}
</style>
<rect width="{W}" height="{H}" rx="12" fill="#060a13"/>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="#22e5ff" stroke-opacity=".45"/>
{stars}
<text x="{LEFT}" y="22" font-family="DejaVu Sans Mono,Consolas,monospace" font-size="11" fill="#7b8aa6">{label}</text>
{"".join(cells)}
{bullet}
{ship}
</svg>'''


if __name__ == "__main__":
    if sys.argv[1] == "--exemplo":
        grid, total = sample()
    else:
        grid, total = fetch(sys.argv[1])
    out = sys.argv[2]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w", encoding="utf-8").write(build(grid, total))
    print("ok", out)
