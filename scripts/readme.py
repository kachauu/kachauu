"""Builds README.md and readme_i18n/ from one layout: texts in data/textos.json, live data in data/vivo.json, icons in data/ferramentas.json.
Also draws the buttons, the team picture and the numbers card. Standard library only, works offline.
  python scripts/readme.py           writes everything (nothing is written if any check fails)
  python scripts/readme.py --test    only checks: same structure in all languages, no missing files, no leftovers
  python scripts/readme.py --links   opens every link once"""
import base64, html, json, os, re, sys
import xml.dom.minidom

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OURO = "#E2B04A"
REPOS = ["kcu-stack", "kcu-agentes", "kcu-ia-local", "kcu-automacoes", "kcu-automaticos", "kcu-window", "kcu-painel-pcs"]
EQUIPA = [["kcu", "chatgpt"], ["codigo", "revisor", "qa", "produto", "versoes"], ["estudiokcu", "estudiocodigo", "estudiorevisor"], ["video", "imagem", "copy", "sites"], ["youtube", "canaldark", "marketing", "metricas"], ["automacoes", "comunidade", "remoto", "legislacao"]]
FRENTE = ["sites", "video", "codigo", "revisor", "estudiokcu", "imagem", "automacoes", "metricas"]
BOTOES = [("site", "gguerreiro232.com", "https://gguerreiro232.com"), ("youtube", "YouTube", "https://www.youtube.com/@KCUuLab"), ("discord", "Discord", "https://discord.gg/PB48nVT9Ze"),
          ("instagram", "Instagram", "https://www.instagram.com/kcuu.lab/"), ("linkedin", "LinkedIn", "https://www.linkedin.com/in/gguerreiro232/")]
EST = ("https://lab.gguerreiro232.com/estudio/", "https://github.com/KCU-Estudio/kcu-studio/releases/latest", "https://github.com/KCU-Estudio/kcu-studio", "https://github.com/KCU-Estudio/kcu-estudio-comunidade")
LETRA = "font-family=\"'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif\""
PARADO = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def ler(f, modo="r"):
    with open(os.path.join(RAIZ, f), modo, **({} if "b" in modo else {"encoding": "utf-8"})) as h: return h.read()


def ficheiro(k):
    return "README.md" if k == "en" else f"readme_i18n/README.{k}.md"


def botao(chave, nome):
    if chave == "site":
        ic = f'<g fill="none" stroke="{OURO}" stroke-width="1.7"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.500c-7 6-7 13 0 19M12 2.500c7 6 7 13 0 19"/></g>'
    else:
        s = ler(f"assets/icons/_{chave}.svg"); vb = float(re.search(r'viewBox="0 0 ([\d.]+)', s).group(1))
        ic = f'<g transform="scale({24 / vb:.5f})" fill="{OURO}">' + "".join(f'<path d="{d}"/>' for d in re.findall(r'<path[^>]*? d="([^"]+)"', s)) + "</g>"
    w = round(62 + len(nome) * 8.9)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="40" viewBox="0 0 {w} 40" role="img" aria-label="{nome}"><rect x=".75" y=".75" width="{w - 1.5}" height="38.5" rx="19.25" fill="#111114" stroke="{OURO}" stroke-opacity=".55" stroke-width="1.2"/>'
            f'<g transform="translate(17 10.500) scale(.8)">{ic}</g><text x="46" y="25.500" font-size="15.500" font-weight="600" fill="#f5f2ea" textLength="{w - 64}" lengthAdjust="spacingAndGlyphs" {LETRA}>{nome}</text></svg>')


