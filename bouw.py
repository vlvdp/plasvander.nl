#!/usr/bin/env python3
"""Bouwt de site: Markdown in stukken/, projecten/ en paginas/ wordt HTML in docs/.

Gebruik: python3 bouw.py
Alleen de standaardbibliotheek. Een stuk is een Markdown-bestand met bovenaan:

    ---
    titel: De titel
    datum: 2026-12-11
    beschrijving: Eén regel voor de lijst en de feed.
    ---

Een stuk met `concept: ja` wordt overgeslagen.
"""
import html
import re
import shutil
from datetime import date
from pathlib import Path

HIER = Path(__file__).parent
UIT = HIER / "docs"
BASIS = "https://plasvander.nl"
NAAM = "Vincent"
GROEPEN = ["Applicaties", "Infrastructuur", "Design", "Speelplaats"]
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
           "augustus", "september", "oktober", "november", "december"]


def lees(pad):
    """Geeft (velden, tekst) van een Markdown-bestand met kopregels tussen ---."""
    tekst = pad.read_text(encoding="utf-8")
    velden = {}
    if tekst.startswith("---\n"):
        kop, _, tekst = tekst[4:].partition("\n---\n")
        for regel in kop.splitlines():
            sleutel, _, waarde = regel.partition(":")
            if waarde:
                velden[sleutel.strip()] = waarde.strip()
    return velden, tekst


def binnen(t):
    """Opmaak binnen een regel: code, vet, cursief, afbeelding, link."""
    code = []

    def bewaar(m):
        code.append("<code>" + html.escape(m.group(1)) + "</code>")
        return f"\x00{len(code) - 1}\x00"

    t = re.sub(r"`([^`]+)`", bewaar, t)
    t = html.escape(t, quote=False)
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<img src="\2" alt="\1">', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: code[int(m.group(1))], t)


def markdown(tekst):
    """Kleine Markdown: koppen, alinea's, lijsten, citaten, codeblokken, kale HTML."""
    regels = tekst.splitlines()
    uit, i = [], 0
    while i < len(regels):
        r = regels[i]
        if not r.strip():
            i += 1
        elif r.startswith("```"):
            blok = []
            i += 1
            while i < len(regels) and not regels[i].startswith("```"):
                blok.append(regels[i])
                i += 1
            i += 1
            uit.append("<pre><code>" + html.escape("\n".join(blok)) + "</code></pre>")
        elif r.startswith("<"):
            blok = []
            while i < len(regels) and regels[i].strip():
                blok.append(regels[i])
                i += 1
            uit.append("\n".join(blok))
        elif m := re.match(r"(#{1,3}) (.+)", r):
            n = len(m.group(1)) + 1  # de titel van de pagina is al h1
            uit.append(f"<h{n}>{binnen(m.group(2))}</h{n}>")
            i += 1
        elif re.match(r"(-|\d+\.) ", r):
            soort = "ul" if r.startswith("- ") else "ol"
            punten = []
            while i < len(regels) and (m := re.match(r"(?:-|\d+\.) (.+)", regels[i])):
                punten.append(f"<li>{binnen(m.group(1))}</li>")
                i += 1
            uit.append(f"<{soort}>\n" + "\n".join(punten) + f"\n</{soort}>")
        elif r.startswith(">"):
            blok = []
            while i < len(regels) and regels[i].startswith(">"):
                blok.append(regels[i].lstrip("> "))
                i += 1
            uit.append("<blockquote><p>" + binnen(" ".join(blok)) + "</p></blockquote>")
        else:
            blok = []
            while i < len(regels) and regels[i].strip() and not re.match(
                    r"(#{1,3} |```|<|>|- |\d+\. )", regels[i]):
                blok.append(regels[i].strip())
                i += 1
            uit.append("<p>" + binnen(" ".join(blok)) + "</p>")
    return "\n".join(uit)


def datum_tekst(d):
    return f"{d.day} {MAANDEN[d.month - 1]} {d.year}"


def pagina(sjabloon, bestand, titel, beschrijving, inhoud, hier=""):
    kop = NAAM if not titel else f"{titel} · {NAAM}"
    tekst = (sjabloon.replace("{{kop}}", html.escape(kop))
             .replace("{{beschrijving}}", html.escape(beschrijving, quote=True))
             .replace("{{inhoud}}", inhoud))
    if hier:
        tekst = tekst.replace(f'href="{hier}"', f'href="{hier}" aria-current="page"')
    (UIT / bestand).write_text(tekst, encoding="utf-8")


