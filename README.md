# Regionaal Meetnet ILM Eindhoven

Home Assistant custom integration voor openbare buitenluchtmetingen van het Regionaal Meetnet ILM2.0, via Eindhoven Open Data. Installatie en stationskeuze via de gebruikersinterface, zonder API-sleutel of YAML-configuratie.

**Status:** versie 1.3.0. Deze repository kan als HACS custom repository worden toegevoegd. Een officiële HACS-listing is niet aangevraagd. Getest met Home Assistant 2026.10.4 / Python 3.14. Minimumversie: Home Assistant 2026.10.0.

## Nieuw: NL Weather-waarschuwingen in HaCasa

Versie 1.3.0 zet de bestaande **NL Weather/KNMI-waarschuwingssensor** lokaal om naar het formaat dat de HaCasa-fork verwacht. Kies de bron in de ILM-integratieopties en selecteer daarna **KNMI-waarschuwingen voor HaCasa** bij **Weerinfo: waarschuwingen**. Geen extra API-sleutels, YAML of configuratie-import nodig. Je bestaande NL Weather-weersverwachting blijft beschikbaar.

**[Volledige instructies en uitleg over actieve lokale waarschuwingen](docs/NL_WEATHER_HACASA.md).** De overzichtskaart van NL Weather kan ook andere gebieden en toekomstige waarschuwingen tonen; de lokale tekstsensor bevat alleen waarschuwingen die de bron voor jouw ingestelde locatie doorgeeft.

## Pollen in HaCasa Weerinfo

Versie 1.2.0 voegt optionele modelvoorspellingen voor **els, berk, gras, bijvoet en ambrosia** toe. Elk type heeft een dagelijkse concentratie en een HaCasa-index voor vandaag en morgen. Schakel pollen in via de integratieopties. Koppel de indexsensoren via de meegeleverde exportactie en HaCasa-configuratie-import; de fork detecteert standaard alleen DWD automatisch. Je hoeft geen bestanden naar het Home Assistant-bestandssysteem te kopiëren.

**[Volg de volledige polleninstallatie en HaCasa-koppeling](docs/POLLEN_HACASA.md).** De pollensensoren zijn modeldata van Open-Meteo/CAMS. De 0–3-dashboardindices zijn transparant afgeleid van MeteoSwiss-daggrenzen, geen officiële DWD-index. Bij nul voor vandaag en morgen verbergt HaCasa de pollenregel bewust.

## Luchtkwaliteit in HaCasa Weerinfo

Werk de integratie bij via HACS en herstart Home Assistant. Open daarna **Instellingen → Apparaten & diensten → Regionaal Meetnet ILM Eindhoven → Configureer/Opties** bij je station. Zet **US AQI voor HaCasa Weerinfo inschakelen (modeldata)** aan en sla op. De configuratie wordt automatisch herladen.

Er verschijnt een extra apparaat **ILM [stationnummer] Weerinfo** met de sensor **US AQI (model)**. Kies die in HaCasa bij **Weerinfo: luchtkwaliteit**. De sensor heeft `device_class: aqi` en gebruikt de Amerikaanse AQI-schaal waarop de betreffende HaCasa-fork haar beoordelingen baseert. Dit vereist geen aanpassing van HaCasa, geen YAML en geen herinstallatie van het ILM-station. Verschijnt de nieuwe keuze niet meteen, vernieuw dan je dashboardpagina.

**Bronverschil:** dit is regionale **Open-Meteo/CAMS-modeldata**, geen AQI gemeten door ILM of berekend uit één ILM-fijnstofwaarde. De ILM-concentraties blijven apart beschikbaar. Het aanvullende model wordt elk uur opgehaald en krijgt een eigen apparaat, bronvermelding, modeltijd en attribuut `data_type: model`. Een storing van deze extra bron schakelt de ILM-metingen niet uit. Ontbrekende of te oude AQI wordt niet als nul weergegeven.

