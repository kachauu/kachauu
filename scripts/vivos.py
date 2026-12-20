"""Fetches what changes by itself: releases, public videos and totals. Writes data/vivo.json.
Each source is independent: when one fails, its last good data stays. Public data only, standard library only.
Usage: python scripts/vivos.py   (--test checks the rules without the network)"""
import json, os, re, sys, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FICHEIRO = os.path.join(RAIZ, "data", "vivo.json")
USER, CANAL = "kachauu", "UCKqSNT0xtyp9kFWWgKCTUHA"
ORGS, PRODUTO = ["KCU-Estudio", "KCUuLAB", "KCUServices"], "KCU-Estudio/kcu-studio"
NAO_CONTAM = {".github"}


def pedir(u, api=False):
    h = {"User-Agent": "kachauu-profile"}
    if api and os.environ.get("GITHUB_TOKEN"): h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=20) as r: return r.read().decode("utf-8", "replace")


def texto(s, n=80):
    """Só texto simples: nada do que vem de fora entra no README como código."""
    s = re.sub(r"[\x00-\x1f<>\[\]`|*_\\{}]", " ", s or ""); s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def escolher(todas, quantas=4):
    """A mais recente estável de cada projeto, das mais novas para as mais antigas."""
    out = {}
    for r in sorted((r for r in todas if not r["draft"] and not r["prerelease"] and not r["tag_name"].startswith("instalador")), key=lambda r: r["published_at"], reverse=True):
        out.setdefault(r["repo"], {"projeto": r["repo"].split("/")[1], "repo": r["repo"], "versao": texto(r["tag_name"], 20), "nome": texto(r["name"] or r["tag_name"], 70), "data": r["published_at"][:10]})
    return list(out.values())[:quantas]


def github():
    repos = [r["full_name"] for o in ORGS for r in json.loads(pedir(f"https://api.github.com/orgs/{o}/repos?type=public&per_page=100", True)) if r["name"] not in NAO_CONTAM and not r["fork"] and not r["archived"]]
    with ThreadPoolExecutor(6) as ex: rs = list(ex.map(lambda f: [dict(x, repo=f) for x in json.loads(pedir(f"https://api.github.com/repos/{f}/releases?per_page=50", True))], repos))
    todas = [x for r in rs for x in r]
    versao = next(r for r in escolher(todas, 99) if r["repo"] == PRODUTO)
    return {"projetos": len(repos), "versoes": sum(not x["draft"] and not x["prerelease"] for x in todas), "releases": escolher(todas), "estudio": {"versao": versao["versao"].lstrip("v"), "data": versao["data"]}}


def calendario():
    sys.path.insert(0, os.path.join(RAIZ, "scripts"))
    from abelha import ler
    dias, total = ler(pedir(f"https://github.com/users/{USER}/contributions"))
    return {"contribuicoes": total, "dias": sum(n > 0 for _, n in dias)}


def ler_videos(xml, quantos=3):
    n = {"a": "http://www.w3.org/2005/Atom", "y": "http://www.youtube.com/xml/schemas/2015"}
    v = [{"id": e.findtext("y:videoId", "", n), "titulo": texto(e.findtext("a:title", "", n), 70), "data": e.findtext("a:published", "", n)[:10]} for e in ET.fromstring(xml).findall("a:entry", n)]
    return [x for x in v if re.fullmatch(r"[\w-]{11}", x["id"])][:quantos]


def juntar_videos(novos, antigos, sem_envios):
    """Uma lista vazia só substitui vídeos que já lá estavam se o YouTube confirmar que o canal não tem envios públicos."""
    if not novos and antigos and not sem_envios: raise ValueError("empty feed, not confirmed")
    return {"videos": novos}


def videos(antigos=()):
    novos = ler_videos(pedir(f"https://www.youtube.com/feeds/videos.xml?channel_id={CANAL}"))
    sem_envios = False
    if not novos and antigos:
        try: sem_envios = "<entry>" not in pedir(f"https://www.youtube.com/feeds/videos.xml?playlist_id=UU{CANAL[2:]}")
        except urllib.error.HTTPError as e: sem_envios = e.code == 404
    return juntar_videos(novos, antigos, sem_envios)


def main():
    try: dados = json.load(open(FICHEIRO, encoding="utf-8"))
    except FileNotFoundError: dados = {}
    antes, maus = json.dumps(dados, sort_keys=True), 0
    for f in (github, calendario, videos):
        try: dados.update(f(dados.get("videos")) if f is videos else f())
        except Exception as e: maus += 1; print(f"::warning::{f.__name__}: {type(e).__name__}, kept the last good data")
    if json.dumps(dados, sort_keys=True) != antes:
        os.makedirs(os.path.dirname(FICHEIRO), exist_ok=True)
        with open(FICHEIRO, "w", encoding="utf-8", newline="\n") as h: json.dump(dados, h, ensure_ascii=False, indent=1, sort_keys=True); h.write("\n")
    print(f"ok, {maus} sources failed")


def teste():
    r = lambda repo, tag, d, pre=False, nome=None: {"repo": repo, "tag_name": tag, "name": nome or tag, "published_at": d + "T00:00:00Z", "draft": False, "prerelease": pre}
    e = escolher([r("a/x", "v1", "2026-01-01"), r("a/x", "v2", "2026-02-01"), r("a/y", "v9", "2026-03-01", True), r("a/y", "instalador-1", "2026-03-02"), r("a/z", "v3", "2026-01-15", nome="<img src=x onerror=1>[a](b)")])
    assert [(x["projeto"], x["versao"]) for x in e] == [("x", "v2"), ("z", "v3")] and not re.search(r"[<>\[\]]", e[1]["nome"])
    x = '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">%s</feed>'
    assert ler_videos(x % "") == []
    assert ler_videos(x % '<entry><yt:videoId>abcdefghijk</yt:videoId><title>Olá &lt;b&gt;</title><published>2026-01-02T03:04:05Z</published></entry><entry><yt:videoId>"x</yt:videoId></entry>') == [{"id": "abcdefghijk", "titulo": "Olá b", "data": "2026-01-02"}]
    v = [{"id": "abcdefghijk"}]
    assert juntar_videos([], [], False) == {"videos": []} and juntar_videos([], v, True) == {"videos": []} and juntar_videos(v, [], False) == {"videos": v}
    try: juntar_videos([], v, False); raise AssertionError("lost the videos")
    except ValueError: pass
    print("ok")


if __name__ == "__main__": teste() if sys.argv[1:] == ["--test"] else main()
