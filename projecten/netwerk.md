---
titel: Netwerk voor een kantoor
beschrijving: Een voorbeeld: niets open naar buiten, reclame buiten de deur.
groep: Infrastructuur
beeld: netwerk.png
volgorde: 2
---

Een voorbeeld van hoe ik een netwerk inricht, getekend voor een verzonnen kantoor met twaalf werkplekken. Wat binnen is, blijft binnen, en wat naar buiten praat, is gekozen.

## Van buiten naar binnen

Er staat geen poort open. Een kleine server buiten de deur geeft het versleutelde verkeer door, over een tunnel die van binnenuit wordt opgezet. Binnen vraagt één voordeur om je account; daarachter staan de toepassingen. Gasten krijgen een eigen wifi, los van de rest.

## Reclame en telemetrie buiten de deur

<figure><img src="beeld/netwerk-filter.png" alt="Schema: een apparaat vraagt een naam op, het filter geeft hem door aan een Europese dienst of geeft geen antwoord als de naam op een lijst staat" loading="lazy"></figure>

Elk apparaat vraagt eerst een naam op voordat het verbinding maakt. Staat die naam op een lijst, dan komt er geen antwoord. Dat werkt voor alles op het netwerk, ook voor apparaten waar je zelf niets op kunt instellen, zoals een printer of een scherm.

## Back-ups en bewaking

Elke nacht een back-up naar de opslag, en daarna versleuteld naar buiten de deur. De servers melden zich elke minuut bij een wachter buiten; een storing komt als bericht.

Een netwerk dat je niet kunt uitleggen, kun je niet beheren. Daarom staat alles op één plek beschreven.