def equipa(mexe):
    """O coordenador ao centro e oito especialistas à volta, ligados por fios dourados. Só desenhos verdadeiros."""
    W, H = 960, 330
    foto = lambda n, x, y, r: f'<circle cx="{x}" cy="{y}" r="{r + 3}" fill="none" stroke="{OURO}" stroke-opacity=".8" stroke-width="1.6"/><image x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" href="data:image/webp;base64,{base64.b64encode(ler(f"assets/agents/{n}.webp", "rb")).decode()}"/>'
    pos = [(100, 96), (228, 234), (322, 84), (96, 250), (638, 84), (732, 234), (860, 96), (864, 250)]
    fios, gente = [], []
    for i, (n, (x, y)) in enumerate(zip(FRENTE, pos)):
        d = f"M480 165Q{(480 + x) / 2:.0f} {165 + (y - 165) * 1.15:.0f} {x} {y}"
        fios.append(f'<path d="{d}" fill="none" stroke="{OURO}" stroke-opacity=".28" stroke-width="1.5"/><path class="f" style="animation-delay:-{i * .7:.1f}s" d="{d}" fill="none" stroke="#FBE6A2" stroke-width="2.400" stroke-linecap="round"/>')
        gente.append(f'<g class="b" style="animation-delay:-{i * .9:.1f}s">{foto(n, x, y, 50)}</g>')
    css = (".f{stroke-dasharray:4 400;animation:f 5.600s linear infinite}@keyframes f{from{stroke-dashoffset:0}to{stroke-dashoffset:-404}}.b{animation:b 3.600s ease-in-out infinite alternate}@keyframes b{from{transform:translateY(-3px)}to{transform:translateY(3px)}}" + PARADO) if mexe else ".f{display:none}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="AI agents"><style>{css}</style><defs><radialGradient id="g"><stop stop-color="{OURO}" stop-opacity=".38"/><stop offset="1" stop-color="{OURO}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{W}" height="{H}" rx="14" fill="#0c0c0f"/><ellipse cx="480" cy="165" rx="330" ry="180" fill="url(#g)"/>{"".join(fios)}{"".join(gente)}{foto("kcu", 480, 165, 92)}</svg>')


def numeros(t, v, ling):
    """Quatro números e as linguagens. linguagens.svg é refeito todos os meses por outra tarefa: daqui só se leem os valores."""
    L = re.findall(r'fill="(#\w{6})"[^>]*/><text[^>]*class="l">([^<]+?)\s*<tspan class="p">([\d.]+)%', ling)
    if not 3 <= len(L) <= 8 or not 95 < sum(float(x[2]) for x in L) <= 100.5: raise ValueError("linguagens.svg changed format")
    o = []
    for i, (n, nome) in enumerate(zip((v["contribuicoes"], v["dias"], v["projetos"], v["versoes"]), t["stats"])):
        x, y = 30 + i % 2 * 290, 58 + i // 2 * 62                            # dois por linha: no telemóvel continua a ler-se
        o.append(f'<text x="{x}" y="{y}" font-size="36" font-weight="700" fill="{OURO}">{n}</text><text x="{x + 24 + len(str(n)) * 20}" y="{y - 3}" font-size="17" fill="#d0cbbd">{html.escape(nome)}</text>')
    x, barra, leg = 30.0, [], []
    for i, (cor, nome, pc) in enumerate(L):
        w = 540 * float(pc) / 100; cor = "#5391FE" if nome == "PowerShell" else cor
        barra.append(f'<rect x="{x:.1f}" y="192" width="{w:.1f}" height="14" fill="{cor}"/>'); x += w
        lx, ly = 30 + i % 3 * 185, 236 + i // 3 * 28
        leg.append(f'<circle cx="{lx + 6}" cy="{ly - 5}" r="6" fill="{cor}"/><text x="{lx + 20}" y="{ly}" font-size="16" fill="#e9e5d8">{html.escape(nome)} <tspan fill="#a8a397">{float(pc):.0f}%</tspan></text>')
    H = 236 + (len(L) - 1) // 3 * 28 + 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{H}" viewBox="0 0 600 {H}" role="img" aria-label="{html.escape(t["num"])}" {LETRA}><rect x=".5" y=".5" width="599" height="{H - 1}" rx="14" fill="#0c0c0f" stroke="#2b2620"/>{"".join(o)}'
            f'<path d="M30 148H570" stroke="#2b2620"/><text x="30" y="178" font-size="17" font-weight="600" fill="#f5f2ea">{html.escape(t["ling"])}</text><clipPath id="c"><rect x="30" y="192" width="540" height="14" rx="7"/></clipPath><g clip-path="url(#c)">{"".join(barra)}</g>{"".join(leg)}</svg>')