def bouw():
    if UIT.exists():
        shutil.rmtree(UIT)
    shutil.copytree(HIER / "vast", UIT)
    sjabloon = (HIER / "sjabloon.html").read_text(encoding="utf-8")

    # Stukken
    stukken = []
    for pad in sorted((HIER / "stukken").glob("*.md")):
        velden, tekst = lees(pad)
        if velden.get("concept") == "ja":
            continue
        stukken.append({
            "slug": pad.stem,
            "titel": velden["titel"],
            "datum": date.fromisoformat(velden["datum"]),
            "beschrijving": velden.get("beschrijving", ""),
            "html": markdown(tekst),
        })
    stukken.sort(key=lambda s: (s["datum"], s["slug"]), reverse=True)
    namen = {"index", "stukken", "404"} | {p.stem for p in (HIER / "paginas").glob("*.md")}
    for s in stukken:
        if s["slug"] in namen:
            raise SystemExit(f"stukken/{s['slug']}.md heeft dezelfde naam als een pagina")
        inhoud = (f'<article class="stuk">\n<h1>{html.escape(s["titel"])}</h1>\n'
                  f'<p class="label"><time datetime="{s["datum"]}">{datum_tekst(s["datum"])}</time></p>\n'
                  f'{s["html"]}\n</article>')
        pagina(sjabloon, s["slug"] + ".html", s["titel"], s["beschrijving"], inhoud)

    # Lijst van stukken per jaar
    lijst, jaar = [], None
    for s in stukken:
        if s["datum"].year != jaar:
            if jaar:
                lijst.append("</ul>")
            jaar = s["datum"].year
            lijst.append(f'<h2 class="label">{jaar}</h2>\n<ul class="lijst">')
        lijst.append(
            f'<li><a href="{s["slug"]}.html">{html.escape(s["titel"])}</a> '
            f'<time class="mono klein" datetime="{s["datum"]}">'
            f'{s["datum"].day} {MAANDEN[s["datum"].month - 1][:3]}</time></li>')
    if jaar:
        lijst.append("</ul>")
    lijst = "\n".join(lijst) or "<p>Nog geen stukken.</p>"

    # Voorkant: de tekst uit paginas/index.md als die er is, dan de lijst
    velden, tekst = lees(HIER / "paginas" / "index.md")
    intro = f'<section class="intro">\n{markdown(tekst)}\n</section>\n' if tekst.strip() else ""
    inhoud = f'{intro}<section class="groep">\n{lijst}\n</section>'
    pagina(sjabloon, "index.html", "", velden.get("beschrijving", ""), inhoud, "index.html")

    # Projecten: per groep een lijst met titel en één regel, elk met een eigen pagina.
    # Een project met `verborgen: ja` wordt overgeslagen.
    projecten = []
    for pad in (HIER / "projecten").glob("*.md"):
        velden, tekst = lees(pad)
        if velden.get("verborgen") == "ja":
            continue
        if velden.get("groep") not in GROEPEN:
            raise SystemExit(f"projecten/{pad.name}: groep moet een van {GROEPEN} zijn")
        projecten.append({**velden, "slug": pad.stem, "html": markdown(tekst)})
    projecten.sort(key=lambda p: int(p.get("volgorde", 99)))
    for p in projecten:
        if p["slug"] in namen or any(p["slug"] == s["slug"] for s in stukken):
            raise SystemExit(f"projecten/{p['slug']}.md heeft dezelfde naam als een andere pagina")
        titel, regel = html.escape(p["titel"]), html.escape(p["beschrijving"])
        figuur = f'<figure><img src="beeld/{p["beeld"]}" alt="Beeld van {titel}"></figure>\n' if p.get("beeld") else ""
        link = (f'\n<p><a href="{p["link"]}">{p["link"].split("//")[1]} →</a></p>'
                if p.get("link") else "")
        if p.get("open"):  # iets wat op deze site zelf te gebruiken is
            link += f'\n<p><a href="{p["open"]}">{html.escape(p.get("open_tekst", "Openen"))} →</a></p>'
        inhoud = (f'<article class="stuk">\n<p class="label"><a href="projecten.html">← Projecten</a></p>\n'
                  f'<h1>{titel}</h1>\n{figuur}{p["html"]}{link}\n</article>')
        pagina(sjabloon, p["slug"] + ".html", p["titel"], p["beschrijving"], inhoud)
    overzicht = []
    for groep in GROEPEN:
        regels = "\n".join(
            f'<li><a href="{p["slug"]}.html">{html.escape(p["titel"])}</a>'
            f'<span>{html.escape(p["beschrijving"])}</span></li>'
            for p in projecten if p["groep"] == groep)
        overzicht.append(f'<section class="groep">\n<h2 class="label">{groep}</h2>\n'
                         f'<ul class="lijst projecten">\n{regels}\n</ul>\n</section>')
    overzicht = "\n".join(overzicht)

    # Overige pagina's
    for pad in sorted((HIER / "paginas").glob("*.md")):
        if pad.stem == "index":
            continue
        velden, tekst = lees(pad)
        extra = overzicht if pad.stem == "projecten" else ""
        inhoud = (f'<article class="stuk">\n<h1>{html.escape(velden["titel"])}</h1>\n'
                  f'{markdown(tekst)}\n{extra}\n</article>')
        pagina(sjabloon, pad.stem + ".html", velden["titel"], velden.get("beschrijving", ""),
               inhoud, pad.stem + ".html")

    # Feed (Atom)
    items = []
    for s in stukken[:20]:
        adres = f"{BASIS}/{s['slug']}"
        items.append(
            f"<entry>\n<title>{html.escape(s['titel'])}</title>\n<link href=\"{adres}\"/>\n"
            f"<id>{adres}</id>\n<updated>{s['datum']}T00:00:00Z</updated>\n"
            f"<summary>{html.escape(s['beschrijving'])}</summary>\n"
            f"<content type=\"html\">{html.escape(s['html'])}</content>\n</entry>")
    bijgewerkt = stukken[0]["datum"] if stukken else date.today()
    feed = (f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f"<title>{NAAM}</title>\n<link href=\"{BASIS}/\"/>\n"
            f"<link rel=\"self\" href=\"{BASIS}/feed.xml\"/>\n<id>{BASIS}/</id>\n"
            f"<updated>{bijgewerkt}T00:00:00Z</updated>\n<author><name>{NAAM}</name></author>\n"
            + "\n".join(items) + "\n</feed>\n")
    (UIT / "feed.xml").write_text(feed, encoding="utf-8")
    print(f"{len(stukken)} stukken, {len(projecten)} projecten -> {UIT}")


if __name__ == "__main__":
    bouw()