De optie staat standaard **uit**, ook bij bestaande installaties. Na inschakelen stuurt de integratie uitsluitend de **openbare coördinaten van het gekozen meetstation** naar Open-Meteo, nooit je Home Assistant-thuislocatie. Er wordt geen locatie hardgecodeerd of in de repository opgeslagen. Een sleutel is niet nodig voor persoonlijk, niet-commercieel gebruik. Zie [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api) en de [gebruiksvoorwaarden](https://open-meteo.com/en/terms). Pollen kan vanaf versie 1.2.0 onafhankelijk worden ingeschakeld.

## Installeren vanuit deze download

1. Pak de repositoryzip uit.
2. Kopieer uitsluitend `custom_components/ilm_eindhoven` naar de map `/config/custom_components/ilm_eindhoven` van Home Assistant.
3. Herstart Home Assistant volledig.
4. Open **Instellingen → Apparaten & diensten → Integratie toevoegen → Regionaal Meetnet ILM Eindhoven**.
5. Controleer de voorgeselecteerde keuze en bevestig het station of kies een ander.
6. Wijs het nieuwe apparaat toe aan een gebied, bijvoorbeeld **Buiten** of **Tuin**. Dit helpt ook HaCasa.

Controleer bij problemen dat `/config/custom_components/ilm_eindhoven/manifest.json` bestaat; vermijd een extra bovenliggende repositorymap. Herlaad de browser wanneer de integratie niet in de zoeklijst staat.

## Stationskeuze voor iedere gebruiker

De integratie leest de thuiscoördinaten uit Home Assistant en haalt alle pagina's van de live stationcatalogus op. De stationslijst toont stationnummers en afstanden hemelsbreed. Het dichtstbijzijnde station met een recente, bruikbare meting staat voorgeselecteerd. Stations zonder bruikbare GPS blijven kiesbaar, na de stations met een bekende afstand. De gebruiker moet de keuze bevestigen en kan ieder ander beschikbaar station kiezen.

Er staat geen adres of standaardstation voor Eindhoven in de installatielogica. Thuiscoördinaten worden lokaal gebruikt en **niet naar Eindhoven verstuurd**. Verkeerde thuiscoördinaten geven een verkeerde afstand/aanbeveling: pas die eerst aan in Home Assistant. Er is geen automatische radiusbeperking; woon je buiten deze regio, dan kan het dichtstbijzijnde station alsnog ver weg staan.

Na bevestiging blijft het station vast. Automatisch wisselen zou verschillende locaties onder dezelfde meetgeschiedenis mengen. Wil je wisselen, voeg dan de integratie nogmaals met het nieuwe station toe en verwijder eventueel de oude vermelding. Meerdere stations worden ondersteund met één configuratievermelding per station. Dubbele configuratie van hetzelfde station wordt voorkomen.

Wanneer de catalogus niet bereikbaar is, blijft er een invoerveld voor een numeriek stationnummer. Configureren vereist altijd een actuele geldige meting van dat station. Bij opnieuw proberen wordt een mislukte ontdekking herhaald.

## Sensoren en apparaat

| Sensor | Home Assistant device class | Eenheid |
| --- | --- | --- |
| PM1 | `pm1` | µg/m³ |
| PM2.5 | `pm25` | µg/m³ |
| PM10 | `pm10` | µg/m³ |
| NO₂ | `nitrogen_dioxide` | µg/m³ |
| UFP | geen passende standaardklasse | particles/cm³ |
| Meettijd | `timestamp` (diagnostiek) | tijdstip |
| US AQI (model), optioneel | `aqi` | index zonder eenheid |
| Pollenconcentratie, vijf soorten, optioneel | geen | grains/m³ (daggemiddelde) |
| Pollenindex, vijf soorten, optioneel | geen | schaal 0–3 met `state_tomorrow` |
| KNMI-waarschuwingen voor HaCasa, optioneel | geen | aantal met `warning_count` en details |

Alle ILM-meetentiteiten zijn via de device registry gegroepeerd onder **ILM [stationnummer]**. De optionele AQI krijgt een gekoppeld, afzonderlijk Weerinfo-apparaat om de bron duidelijk te onderscheiden. Concentraties gebruiken `state_class: measurement` voor geschiedenis en langetermijnstatistieken. Stationnummer en meetsoort vormen de stabiele unieke identificatie. Coördinaten veranderen volgens de bron soms door GPS; ze bepalen daarom nooit de apparaatidentiteit.

UFP is een **deeltjesaantal**, geen PM1-massaconcentratie. Veel stations leveren geen UFP; de bijbehorende entiteit is dan niet beschikbaar. De API levert geen AQI, CO₂, ozon of eigen gezondheidsclassificatie. Die worden niet verzonnen of berekend uit losse uurwaarden.

## Actualiteit, storingen en opties

Eén gedeelde coordinator haalt per station elke 15 minuten één meest recente meetrij op. De bron publiceert volgens de metadata elk uur; vaker verversen betekent geen nieuwe meting. Via de integratieopties wijzig je het interval van 300 tot 3600 seconden en de maximale meetleeftijd van 3600 tot 86400 seconden (standaard drie uur).

Oude metingen, tijdstippen meer dan vijf minuten in de toekomst, ongeldige JSON, HTTP-fouten en verbindingsproblemen maken het station niet beschikbaar. Home Assistant probeert een mislukte eerste installatie automatisch opnieuw. Na herstel komen dezelfde entiteiten terug. `null`, negatieve waarden, tekst, booleans en niet-eindige getallen worden niet als meetwaarde gebruikt; nul blijft een geldige nul. Ontbreekt één stof, dan wordt alleen die sensor onbeschikbaar. Een oudere geldige waarde wordt niet stilzwijgend teruggezocht als de nieuwste rij een ontbrekende waarde heeft.

De meettijdentiteit toont het tijdstip van de bron, niet het laatste ophaalmoment. Metingen worden uiterlijk bij de volgende verversing onbeschikbaar als ze te oud zijn. Bij een bronstoring worden oude metingen niet als actuele data gepresenteerd.

## Air quality building block

Home Assistant gebruikt afzonderlijke sensoren met device classes voor luchtkwaliteit. De actuele ontwikkelaarsdocumentatie raadt het oudere `AirQualityEntity` af. Deze integratie implementeert daarom de sensorplatformen, met één gezamenlijk apparaat.

Het **Air quality** building block is niet een handmatig toe te voegen hub waaraan je een integratie moet koppelen. Het biedt triggers/voorwaarden op basis van onder meer `pm25`, `pm10`, `pm1` en `nitrogen_dioxide`. Die sensorherkenning past bij deze integratie. Er wordt geen fictieve `air_quality.*`-entiteit gemaakt. Een echte automatisering met `air_quality.pm25_crossed_threshold` en `air_quality.is_pm25_value` is getest op een door deze integratie aangemaakte sensor in Home Assistant 2026.10.4.

Zie het instelbare [automatiseringsvoorbeeld](examples/automation.yaml). De drempel daarin is alleen een technisch voorbeeld, geen gezondheidsadvies of officiële luchtkwaliteitsindex.

Bronnen: [Air quality](https://www.home-assistant.io/integrations/air_quality/) en [advies over AirQualityEntity](https://contributors.home-assistant.io/core/entities/air-quality/).

## HaCasa Nova

In de gecontroleerde [HaCasa-broncode](https://github.com/damianeickhoff/HaCasa/blob/70795463b4da5bb652f3b2081269c8c53177c82c/src/model.js) worden PM1, PM2.5, PM10 en NO₂ aan de luchtkwaliteitsgroep toegevoegd op basis van de device class. De gebiedstoewijzing komt van de entiteit of het bijbehorende apparaat. Verborgen/uitgeschakelde entiteiten worden overgeslagen. Wijs **ILM [nummer]** dus toe aan **Buiten** of **Tuin**, en zorg dat dit gebied in HaCasa wordt weergegeven. Je bestaande HaCasa-frontendconfiguratie kan blijven staan.

UFP heeft geen door HaCasa herkende luchtkwaliteit-device-class en verschijnt niet automatisch als luchtkwaliteitswaarde. Meettijd is diagnostiek en wordt niet als luchtkwaliteit geclassificeerd. HaCasa kan eigen kleuren en adviezen berekenen; dat zijn dashboardregels, geen classificaties van deze integratie. Compatibiliteit is aan de broncode getoetst, niet visueel in jouw actieve dashboard.

## Live API-controle

Op **28 november 2026** zijn het live schema, drie API-pagina's met samen 212 meetrijen en 21 unieke stations en de actualiteit van de bron gecontroleerd. De gebouwde client is daarna ook met echte live gegevens getest.

Deze repository bevat geen woonadres, thuiscoördinaten, API-sleutels of vooraf ingesteld persoonlijk station. Testcoördinaten en stationnummers zijn synthetisch. De installatie haalt de openbare stationscatalogus live op en berekent afstanden lokaal vanaf de thuislocatie die al in Home Assistant staat. Die thuislocatie wordt niet naar de API verstuurd.

De bron noemt ongeveer 50 locaties voor het volledige netwerk; de realtime-feed bevatte bij controle 21. Alleen stations die deze feed aanbiedt, zijn via de integratie te vinden. Een nabij station is een regionale referentie en geen meting aan een individuele woning.

Zie [het verificatierapport](docs/API_VALIDATION.md) voor de schemacontrole en beperkingen.

## HACS custom repository gebruiken

Voeg deze repository toe via **HACS → menu → Custom repositories**:

- URL: `https://github.com/MartijnThomas/ilm-eindhoven`
- Categorie: **Integration**

Download vervolgens **Regionaal Meetnet ILM Eindhoven**, herstart Home Assistant en ga naar **Instellingen → Apparaten & diensten → Integratie toevoegen**. Kies de integratie, bevestig het voorgeselecteerde station of kies een ander en wijs het apparaat toe aan bijvoorbeeld **Buiten**. Je hoeft geen bestanden te uploaden en geen YAML te wijzigen.

Fork je de repository voor eigen onderhoud? Pas dan je eigen metadata lokaal aan met:

```sh
python3 tools/prepare_repository.py --repository JOUWNAAM/ilm-eindhoven --codeowner JOUWNAAM
```

Dit wijzigt alleen repositorymetadata. Het script publiceert niets. Zet Issues aan en laat de test-, hassfest- en HACS-workflows draaien.

## Officiële HACS-listing is een aparte stap

Een custom repository is niet automatisch opgenomen in de standaard HACS-catalogus, de Home Assistant-corecatalogus of de app/add-on-store. Voor een officiële HACS-listing zijn de huidige publicatievoorwaarden van toepassing, waaronder een geldige repository, correcte eigenaarmetadata, geslaagde controles en een bijdrage aan Home Assistant Brands. De meegeleverde HACS-workflow slaat uitsluitend de nog niet aangevraagde Brands-controle over. Verwijder `ignore: brands` voor een listingaanvraag en zorg dat ook die controle slaagt.

De repository-eigenaar of een belangrijke bijdrager dient daarna een verzoek in bij `hacs/default`. Toelating vereist review door HACS; dit pakket kan die toelating niet verlenen. Er is geen Brands-PR verstuurd en geen officiële listing aangevraagd.

Officiële voorwaarden: [integraties](https://hacs.dev/docs/publish/integration/) en [opname in de catalogus](https://hacs.dev/docs/publish/include/).

## Testen en ontwikkelen

```sh
python3.14 -m venv .venv
.venv/bin/pip install -r requirements_test.txt
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/pytest --cov=custom_components.ilm_eindhoven --cov-report=term-missing
```

De tests draaien met echte Home Assistant-code en geblokkeerde netwerktoegang. Ze behandelen de API-client, paginering, stationskeuze, duplicaten, opties, apparaatgroepering, eenheden, storingen, herstel, actualiteit, diagnostiek en unload/reload. GitHub Actions voor HACS en hassfest zijn meegeleverd; de externe controles worden pas op de daadwerkelijk geconfigureerde repository uitgevoerd. De API-snapshot is geen afhankelijkheid van de integratie of de tests.

## Diagnostiek en problemen

Download diagnostiek via de integratie in Apparaten & diensten. De uitvoer bevat station, meetwaarden, meettijd, meetleeftijd, verversinterval en successtatus. Er worden geen Home Assistant-thuiscoördinaten, configuratie-ID's of ruwe configuratiebestanden opgenomen. Het gekozen station kan wel iets over je regio zeggen.

Geen data: controleer internet/DNS, de bron-API en de meettijd. Een station kan uit de feed verdwijnen als GPS ontbreekt. Geen HaCasa-kaart: controleer gebiedstoewijzing, zichtbaarheid en device class. Een sensor met `unavailable` wordt niet opgelost door een ontbrekende waarde naar nul om te zetten. Na migratie kun je oude REST-sensoren en hun dubbele kaarten verwijderen; geschiedenis wordt niet automatisch van oude REST-entiteiten overgezet.

## Licentie en bronvermelding

De optionele AQI- en pollenmodeldata hebben als aanvullende bron **Open-Meteo / CAMS ENSEMBLE**, onder [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). De gratis API is uitsluitend voor niet-commercieel gebruik, waaronder persoonlijke thuisautomatisering. Bron: [Open-Meteo Air Quality](https://open-meteo.com/en/docs/air-quality-api).

De integratiecode valt onder de [MIT-licentie](LICENSE). De meetdata en datasetmetadata zijn van **TNO / Gemeente Eindhoven** en hebben een afzonderlijke **CC BY-SA 4.0**-licentie volgens Eindhoven Open Data. De meetvoorbeelden in deze documentatie vallen onder die datalicentie; ze zijn geselecteerd en geformatteerd uit de bron. Bronvermelding en licentie moeten behouden blijven bij hergebruik. Er is geen affiliatie met Home Assistant, HACS, HaCasa, TNO of de gemeente.

- [Realtime dataset en schema](https://data.eindhoven.nl/explore/dataset/real-time-fijnstof-monitoring/)
- [TNO ILM-viewer](https://ilm2.site.dustmonitoring.nl/)
- [Regionaal Meetnet](https://odzob.nl/meetnet)
- [Datalicentie CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