def imagem(b, nome, alt, w, claro=None, ext="webp", parada=None):
    """Com a versão parada para quem pede menos movimento e, se houver, a do tema claro."""
    fontes = "".join(f'<source media="(prefers-reduced-motion: reduce){m}" srcset="{b}assets/{n}.{ext}">' for n, m in (([(claro + "-static", " and (prefers-color-scheme: light)")] if claro and not parada else []) + [(parada or nome + "-static", "")]))
    if claro: fontes += f'<source media="(prefers-color-scheme: light)" srcset="{b}assets/{claro}.{ext}">'
    return f'<picture>{fontes}<img alt="{html.escape(alt)}" src="{b}assets/{nome}.{ext}" width="{w}"></picture>'


def pagina(k, T, v, F):
    t, b, e = T[k], "./" if k == "en" else "../", html.escape
    botoes = "\n  ".join(f'<a href="{u}"><img alt="{n}" src="{b}assets/buttons/{c}.svg" height="34"></a>' for c, n, u in BOTOES)
    linguas = " · ".join(f"<b>{x['n']}</b>" if i == k else f'<a href="{b}{ficheiro(i)}">{x["n"]}</a>' for i, x in T.items())
    cartao = lambda c, u, nome, d, est: f'<td width="50%" align="center" valign="top"><a href="{u}"><img alt="{nome}" src="{b}assets/cards/{c}.webp" width="400"></a><br/>{t[d]}<br/><sub>● {t[est]}</sub></td>'
    linhas = lambda pares: "\n".join(f"  <tr><td>{a}</td><td>{d}</td></tr>" for a, d in pares)
    ic = lambda ns: "\n  ".join(f'<img alt="{F["nomes"][n]}" title="{F["nomes"][n]}" src="{b}assets/icons/{n}.svg" width="38" height="38">&nbsp;' if not n.endswith(".png") else f'<img alt="{F["nomes"][n]}" title="{F["nomes"][n]}" src="{b}icones/{n}" width="38" height="38">&nbsp;' for n in ns)
    agente = lambda n: f'<td align="center"><img alt="" src="{b}assets/agents/{n}.webp" width="72"><br/><sub>{t["papeis"][n]}</sub></td>'
    quadro = "\n\n".join(f'<p align="center"><b>{c}</b></p>\n<table align="center"><tr>{"".join(map(agente, g))}</tr></table>' for c, g in zip(t["cat"], EQUIPA))
    videos = "" if not v["videos"] else f'''<h2 align="center">{t["vid"]}</h2>

<table align="center"><tr>{"".join(f'<td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v={x["id"]}"><img alt="{e(x["titulo"])}" src="https://i.ytimg.com/vi/{x["id"]}/mqdefault.jpg" width="260"></a><br/>{e(x["titulo"])}<br/><sub>{x["data"]}</sub></td>' for x in v["videos"])}</tr></table>

<p align="center"><a href="https://www.youtube.com/@KCUuLab/videos">{t["vidt"]}</a></p>

'''
    vers = t["versao"].format(v=v["estudio"]["versao"], d=dia(v["estudio"]["data"]))
    return f'''<!-- Built by scripts/readme.py: edit data/textos.json, not this file. -->
<h1 align="center">{imagem(b, "name-dark", "Gabriel Guerreiro", 960, "name-light")}</h1>

<p align="center"><b>{t["lema"]}</b></p>

<p align="center">{t["sobre"]}</p>

<p align="center">
  {botoes}
</p>

<p align="center"><sub>{linguas}</sub></p>

<h2 align="center">{t["agora"]}</h2>

<table align="center">
  <tr>{cartao("studio", EST[0], "KCU Estúdio", "c_estudio", "e_produto")}{cartao("lab", "https://lab.gguerreiro232.com/", "KCU Lab", "c_lab", "e_aberto")}</tr>
  <tr>{cartao("services", "https://services.gguerreiro232.com/", "KCU Services", "c_services", "e_loja")}{cartao("agents", "https://github.com/KCUuLAB/kcu-agentes", "kcu-agentes", "c_agents", "e_guia")}</tr>
</table>

<h2 align="center">KCU Estúdio</h2>

<p align="center"><a href="{EST[0]}"><img alt="{t["est"]}" src="{b}assets/studio-{k}.webp" width="960"></a></p>

<p align="center">{t["estd"]}</p>

<p align="center">{" · ".join(f'<a href="{u}"><b>{n}</b></a>' for n, u in zip(t["links"], EST))}<br/><sub>{vers}</sub></p>

<p align="center">{imagem(b, "clips", t["clips"], 600)}<br/><sub>{t["clips"]}</sub></p>

<p align="center"><a href="{EST[2]}"><img alt="{t["editor"]}" src="{b}assets/editor.webp" width="760"></a><br/><sub>{t["editor"]}</sub></p>

<h2 align="center">{t["labt"]}</h2>

<p align="center"><a href="https://homelab.gguerreiro232.com/">{imagem(b, "homelab", t["labt"], 960)}</a></p>

<p align="center">{t["labd"]}</p>

<p align="center"><a href="https://homelab.gguerreiro232.com/"><b>{t["ver"]}</b></a></p>

<details>
<summary align="center"><b>{t["maqt"]}</b></summary>

<table align="center">
{linhas((f"<b>{a}</b>", d) for a, d in t["maq"])}
</table>

</details>

<details>
<summary align="center"><b>{t["fer"]}</b></summary>

<table align="center">
{linhas((f'<a href="https://github.com/KCUuLAB/{r}"><b>{r}</b></a>', d) for r, d in zip(REPOS, t["ferd"]))}
</table>

</details>

<h2 align="center">{t["ia"]}</h2>

<p align="center">{imagem(b, "team", t["iaa"], 960, ext="svg")}</p>

<p align="center">{t["iad"]}</p>

<details>
<summary align="center"><b>{t["iat"].format(n=sum(map(len, EQUIPA)))}</b></summary>

{quadro}

</details>

<h2 align="center">{t["dia"]}</h2>

<p align="center">
  {ic(F["dia"])}
</p>

<details>
<summary align="center"><b>{t["todas"]}</b></summary>

{chr(10).join(f"""<p align="center"><b>{n}</b></p>
<p align="center">
  {ic(g)}
</p>
""" for n, g in zip(t["pilha"], F["grupos"]))}
</details>

{videos}<h2 align="center">{t["rel"]}</h2>

<table align="center">
{chr(10).join(f'  <tr><td><a href="https://github.com/{x["repo"]}/releases/tag/{e(x["versao"])}"><b>{e(x["projeto"])}</b></a></td><td>{e(x["nome"])}</td><td>{dia(x["data"])}</td></tr>' for x in v["releases"])}
</table>

<h2 align="center">{t["num"]}</h2>

<p align="center"><img alt="{" · ".join(f"{n} {s}" for n, s in zip((v["contribuicoes"], v["dias"], v["projetos"], v["versoes"]), t["stats"]))}" src="{b}assets/numbers-{k}.svg" width="600"></p>
<p align="center"><sub>{t["med"]}</sub></p>

<h2 align="center">🐝 {t["fora"]}</h2>

<p align="center">{t["forad"]}</p>

<p align="center">{imagem(b, "animations/bee-contributions-dark", t["fora"], 900, "animations/bee-contributions-light", "svg", "animations/bee-contributions-static")}</p>
<p align="center"><sub>{t["cel"].format(c=v["contribuicoes"], d=v["dias"])}</sub></p>

<p align="center"><sub><a href="https://github.com/KCU-Estudio">KCU Estúdio</a> · <a href="https://github.com/KCUuLAB">KCU Lab</a> · <a href="https://github.com/KCUServices">KCU Services</a> · {t["fim"]}</sub></p>
'''


