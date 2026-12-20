"""Writes README.md and readme_i18n/ from one layout and one table of texts, plus the language card in each language.
Usage: python scripts/readme.py   (--test only checks). Standard library only, works offline.
The pictures in assets/ come from the real websites and the real app."""
import os, re, sys
import xml.dom.minidom

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPOS = ["kcu-stack", "kcu-agentes", "kcu-ia-local", "kcu-automacoes", "kcu-automaticos", "kcu-window", "kcu-painel-pcs"]
T = {
"en": {"n": "English", "lab": "en", "lema": "Beekeeper by profession. Builder by passion. Powered by AI.",
  "sobre": "I'm a beekeeper from Portugal. I build apps with AI, automate my own work and run a homelab at home.<br/>I decide what gets built, test it on my own machines and use AI agents to write most of the code.",
  "est": "You record. The Studio edits.", "estd": "<b>KCU Estúdio</b> is an AI video studio for Windows that runs on your own computer: timeline editor, animated captions, narration and ready-made video styles.<br/>The app is in Portuguese. There is a free plan with no key and no time limit.",
  "clips": "The same recording: raw, and edited with two of the app's styles.", "editor": "The KCU Estúdio editor, version 1.9.9", "links": ["Website", "Download", "Guide"],
  "labt": "My homelab", "labd": "A small rack and a few computers at home. Each machine has one job, and what can run at home runs at home.",
  "maq": [("Mini PC with Proxmox", "the services that stay on: DNS, automations, monitoring"), ("Gaming PC", "image, video and 3D with AI, and games"), ("Work PC", "AI agents, the video studio and my apps"), ("Mac mini", "text AI, always on"), ("Old laptop", "only serves my public websites")],
  "ver": "See the homelab website", "fer": "Free tools I share", "ferd": ["what runs on each machine at home", "how I organise my AI agents", "AI that runs on your own PC", "ready-to-use automations", "scheduled jobs that look after the PCs", "Windows apps in your browser or phone", "one panel for all the PCs"],
  "org": "The product lives in {e}, the free tools in {l} and the security and organisation products in {s}.", "dia": "What I use every day", "todas": "See all the tools", "h": ["Languages", "AI and automation", "Infrastructure"],
  "ling": "What my projects are written in", "med": "Measured across all my projects, public and private. Much of it is written by AI, under my direction.",
  "fora": "Beyond code", "forad": "When I'm not building software, I'm taking care of bees. Both teach the same thing: patience, consistency, and watching how small parts work together.",
  "cel": "Every cell is a real day on GitHub. The bee collects pollen where I worked and takes it home.", "views": "views", "com": "community", "site": "Website"},
"pt-PT": {"n": "Português (Portugal)", "lab": "pt", "lema": "Apicultor de profissão. Construtor por paixão. Com a ajuda da IA.",
  "sobre": "Sou apicultor em Portugal. Faço aplicações com IA, automatizo o meu trabalho e tenho um homelab em casa.<br/>Decido o que se constrói, testo nas minhas máquinas e uso agentes de IA para escrever a maior parte do código.",
  "est": "Tu gravas. O Estúdio edita.", "estd": "O <b>KCU Estúdio</b> é um estúdio de vídeo com IA para Windows que corre no teu computador: editor com linha do tempo, legendas animadas, narração e estilos de vídeo prontos.<br/>Há um plano Grátis, sem key e sem prazo.",
  "clips": "A mesma gravação: em bruto e editada com dois dos estilos da app.", "editor": "O Editor do KCU Estúdio, versão 1.9.9", "links": ["Página", "Descarregar", "Guia"],
  "labt": "O meu homelab", "labd": "Um rack pequeno e alguns computadores em casa. Cada máquina tem uma função, e o que pode correr em casa corre em casa.",
  "maq": [("Mini PC com Proxmox", "os serviços sempre ligados: DNS, automações, vigias"), ("PC de jogos", "imagem, vídeo e 3D com IA, e jogos"), ("PC de trabalho", "agentes de IA, o estúdio de vídeo e as minhas apps"), ("Mac mini", "IA de texto, sempre ligado"), ("Portátil antigo", "só serve os meus sites públicos")],
  "ver": "Ver o site do homelab", "fer": "Ferramentas grátis que partilho", "ferd": ["o que corre em cada máquina cá de casa", "como organizo os meus agentes de IA", "IA que corre no teu PC", "automações prontas a usar", "tarefas marcadas que cuidam dos PCs", "apps do Windows no browser ou no telemóvel", "um painel para todos os PCs"],
  "org": "O produto está no {e}, as ferramentas grátis no {l} e os produtos de segurança e organização na {s}.", "dia": "Uso todos os dias", "todas": "Ver todas as ferramentas", "h": ["Linguagens", "IA e automação", "Infraestrutura"],
  "ling": "Em que estão escritos os meus projetos", "med": "Medido em todos os meus projetos, públicos e privados. Grande parte é escrita pela IA, com a minha direção.",
  "fora": "Fora do código", "forad": "Quando não estou a fazer software, estou a tratar das abelhas. As duas coisas ensinam o mesmo: paciência, constância e atenção a como as peças pequenas trabalham juntas.",
  "cel": "Cada célula é um dia verdadeiro no GitHub. A abelha recolhe pólen onde trabalhei e leva-o para casa.", "views": "visitas", "com": "comunidade", "site": "Site"},
"pt-BR": {"n": "Português (Brasil)", "lab": "pt", "lema": "Apicultor de profissão. Construtor por paixão. Com a ajuda da IA.",
  "sobre": "Sou apicultor em Portugal. Crio aplicativos com IA, automatizo meu trabalho e tenho um homelab em casa.<br/>Eu decido o que será construído, testo nas minhas máquinas e uso agentes de IA para escrever a maior parte do código.",
  "est": "Você grava. O Estúdio edita.", "estd": "O <b>KCU Estúdio</b> é um estúdio de vídeo com IA para Windows que roda no seu computador: editor com linha do tempo, legendas animadas, narração e estilos de vídeo prontos.<br/>O aplicativo está em português de Portugal. Há um plano grátis, sem chave e sem prazo.",
  "clips": "A mesma gravação: original e editada com dois dos estilos do aplicativo.", "editor": "O Editor do KCU Estúdio, versão 1.9.9", "links": ["Site", "Baixar", "Guia"],
  "labt": "Meu homelab", "labd": "Um rack pequeno e alguns computadores em casa. Cada máquina tem uma função, e o que pode rodar em casa roda em casa.",
  "maq": [("Mini PC com Proxmox", "os serviços sempre ligados: DNS, automações, monitoramento"), ("PC gamer", "imagem, vídeo e 3D com IA, e jogos"), ("PC de trabalho", "agentes de IA, o estúdio de vídeo e meus aplicativos"), ("Mac mini", "IA de texto, sempre ligado"), ("Notebook antigo", "só hospeda meus sites públicos")],
  "ver": "Ver o site do homelab", "fer": "Ferramentas grátis que compartilho", "ferd": ["o que roda em cada máquina aqui de casa", "como organizo meus agentes de IA", "IA que roda no seu PC", "automações prontas para usar", "tarefas agendadas que cuidam dos PCs", "aplicativos do Windows no navegador ou no celular", "um painel para todos os PCs"],
  "org": "O produto está no {e}, as ferramentas grátis no {l} e os produtos de segurança e organização na {s}.", "dia": "Uso todos os dias", "todas": "Ver todas as ferramentas", "h": ["Linguagens", "IA e automação", "Infraestrutura"],
  "ling": "Em que meus projetos são escritos", "med": "Medido em todos os meus projetos, públicos e privados. Grande parte é escrita pela IA, sob minha direção.",
  "fora": "Além do código", "forad": "Quando não estou criando software, estou cuidando das abelhas. As duas coisas ensinam o mesmo: paciência, constância e atenção a como as peças pequenas trabalham juntas.",
  "cel": "Cada célula é um dia real no GitHub. A abelha coleta pólen onde trabalhei e leva para casa.", "views": "visitas", "com": "comunidade", "site": "Site"},
"es": {"n": "Español", "lab": "en", "lema": "Apicultor de profesión. Creador por pasión. Con la ayuda de la IA.",
  "sobre": "Soy apicultor en Portugal. Creo aplicaciones con IA, automatizo mi trabajo y tengo un homelab en casa.<br/>Yo decido qué se construye, lo pruebo en mis máquinas y uso agentes de IA para escribir la mayor parte del código.",
  "est": "Tú grabas. El Estudio edita.", "estd": "<b>KCU Estúdio</b> es un estudio de vídeo con IA para Windows que funciona en tu propio ordenador: editor con línea de tiempo, subtítulos animados, narración y estilos de vídeo listos para usar.<br/>La aplicación está en portugués. Hay un plan gratuito, sin clave y sin límite de tiempo.",
  "clips": "La misma grabación: en bruto y editada con dos de los estilos de la aplicación.", "editor": "El editor de KCU Estúdio, versión 1.9.9", "links": ["Página", "Descargar", "Guía"],
  "labt": "Mi homelab", "labd": "Un rack pequeño y algunos ordenadores en casa. Cada máquina tiene una función, y lo que puede funcionar en casa funciona en casa.",
  "maq": [("Mini PC con Proxmox", "los servicios siempre encendidos: DNS, automatizaciones, supervisión"), ("PC de juegos", "imagen, vídeo y 3D con IA, y juegos"), ("PC de trabajo", "agentes de IA, el estudio de vídeo y mis aplicaciones"), ("Mac mini", "IA de texto, siempre encendido"), ("Portátil antiguo", "solo aloja mis sitios web públicos")],
  "ver": "Ver el sitio del homelab", "fer": "Herramientas gratuitas que comparto", "ferd": ["qué funciona en cada máquina de casa", "cómo organizo mis agentes de IA", "IA que funciona en tu propio PC", "automatizaciones listas para usar", "tareas programadas que cuidan de los PC", "aplicaciones de Windows en el navegador o el móvil", "un panel para todos los PC"],
  "org": "El producto está en {e}, las herramientas gratuitas en {l} y los productos de seguridad y organización en {s}.", "dia": "Lo que uso cada día", "todas": "Ver todas las herramientas", "h": ["Lenguajes", "IA y automatización", "Infraestructura"],
  "ling": "En qué están escritos mis proyectos", "med": "Medido en todos mis proyectos, públicos y privados. Gran parte la escribe la IA, bajo mi dirección.",
  "fora": "Más allá del código", "forad": "Cuando no estoy creando software, estoy cuidando de las abejas. Ambas cosas enseñan lo mismo: paciencia, constancia y atención a cómo las piezas pequeñas trabajan juntas.",
  "cel": "Cada celda es un día real en GitHub. La abeja recoge polen donde trabajé y lo lleva a casa.", "views": "visitas", "com": "comunidad", "site": "Web"},
"fr": {"n": "Français", "lab": "en", "lema": "Apiculteur de métier. Créateur par passion. Avec l'aide de l'IA.",
  "sobre": "Je suis apiculteur au Portugal. Je crée des applications avec l'IA, j'automatise mon travail et j'ai un homelab à la maison.<br/>Je décide de ce qui est construit, je le teste sur mes machines et des agents IA écrivent la plus grande partie du code.",
  "est": "Vous filmez. Le Studio monte.", "estd": "<b>KCU Estúdio</b> est un studio vidéo avec IA pour Windows qui fonctionne sur votre propre ordinateur : éditeur avec timeline, sous-titres animés, narration et styles vidéo prêts à l'emploi.<br/>L'application est en portugais. Il existe une offre gratuite, sans clé et sans limite de durée.",
  "clips": "Le même enregistrement : brut, puis monté avec deux des styles de l'application.", "editor": "L'éditeur de KCU Estúdio, version 1.9.9", "links": ["Site", "Télécharger", "Guide"],
  "labt": "Mon homelab", "labd": "Un petit rack et quelques ordinateurs à la maison. Chaque machine a un rôle, et ce qui peut tourner à la maison tourne à la maison.",
  "maq": [("Mini PC avec Proxmox", "les services toujours allumés : DNS, automatisations, surveillance"), ("PC de jeu", "image, vidéo et 3D avec l'IA, et les jeux"), ("PC de travail", "agents IA, le studio vidéo et mes applications"), ("Mac mini", "IA de texte, toujours allumé"), ("Ancien portable", "héberge uniquement mes sites publics")],
  "ver": "Voir le site du homelab", "fer": "Outils gratuits que je partage", "ferd": ["ce qui tourne sur chaque machine à la maison", "comment j'organise mes agents IA", "une IA qui tourne sur votre PC", "des automatisations prêtes à l'emploi", "des tâches planifiées qui s'occupent des PC", "des applications Windows dans le navigateur ou sur le téléphone", "un tableau de bord pour tous les PC"],
  "org": "Le produit se trouve dans {e}, les outils gratuits dans {l} et les produits de sécurité et d'organisation dans {s}.", "dia": "Ce que j'utilise chaque jour", "todas": "Voir tous les outils", "h": ["Langages", "IA et automatisation", "Infrastructure"],
  "ling": "Les langages de mes projets", "med": "Mesuré sur tous mes projets, publics et privés. Une grande partie est écrite par l'IA, sous ma direction.",
  "fora": "Au-delà du code", "forad": "Quand je ne crée pas de logiciels, je m'occupe des abeilles. Les deux enseignent la même chose : la patience, la constance et l'attention à la façon dont les petites pièces travaillent ensemble.",
  "cel": "Chaque cellule est un vrai jour sur GitHub. L'abeille récolte le pollen là où j'ai travaillé et le rapporte à la ruche.", "views": "visites", "com": "communauté", "site": "Site"},
"de": {"n": "Deutsch", "lab": "en", "lema": "Imker von Beruf. Entwickler aus Leidenschaft. Mit Hilfe von KI.",
  "sobre": "Ich bin Imker in Portugal. Ich baue Apps mit KI, automatisiere meine Arbeit und betreibe ein Homelab zu Hause.<br/>Ich entscheide, was gebaut wird, teste es auf meinen eigenen Rechnern und lasse KI-Agenten den größten Teil des Codes schreiben.",
  "est": "Du nimmst auf. Das Studio schneidet.", "estd": "<b>KCU Estúdio</b> ist ein KI-Videostudio für Windows, das auf deinem eigenen Computer läuft: Editor mit Zeitleiste, animierte Untertitel, Sprecherstimme und fertige Videostile.<br/>Die App ist auf Portugiesisch. Es gibt einen kostenlosen Plan, ohne Schlüssel und ohne Zeitlimit.",
  "clips": "Dieselbe Aufnahme: unbearbeitet und mit zwei Stilen der App geschnitten.", "editor": "Der Editor von KCU Estúdio, Version 1.9.9", "links": ["Website", "Herunterladen", "Anleitung"],
  "labt": "Mein Homelab", "labd": "Ein kleines Rack und ein paar Computer zu Hause. Jeder Rechner hat eine Aufgabe, und was zu Hause laufen kann, läuft zu Hause.",
  "maq": [("Mini-PC mit Proxmox", "die Dienste, die immer laufen: DNS, Automatisierungen, Überwachung"), ("Gaming-PC", "Bild, Video und 3D mit KI, und Spiele"), ("Arbeits-PC", "KI-Agenten, das Videostudio und meine Apps"), ("Mac mini", "Text-KI, immer eingeschaltet"), ("Alter Laptop", "stellt nur meine öffentlichen Websites bereit")],
  "ver": "Zur Homelab-Website", "fer": "Kostenlose Werkzeuge, die ich teile", "ferd": ["was auf jedem Rechner zu Hause läuft", "wie ich meine KI-Agenten organisiere", "KI, die auf deinem eigenen PC läuft", "fertige Automatisierungen", "geplante Aufgaben, die sich um die PCs kümmern", "Windows-Apps im Browser oder auf dem Handy", "eine Übersicht für alle PCs"],
  "org": "Das Produkt liegt bei {e}, die kostenlosen Werkzeuge bei {l} und die Produkte für Sicherheit und Organisation bei {s}.", "dia": "Was ich jeden Tag nutze", "todas": "Alle Werkzeuge ansehen", "h": ["Sprachen", "KI und Automatisierung", "Infrastruktur"],
  "ling": "Womit meine Projekte geschrieben sind", "med": "Gemessen über alle meine Projekte, öffentliche und private. Vieles davon schreibt die KI unter meiner Leitung.",
  "fora": "Jenseits des Codes", "forad": "Wenn ich keine Software baue, kümmere ich mich um Bienen. Beides lehrt dasselbe: Geduld, Beständigkeit und ein Auge dafür, wie kleine Teile zusammenarbeiten.",
  "cel": "Jede Zelle ist ein echter Tag auf GitHub. Die Biene sammelt Pollen, wo ich gearbeitet habe, und bringt ihn nach Hause.", "views": "Aufrufe", "com": "Community", "site": "Website"},
"it": {"n": "Italiano", "lab": "en", "lema": "Apicoltore di professione. Creatore per passione. Con l'aiuto dell'IA.",
  "sobre": "Sono un apicoltore in Portogallo. Creo app con l'IA, automatizzo il mio lavoro e ho un homelab in casa.<br/>Decido io cosa costruire, lo provo sulle mie macchine e uso agenti IA per scrivere la maggior parte del codice.",
  "est": "Tu registri. Lo Studio monta.", "estd": "<b>KCU Estúdio</b> è uno studio video con IA per Windows che funziona sul tuo computer: editor con timeline, sottotitoli animati, narrazione e stili video pronti all'uso.<br/>L'app è in portoghese. C'è un piano gratuito, senza chiave e senza limiti di tempo.",
  "clips": "La stessa registrazione: grezza e montata con due degli stili dell'app.", "editor": "L'editor di KCU Estúdio, versione 1.9.9", "links": ["Sito", "Scarica", "Guida"],
  "labt": "Il mio homelab", "labd": "Un piccolo rack e alcuni computer in casa. Ogni macchina ha un compito, e ciò che può girare in casa gira in casa.",
  "maq": [("Mini PC con Proxmox", "i servizi sempre accesi: DNS, automazioni, monitoraggio"), ("PC da gioco", "immagini, video e 3D con l'IA, e giochi"), ("PC da lavoro", "agenti IA, lo studio video e le mie app"), ("Mac mini", "IA testuale, sempre acceso"), ("Vecchio portatile", "ospita solo i miei siti pubblici")],
  "ver": "Vedi il sito dell'homelab", "fer": "Strumenti gratuiti che condivido", "ferd": ["cosa gira su ogni macchina in casa", "come organizzo i miei agenti IA", "IA che gira sul tuo PC", "automazioni pronte all'uso", "attività pianificate che si prendono cura dei PC", "app Windows nel browser o sul telefono", "un pannello per tutti i PC"],
  "org": "Il prodotto si trova in {e}, gli strumenti gratuiti in {l} e i prodotti di sicurezza e organizzazione in {s}.", "dia": "Cosa uso ogni giorno", "todas": "Vedi tutti gli strumenti", "h": ["Linguaggi", "IA e automazione", "Infrastruttura"],
  "ling": "In cosa sono scritti i miei progetti", "med": "Misurato su tutti i miei progetti, pubblici e privati. Gran parte è scritta dall'IA, sotto la mia direzione.",
  "fora": "Oltre il codice", "forad": "Quando non creo software, mi prendo cura delle api. Entrambe le cose insegnano lo stesso: pazienza, costanza e attenzione a come le piccole parti lavorano insieme.",
  "cel": "Ogni cella è un giorno reale su GitHub. L'ape raccoglie il polline dove ho lavorato e lo porta a casa.", "views": "visite", "com": "comunità", "site": "Sito"},
}


