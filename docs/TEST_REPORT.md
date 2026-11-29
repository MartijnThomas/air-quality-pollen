# Testverslag

Uitgevoerd op 28 november 2026 op macOS met Python 3.14.7, Home Assistant 2026.10.4 en pytest-homeassistant-custom-component 0.13.375.

- **105 tests geslaagd** voor versie 1.3.0.
- Gemeten dekking van `custom_components.ilm_eindhoven`: **97%** (560 statements, 15 niet uitgevoerd). De nieuwe AQI-module heeft 100% statementdekking.
- Ruff-codecontrole en formatteringscontrole geslaagd.
- Alle vijf JSON-bestanden geldig; Engelse vertaling gelijk aan `strings.json`.
- Testnetwerk geblokkeerd met pytest-socket; API-responsen worden gecontroleerd gesimuleerd.
- Afzonderlijke echte live API-test van de gebouwde client geslaagd: 21 stations en een actuele meetrij voor een gekozen station; zie `API_VALIDATION.md`.

## Functioneel gecontroleerd

Nieuw in 1.3.0: NL Weather-waarschuwingen omzetten naar het HaCasa-formaat; meerdere ernstcodes, kleur en volgorde, tijdzones, geldige lege bron, verlopen en toekomstige items, ongeldige bronvelden, storingen zonder valse nulwaarschuwingen, bronwijzigingen, herstel, vervallen zonder bronupdate, unload en bronkeuze in de opties. De daadwerkelijke forkfuncties voor bronkeuze, waarschuwingenuitlezing en bannergegevens zijn daarnaast uitgevoerd met synthetische omgezette waarschuwingen.

Nieuw in 1.2.0: pollenniveaus per soort, nul en ontbrekende data, daggemiddelden in plaats van piekwaarden, volledige kalenderdagen van 23/24/25 uur, verkeerd schema, ontbrekende morgenvoorspelling, standaard uit zonder API-call, bronstoringen en herstel, privacy van requests en een read-only HaCasa-export met werkelijke (ook hernoemde) sensor-ID's. De daadwerkelijke forkfuncties `outsideSources`, `pollenToday` en `POLLEN_WORD` zijn daarnaast uitgevoerd met 0–3-indices en `state_tomorrow`; de expliciete selectie werkt en nul/ontbrekende data worden door de fork verborgen.

Nieuw in 1.1.0: de optionele AQI-sensor voldoet aan de `device_class: aqi`-filter van de gebruikte HaCasa-fork. Gecontroleerd zijn US AQI-eenheden, expliciete modelbron, brondata zonder nulvervanging bij fouten, te oude/toekomstige data, nul als geldige index, standaard uit zonder extra API-verzoeken, uitsluitend openbare stationscoördinaten in een ingeschakeld verzoek, aparte diagnostiek zonder coördinaten, modelstoringen die ILM niet beïnvloeden, herstel, unload en inschakelen vanuit een bestaande configuratie.

De nieuwe AQI-client is ook rechtstreeks live getest. De actuele respons werd geaccepteerd als US AQI met een expliciet modeltijdstip. De HaCasa-weergave is niet visueel in de installatie van de gebruiker getest.

API-query voor een vast station, paginering, numerieke nul, null, ongeldige getallen, ontbrekende tijdzone, schemafouten, HTTP 429, verbindingsfouten, timeouts, verlopen/toekomstige meettijd, verkeerd station en geheel ontbrekende metingen.

Configuratieflow met afstanden en bevestiging, vrije keuze voor een ander station, gewijzigde thuislocatie die een ander standaardstation oplevert, een nabij maar verouderd station dat niet voorgeselecteerd wordt, dubbele configuratie, herstelbare verbindingsfout en bewerkbare opties.

Setup in echte Home Assistant met zes entiteiten onder één apparaat; stabiele registry-identificatie, correcte device classes, standaard eenheden en state classes, onbeschikbare UFP bij null, storing en herstel, geldige nul na herstel, te oude data, automatische setup-retry, diagnostiek, opties herladen en unload.

Een echte Home Assistant-automatisering met `air_quality.pm25_crossed_threshold` en de voorwaarde `air_quality.is_pm25_value`: geen actie vóór overschrijding, precies één actie na verhoging van PM2.5 over de ingestelde drempel.

## Niet uitgevoerd of nog afhankelijk van publicatie

Een visuele controle in de Home Assistant- en HaCasa-installatie van de gebruiker is niet uitgevoerd. HaCasa-compatibiliteit is gecontroleerd aan de openbare broncode op de in het API-verslag genoemde commit.

De GitHub Actions-controles voor **hassfest en HACS zijn geslaagd** op de gepubliceerde repository. Zie [de validatierun](https://github.com/MartijnThomas/ilm-eindhoven/actions/runs/46168854311). De Brands-controle is voor custom-repositoryontwikkeling expliciet overgeslagen en moet voor een standaardlisting alsnog slagen.

Een officiële HACS-listing is niet aangevraagd. Compatibiliteit met andere Home Assistant-versies is niet als getest voorgesteld.