def dia(d):
    return d.replace("-", "\u2011")                                         # hífen que não parte a data em duas linhas


def chaves(x):
    return {k: chaves(y) for k, y in x.items()} if isinstance(x, dict) else [chaves(y) for y in x] if isinstance(x, list) else None


def construir():
    T, v, F, ling = json.loads(ler("data/textos.json")), json.loads(ler("data/vivo.json")), json.loads(ler("data/ferramentas.json")), ler("linguagens.svg")
    feitos, forma = {f"assets/buttons/{c}.svg": botao(c, n) for c, n, _ in BOTOES}, None
    feitos["assets/team.svg"], feitos["assets/team-static.svg"] = equipa(True), equipa(False)
    iguais = {"n", "cat"}                                                    # textos que podem ser iguais ao inglês
    for k, t in T.items():
        assert chaves(t) == chaves(T["en"]), f"{k}: texts missing or extra"
        por = [c for c in t if k != "en" and c not in iguais and isinstance(t[c], str) and len(t[c]) > 14 and t[c] == T["en"][c]]
        assert not por, f"{k}: not translated: {por}"
        feitos[f"assets/numbers-{k}.svg"] = numeros(t, v, ling)
        p = feitos[ficheiro(k)] = pagina(k, T, v, F)
        tags = sorted(re.findall(r"</?[a-z]+\d?", re.sub(r"<a href=[^>]*>|</a>", "", p)))
        forma = forma or tags
        assert tags == forma, f"{k}: different structure"
        assert not re.search(r"[{}]|None", p), f"{k}: leftover"
    for f, p in feitos.items():
        if f.endswith(".svg"):
            xml.dom.minidom.parseString(p.encode()); assert "<script" not in p and len(p) < 300_000, f
        else:                                                                # todos os caminhos relativos têm de existir antes de gravar
            for u in re.findall(r'(?:src|srcset|href)="(\.[^"]+)"', p):
                u = os.path.normpath(os.path.join(os.path.dirname(f), u)).replace("\\", "/")
                assert u in feitos or os.path.exists(os.path.join(RAIZ, u)), f"{f}: {u}"
            assert not re.search(r"<img(?![^>]*\balt=)", p), f"{f}: image without alt"
    return feitos


def links(feitos):
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    us = sorted({u for f, p in feitos.items() if f.endswith(".md") for u in re.findall(r'href="(https://[^"]+)"', p)})
    def ver(u):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r: return r.status
        except Exception as e: return getattr(e, "code", type(e).__name__)
    with ThreadPoolExecutor(8) as ex: r = dict(zip(us, ex.map(ver, us)))
    maus = {u: s for u, s in r.items() if s != 200 and not (s in (403, 429, 999))}     # 403/429/999: o site recusa robôs, não quer dizer partido
    print(len(us), "links,", len(maus), "broken", maus or ""); return 1 if maus else 0


if __name__ == "__main__":
    feitos = construir()
    if sys.argv[1:] == ["--links"]: sys.exit(links(feitos))
    if sys.argv[1:] != ["--test"]:
        for f, p in feitos.items():
            alvo = os.path.join(RAIZ, f); os.makedirs(os.path.dirname(alvo) or ".", exist_ok=True)
            with open(alvo, "w", encoding="utf-8", newline="\n") as h: h.write(p)
    print("ok", len(feitos), "files")