def ficheiro(k):
    return "README.md" if k == "en" else f"readme_i18n/README.{k}.md"


def imagem(b, nome, alt, w, claro=None, ext="webp"):
    """Com a versão parada para quem pede menos movimento e, se houver, a do tema claro."""
    fontes = "".join(f'<source media="(prefers-reduced-motion: reduce){m}" srcset="{b}assets/{n}-static.{ext}">' for n, m in (([(claro, " and (prefers-color-scheme: light)")] if claro else []) + [(nome, "")]))
    if claro:
        fontes += f'<source media="(prefers-color-scheme: light)" srcset="{b}assets/{claro}.{ext}">'
    return f'<picture>{fontes}<img alt="{alt}" src="{b}assets/{nome}.{ext}" width="{w}"></picture>'


def pagina(k, icones):
    t, b = T[k], "./" if k == "en" else "../"
    selo = lambda txt, v, cor, logo, url: f'<a href="{url}"><img alt="{txt}: {v}" src="https://img.shields.io/badge/{txt}-{v.replace(" ", "_")}-{cor}?style=flat-square&labelColor=black&logo={logo}&logoColor=white"></a>'
    selos = " ".join((selo(t["site"], "gguerreiro232.com", "FF2D20", "safari", "https://gguerreiro232.com"), selo("YouTube", "KCU Lab", "FF0000", "youtube", "https://www.youtube.com/@KCUuLab"),
                      selo("Discord", t["com"], "5865F2", "discord", "https://discord.gg/PB48nVT9Ze"), selo("Instagram", "kcuu.lab", "E4405F", "instagram", "https://www.instagram.com/kcuu.lab/"),
                      selo("GitHub", "KCU Lab", "E2B04A", "github", "https://github.com/KCUuLAB")))
    linguas = " · ".join(f"<b>{v['n']}</b>" if i == k else f'<a href="{b}{ficheiro(i)}">{v["n"]}</a>' for i, v in T.items())
    org = t["org"].format(e='<a href="https://github.com/KCU-Estudio">KCU Estúdio</a>', l='<a href="https://github.com/KCUuLAB">KCU Lab</a>', s='<a href="https://github.com/KCUServices">KCU Services</a>')
    ic = icones.replace("./icones/", b + "icones/").replace("{todas}", t["todas"])
    for i, h in enumerate(t["h"]):
        ic = ic.replace("{h%d}" % i, h)
    urls = ("https://lab.gguerreiro232.com/estudio/", "https://github.com/KCU-Estudio/kcu-studio/releases/latest", "https://github.com/KCU-Estudio/kcu-studio")
    linhas = lambda pares: "\n".join(f"  <tr><td>{a}</td><td>{d}</td></tr>" for a, d in pares)
    return f'''<h1 align="center">{imagem(b, "name-dark", "Gabriel Guerreiro", 960, "name-light")}</h1>

<p align="center"><b>{t["lema"]}</b></p>

<p align="center">{t["sobre"]}</p>

<p align="center">
  {selos}
  <img alt="{t["views"]}" src="https://komarev.com/ghpvc/?username=kachauu&label={t["views"]}&color=E2B04A&style=flat-square">
</p>

<p align="center"><sub>{linguas}</sub></p>

<p align="center"><a href="{urls[0]}"><img alt="KCU Estúdio. {t["est"]}" src="{b}assets/studio-{k}.webp" width="960"></a></p>

<p align="center">{t["estd"]}</p>

<p align="center">{imagem(b, "clips", t["clips"], 760)}</p>
<p align="center"><sub>{t["clips"]}</sub></p>

<p align="center"><a href="{urls[2]}"><img alt="{t["editor"]}" src="{b}assets/editor.webp" width="860"></a></p>
<p align="center"><sub>{t["editor"]}</sub></p>

<p align="center">{" · ".join(f'<a href="{u}"><b>{n}</b></a>' for n, u in zip(t["links"], urls))}</p>

<p align="center"><a href="https://homelab.gguerreiro232.com/">{imagem(b, "homelab-" + t["lab"], t["labt"], 960)}</a></p>

<p align="center">{t["labd"]}</p>

<table align="center">
{linhas((f"<b>{a}</b>", d) for a, d in t["maq"])}
</table>

<p align="center"><a href="https://homelab.gguerreiro232.com/"><b>{t["ver"]}</b></a></p>

<h2 align="center">{t["fer"]}</h2>

<table align="center">
{linhas((f'<a href="https://github.com/KCUuLAB/{r}"><b>{r}</b></a>', d) for r, d in zip(REPOS, t["ferd"]))}
</table>

<p align="center"><sub>{org}</sub></p>

<h2 align="center">{t["dia"]}</h2>
{ic}
<p align="center">
  <img src="{b}assets/languages-{k}.svg" alt="{t["ling"]}" width="420">
</p>
<p align="center"><sub>{t["med"]}</sub></p>

<h2 align="center">🐝 {t["fora"]}</h2>

<p align="center">{t["forad"]}</p>

<p align="center">{imagem(b, "animations/bee-contributions-dark", t["cel"], 900, "animations/bee-contributions-light", "svg").replace("-dark-static", "-static").replace("-light-static", "-static")}</p>
<p align="center"><sub>{t["cel"]}</sub></p>
'''


