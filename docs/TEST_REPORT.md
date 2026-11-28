# Testverslag

Uitgevoerd op 28 november 2026 op macOS met Python 3.14.7, Home Assistant 2026.10.4 en pytest-homeassistant-custom-component 0.13.375.

- **44 tests geslaagd**.
- Gemeten dekking van `custom_components.ilm_eindhoven`: **97%** (218 statements, 7 niet uitgevoerd).
- Ruff-codecontrole en formatteringscontrole geslaagd.
- Alle vijf JSON-bestanden geldig; Engelse vertaling gelijk aan `strings.json`.
- Testnetwerk geblokkeerd met pytest-socket; API-responsen worden gecontroleerd gesimuleerd.
- Afzonderlijke echte live API-test van de gebouwde client geslaagd: 21 stations en een actuele meetrij voor een gekozen station; zie `API_VALIDATION.md`.

## Functioneel gecontroleerd

API-query voor een vast station, paginering, numerieke nul, null, ongeldige getallen, ontbrekende tijdzone, schemafouten, HTTP 429, verbindingsfouten, timeouts, verlopen/toekomstige meettijd, verkeerd station en geheel ontbrekende metingen.

Configuratieflow met afstanden en bevestiging, vrije keuze voor een ander station, gewijzigde thuislocatie die een ander standaardstation oplevert, een nabij maar verouderd station dat niet voorgeselecteerd wordt, dubbele configuratie, herstelbare verbindingsfout en bewerkbare opties.

Setup in echte Home Assistant met zes entiteiten onder één apparaat; stabiele registry-identificatie, correcte device classes, standaard eenheden en state classes, onbeschikbare UFP bij null, storing en herstel, geldige nul na herstel, te oude data, automatische setup-retry, diagnostiek, opties herladen en unload.

Een echte Home Assistant-automatisering met `air_quality.pm25_crossed_threshold` en de voorwaarde `air_quality.is_pm25_value`: geen actie vóór overschrijding, precies één actie na verhoging van PM2.5 over de ingestelde drempel.

## Niet uitgevoerd of nog afhankelijk van publicatie

Een visuele controle in de Home Assistant- en HaCasa-installatie van de gebruiker is niet uitgevoerd. HaCasa-compatibiliteit is gecontroleerd aan de openbare broncode op de in het API-verslag genoemde commit.

De GitHub Actions-controles voor **hassfest en HACS zijn geslaagd** op de gepubliceerde repository. Zie [de validatierun](https://github.com/MartijnThomas/ilm-eindhoven/actions/runs/46168854311). De Brands-controle is voor custom-repositoryontwikkeling expliciet overgeslagen en moet voor een standaardlisting alsnog slagen.

Een officiële HACS-listing is niet aangevraagd. Compatibiliteit met andere Home Assistant-versies is niet als getest voorgesteld.
