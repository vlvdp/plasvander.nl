# Persoonlijke site van Vincent

Statische site, gebouwd uit Markdown. Geen framework, geen afhankelijkheden.

- `stukken/`: blogstukken, één Markdown-bestand per stuk (`titel`, `datum`, `beschrijving` bovenaan; `concept: ja` houdt een stuk achter).
- `projecten/`: één bestand per project (`titel`, `beschrijving` van één korte regel, `groep`, `beeld`, `volgorde`, eventueel `link`; `verborgen: ja` houdt een project achter).
- `paginas/`: voorkant (`index.md`), Projecten, Over en Nu.
- `vast/`: stijl, letters, logo en beeld; wordt ongewijzigd overgenomen.
- `sjabloon.html`: het raam om elke pagina.
- `docs/`: de gebouwde site. Niet met de hand wijzigen.

Bouwen: `python3 bouw.py`
