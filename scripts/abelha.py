"""KCU Bee: a bee flies over the real GitHub contribution calendar, collects pollen on the active days and takes it home to the hive.
Usage: python scripts/abelha.py USER [output folder]   (standard library only, no token: the calendar is public)
Writes bee-contributions-dark.svg, -light.svg and -static.svg. If GitHub fails or the page changes, the last good files stay."""
import datetime, math, os, re, sys, urllib.request

R, PX, PY = 7.6, 14.2, 15.2          # raio do hexágono e distância entre colunas e linhas
X0, Y0, W, H = 26, 40, 900, 170
COLMEIA = (846, 92)
VEL, PAUSA, MAX = 210, 0.42, 60       # px/s, s em cada flor; shortcut: 60 paragens por volta, subir MAX se a volta puder passar de 1 min
TEMAS = {
    "dark": {"t": "#C9CED6", "f": "#8B949E", "v": ["#1b1b22", "#5a3f12", "#9A6516", "#E2B04A", "#FBE6A2"], "b": "#2b2b34", "asa": "#ffffff", "pre": "#0B0B0F", "c": "#3a2a0d", "ant": "#E2B04A"},
    "light": {"t": "#3d3218", "f": "#6b6250", "v": ["#f1ede3", "#f0d48f", "#E2B04A", "#b97d1d", "#7a4e0f"], "b": "#ddd5c3", "asa": "#b9c6d6", "pre": "#1a1408", "c": "#fff3d0", "ant": "#1a1408"},
}


def ler(pagina):
    """[(dia, nível 0-4)] por ordem e o total do último ano, tal como o GitHub os mostra."""
    dias = {}
    for td in re.findall(r"<td[^>]*data-date=[^>]*>", pagina):
        d, n = re.search(r'data-date="(\d{4}-\d\d-\d\d)"', td), re.search(r'data-level="([0-4])"', td)
        if d and n:
            dias[d.group(1)] = int(n.group(1))
    tot = re.search(r"([\d,]+)\s+contributions?\s+in the last year", pagina)
    if len(dias) < 350 or not tot:
        raise ValueError("calendar not recognised")
    return sorted(dias.items()), int(tot.group(1).replace(",", ""))


def celulas(dias):
    """[(x, y, nível, dia)]: uma coluna por semana (começa ao domingo), colunas alternadas meio passo abaixo, como um favo."""
    d0 = datetime.date.fromisoformat(dias[0][0])
    ini = d0 - datetime.timedelta(days=(d0.weekday() + 1) % 7)
    out = []
    for d, n in dias:
        k = (datetime.date.fromisoformat(d) - ini).days
        c, l = divmod(k, 7)
        out.append((X0 + c * PX, Y0 + l * PY + (PY / 2 if c % 2 else 0), n, d))
    return out


def rota(flores):
    """Sai da colmeia, vai sempre à flor mais próxima e volta. Devolve o caminho SVG e a distância acumulada em cada paragem."""
    falta, p, ordem = list(flores), COLMEIA, []
    while falta:
        f = min(falta, key=lambda q: math.dist(q[:2], p))
        falta.remove(f); ordem.append(f); p = f[:2]
    pts = [COLMEIA] + [f[:2] for f in ordem] + [COLMEIA]
    d, acum, tot = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}", [0.0], 0.0
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.dist(a, b) or 1
        arco = min(34, 5 + L * 0.2) * (1 if i % 2 else -1)
        c = ((a[0] + b[0]) / 2 - (b[1] - a[1]) / L * arco, max(6, min(H - 12, (a[1] + b[1]) / 2 + (b[0] - a[0]) / L * arco)))
        d += f"Q{c[0]:.1f} {c[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
        q = lambda t: tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * c[k] + t * t * b[k] for k in (0, 1))
        tot += sum(math.dist(q(k / 24), q((k + 1) / 24)) for k in range(24))
        acum.append(tot)
    return ordem, d, acum, pts


def hexa(x, y, r):
    return " ".join(f"{x + r * math.cos(math.radians(a)):.1f},{y + r * math.sin(math.radians(a)):.1f}" for a in range(0, 360, 60))