def linguagens(titulo, s):
    """linguagens.svg é refeito todos os meses por outra tarefa: daqui só mudam o título e as cores."""
    s, n = re.subn(r'(aria-label="|class="t">)[^"<]+', lambda m: m.group(1) + titulo, s)
    if n != 2:
        raise ValueError("linguagens.svg changed format")
    return s.replace("#ff7a3d", "#efefed").replace("#0d1117", "#0a0a0a")


def main(gravar=True):
    ler = lambda f: open(os.path.join(RAIZ, f), encoding="utf-8").read()
    icones, ling, feitos, forma = ler("scripts/icones.html"), ler("linguagens.svg"), {}, None
    for k, t in T.items():
        assert t.keys() == T["en"].keys() and len(t["maq"]) == 5 and len(t["ferd"]) == len(REPOS), k
        svg = linguagens(t["ling"], ling)
        xml.dom.minidom.parseString(svg.encode())
        feitos[f"assets/languages-{k}.svg"] = svg
        p = feitos[ficheiro(k)] = pagina(k, icones)
        tags = re.findall(r"</?[a-z]+\d?", p)
        forma = forma or sorted(tags)
        assert sorted(tags) == forma and "{" not in p, f"{k}: different structure"
    for f, p in feitos.items():               # todos os caminhos relativos têm de existir antes de gravar
        if f.endswith(".md"):
            for u in re.findall(r'(?:src|srcset|href)="(\.[^"]+)"', p):
                u = os.path.normpath(os.path.join(os.path.dirname(f), u)).replace("\\", "/")
                assert u in feitos or os.path.exists(os.path.join(RAIZ, u)), f"{f}: {u}"
    if gravar:
        for f, p in feitos.items():
            with open(os.path.join(RAIZ, f), "w", encoding="utf-8", newline="\n") as h:
                h.write(p)
    print("ok", len(feitos), "files")


if __name__ == "__main__":
    main(sys.argv[1:] != ["--test"])