def svg(dias, total, tema, mexe=True):
    T, cs = TEMAS[tema], celulas(dias)
    ativas = [c for c in cs if c[2]]
    flores = ativas if len(ativas) <= MAX else [ativas[i * len(ativas) // MAX] for i in range(MAX)]
    ordem, cam, acum, pts = rota(flores)
    tempos, t = [(0.0, 0.0)], 1.0            # (segundo, distância): pausa à chegada de cada flor
    tempos.append((t, 0.0))
    chega = []
    for i in range(1, len(acum)):
        t += max(0.35, (acum[i] - acum[i - 1]) / VEL)
        tempos.append((t, acum[i]))
        if i < len(acum) - 1:
            chega.append(t)
            t += PAUSA
            tempos.append((t, acum[i]))
    casa = t
    D = t + 3.2
    tempos.append((D, acum[-1]))
    pc = lambda s: f"{s / D * 100:.2f}%"
    css = []
    if mexe and ordem:
        css.append("@keyframes voo{" + "".join(f"{pc(s)}{{offset-distance:{x / acum[-1] * 100:.2f}%;animation-timing-function:ease-in-out}}" for s, x in tempos) + "}")
        vira, lado = [], None                 # a abelha olha para onde vai
        for i in range(len(pts) - 1):
            l = -1 if pts[i + 1][0] < pts[i][0] else 1
            s = 0 if i == 0 else chega[i - 1] + PAUSA
            if l != lado:
                if lado is not None:
                    vira.append((s - 0.01, lado))
                vira.append((s, l)); lado = l
        css.append("@keyframes vira{" + "".join(f"{pc(max(0, s))}{{transform:scaleX({l})}}" for s, l in vira) + f"100%{{transform:scaleX({lado})}}}}")
        css.append(f".voo{{offset-path:path('{cam}');offset-rotate:0deg;animation:voo {D:.1f}s linear infinite}}.vira{{animation:vira {D:.1f}s step-end infinite}}"
                   ".paira{animation:paira 1.1s ease-in-out infinite alternate}@keyframes paira{from{transform:translateY(-1.8px) rotate(-4deg)}to{transform:translateY(1.8px) rotate(4deg)}}"
                   ".asa{animation:asa .16s linear infinite alternate;transform-box:fill-box;transform-origin:50% 100%}@keyframes asa{from{transform:scaleY(1)}to{transform:scaleY(.45)}}"
                   "@media(prefers-reduced-motion:reduce){*{animation:none!important}.voo{offset-distance:0%}.po{opacity:0}}")
        for i, s in enumerate(chega):         # o dia visitado apaga-se, e o favo volta ao princípio quando a abelha já está em casa
            css.append(f"@keyframes c{i}{{0%,{pc(s)}{{opacity:1}}{pc(s + .5)},{pc(casa + 1)}{{opacity:.22}}{pc(casa + 2.4)},100%{{opacity:1}}}}.c{i}{{animation:c{i} {D:.1f}s linear infinite}}"
                       f"@keyframes p{i}{{0%,{pc(s)}{{opacity:0;transform:translateY(0)}}{pc(s + .15)}{{opacity:1}}{pc(s + .9)},100%{{opacity:0;transform:translateY(-13px)}}}}.p{i}{{animation:p{i} {D:.1f}s linear infinite}}")
        css.append(f"@keyframes mel{{0%,{pc(casa)}{{opacity:.35}}{pc(casa + .6)},{pc(casa + 2)}{{opacity:1}}100%{{opacity:.35}}}}.mel{{animation:mel {D:.1f}s linear infinite}}")
    indice = {o[3]: i for i, o in enumerate(ordem)}
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">',
         f'<title id="t">A bee collecting pollen on my GitHub contributions</title><desc id="d">{total} contributions in the last year, on {len(ativas)} active days. Each cell is one real day.</desc>',
         f"<style>text{{font-family:'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif}}{''.join(css)}</style>"]
    mes = None
    for x, _, _, d in cs:
        if d[5:7] != mes and int(d[8:]) <= 7:
            mes = d[5:7]
            o.append(f'<text x="{x - R:.0f}" y="24" font-size="11" fill="{T["f"]}">{d[5:7]}</text>')
    for x, y, n, d in cs:
        i = indice.get(d)
        o.append(f'<polygon points="{hexa(x, y, R)}" fill="{T["v"][0]}" stroke="{T["b"]}" stroke-width=".7"/>')
        if n:
            o.append(f'<polygon{f" class=\"c{i}\"" if i is not None else ""} points="{hexa(x, y, R)}" fill="{T["v"][n]}"/>')
    if mexe:
        o += [f'<g class="po p{i}" opacity="0" fill="{T["v"][3]}"><circle cx="{x - 3:.1f}" cy="{y - 5:.1f}" r="1.5"/><circle cx="{x + 3:.1f}" cy="{y - 7:.1f}" r="1.1"/><circle cx="{x:.1f}" cy="{y - 9:.1f}" r="1.3"/></g>'
              for i, (x, y, _, _) in enumerate(ordem)]
    hx, hy = COLMEIA                          # a colmeia: sete favos, o do meio é a entrada
    for a in range(30, 390, 60):
        o.append(f'<polygon{" class=\"mel\"" if mexe else ""} points="{hexa(hx + 31 * math.cos(math.radians(a)), hy + 31 * math.sin(math.radians(a)), 16.5)}" fill="#E2B04A" stroke="#9A6516" stroke-width="1.4"/>')
    o.append(f'<polygon points="{hexa(hx, hy, 17)}" fill="{T["c"]}" stroke="#E2B04A" stroke-width="1.8"/>')
    risca = T["pre"]
    ab = (f'<g transform="scale(1.35)"><g class="paira"><g class="vira"><g class="asa"><ellipse cx="-2" cy="-9" rx="4" ry="6.5" fill="{T["asa"]}" opacity=".55" transform="rotate(-22 -2 -9)"/><ellipse cx="3" cy="-9" rx="3.6" ry="6" fill="{T["asa"]}" opacity=".75" transform="rotate(14 3 -9)"/></g>'
          f'<path d="M-10 0l-4 1.2 4 1.4z" fill="{risca}"/><ellipse rx="10" ry="6.4" fill="#E2B04A" stroke="{risca}" stroke-width="1"/><path d="M-5.6 -5.2q-2 5.2 0 10.4M-1 -6.3q-2 6.3 0 12.6M3.6 -5.9q-2 5.9 0 11.8" stroke="{risca}" stroke-width="2.1" fill="none"/>'
          f'<circle cx="9.6" cy="-.4" r="4.3" fill="#FBE6A2" stroke="{risca}" stroke-width="1"/><circle cx="11" cy="-1.2" r="1.1" fill="{risca}"/><path d="M10 -4.4q.6 -4 3.6 -4.6M12 -3.8q1.6 -2.8 4 -2.4" stroke="{T["ant"]}" stroke-width="1" fill="none" stroke-linecap="round"/></g></g></g>')
    o.append(f'<g class="voo">{ab}</g>' if mexe and ordem else f'<g transform="translate({hx - 62} {hy - 40})">{ab}</g>')
    return "".join(o) + "</svg>"


def main(user, pasta):
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", user):
        raise SystemExit("invalid user name")
    ped = urllib.request.Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": "kcu-bee"})
    with urllib.request.urlopen(ped, timeout=30) as r:
        dias, total = ler(r.read().decode("utf-8", "replace"))
    os.makedirs(pasta, exist_ok=True)
    for nome, s in (("dark", svg(dias, total, "dark")), ("light", svg(dias, total, "light")), ("static", svg(dias, total, "dark", mexe=False))):
        with open(os.path.join(pasta, f"bee-contributions-{nome}.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print(f"{total} contributions, {sum(n > 0 for _, n in dias)} active days")


def teste():
    d0 = datetime.date(2025, 12, 21)
    dias = [((d0 + datetime.timedelta(days=i)).isoformat(), 4 if i % 40 == 0 else 0) for i in range(365)]
    pag = "3 contributions in the last year" + "".join(f'<td data-level="{n}" data-date="{d}"></td>' for d, n in dias)
    assert ler(pag) == (dias, 3)
    import xml.dom.minidom
    for s in (svg(dias, 3, "dark"), svg(dias, 3, "light", mexe=False), svg([(d, 0) for d, _ in dias], 0, "dark"), svg([(d, 1) for d, _ in dias], 365, "dark")):
        xml.dom.minidom.parseString(s)
        assert "<script" not in s and "http" not in s.replace("http://www.w3.org/2000/svg", "")
    try:
        ler("<html>login</html>"); raise AssertionError
    except ValueError:
        pass
    for ini, n in ((datetime.date(2027, 12, 26), 371), (datetime.date(2028, 2, 27), 366), (datetime.date(2026, 12, 27), 365)):   # ano bissexto e passagem de ano
        ds = [((ini + datetime.timedelta(days=i)).isoformat(), 1) for i in range(n)]
        cs = celulas(ds)
        assert len({c[:2] for c in cs}) == n and max(c[0] for c in cs) < COLMEIA[0] - 45, "dias sobrepostos ou em cima da colmeia"
    print("ok")


if __name__ == "__main__":
    teste() if sys.argv[1:] == ["--test"] else main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "assets/animations")
