# Air Quality & Pollen

Home Assistant-integratie voor buitenluchtmetingen, gestandaardiseerde AQI en pollenconcentraties. De databronnen en sensorhistorie staan los van het gebruikte dashboard.

**Versie 2.0.0.** Voorheen **Regionaal Meetnet ILM Eindhoven**, repository `ilm-eindhoven`. De zichtbare naam is veranderd; het technische Home Assistant-domein `ilm_eindhoven` blijft behouden om bestaande configuraties en entity-ID's niet te verbreken.

## Wat hoort waar?

| Functie | Repository |
| --- | --- |
| ILM-metingen PM1, PM2.5, PM10, NO₂ en UFP | Deze repository |
| Open-Meteo/CAMS US AQI en pollenconcentraties | Deze repository |
| HaCasa-pollenindices en waarschuwingomzetting | [HaCasa Bridge](https://github.com/MartijnThomas/hacasa-bridge) |
| HaCasa-configuratie-export en migratie van oude adapters | HaCasa Bridge |

Deze integratie maakt geen HaCasa-specifieke indices of waarschuwingensensoren en schrijft geen dashboardinstellingen.

## Installeren via HACS

1. Open **HACS → menu → Custom repositories**.
2. Voeg `https://github.com/MartijnThomas/air-quality-pollen` toe, categorie **Integration**.
3. Download **Air Quality & Pollen** en herstart Home Assistant.
4. Open **Instellingen → Apparaten & diensten → Integratie toevoegen → Air Quality & Pollen**.
5. Bevestig het voorgeselecteerde ILM-station of kies een ander. Afstanden worden lokaal berekend vanaf de Home Assistant-thuislocatie.
6. Schakel bij **Configureer/Opties** naar wens US AQI-modeldata en/of pollenconcentraties in.

Minimum: Home Assistant 2026.10.0. Geen API-sleutel nodig voor de ondersteunde persoonlijke, niet-commerciële toepassing. HACS custom repository; officiële opname in de standaardcatalogus is niet aangevraagd.

Handmatig installeren kan door alleen `custom_components/ilm_eindhoven` in de Home Assistant-configuratiemap te plaatsen en te herstarten.

## Bestaande gebruikers: migratie naar twee integraties

**Verwijder de bestaande ILM-configuratievermelding niet.** De GitHub-repository is hernoemd; de oude URL verwijst door. Meetwaarden, AQI en pollenconcentraties behouden hun bestaande unieke ID's en geschiedenis.

De HaCasa-functies zijn verplaatst naar **HaCasa Bridge**. Installeer die via HACS, werk deze databron bij naar 2.0.0 en herstart. Voeg daarna HaCasa Bridge toe en kies **Bestaande Air Quality & Pollen-installatie importeren**. Daarmee kunnen ook oude adapter-ID's, eigen namen en gebieden behouden blijven.

**[Volg de volledige migratiehandleiding](https://github.com/MartijnThomas/hacasa-bridge/blob/main/docs/MIGRATION.md).** De oude pollenexportactie vervalt; de vervanger staat in HaCasa Bridge.

## Databronnen en dekking

### Regionaal Meetnet ILM Eindhoven

De publieke Eindhoven Open Data-feed levert fysieke concentratiemetingen per station. Een gedeelde coordinator haalt standaard elke 15 minuten de meest recente meetrij op; de bron beschrijft een uurlijkse publicatie. Per station ontstaan een apparaat en de volgende sensoren:

| Sensor | Device class | Eenheid |
| --- | --- | --- |
| PM1 | `pm1` | μg/m³ |
| PM2.5 | `pm25` | μg/m³ |
| PM10 | `pm10` | μg/m³ |
| NO₂ | `nitrogen_dioxide` | μg/m³ |
| UFP | geen passende standaardklasse | particles/cm³ |
| Meettijd | `timestamp`, diagnostiek | datum/tijd |

Alle pagina's van de beschikbare feed worden doorzocht. Het dichtstbijzijnde actuele station wordt voorgeselecteerd; de gebruiker bevestigt. Daarna blijft het station vast om locaties niet door dezelfde meetgeschiedenis te mengen. Meerdere stations worden als afzonderlijke configuratievermeldingen ondersteund.

De generiekere naam betekent niet dat er wereldwijd ILM-stations bestaan. De ILM-bron blijft regionaal. Ook de optionele modeldata worden in deze versie opgehaald voor het gekozen openbare meetstation; een zelfstandige model-only-locatieconfiguratie is nog niet geïmplementeerd.

### Open-Meteo/CAMS: AQI en pollen

Optioneel, elk afzonderlijk standaard uit:

- **US AQI (model):** een gestandaardiseerde, eenheidsloze AQI van de modelbron, niet berekend door een ILM-fijnstofwaarde te hernoemen.
- **Pollenconcentraties:** els, berk, gras, bijvoet en ambrosia, in **grains/m³**, gemiddeld over de volledige lokale kalenderdag.
- Pollenattributen: `pollen_species`, `forecast_date`, `aggregation: local calendar day mean` en **`concentration_tomorrow`**.

Het zijn regionale modelvoorspellingen, geen lokale pollenmetingen. Dagen van 23/24/25 uur worden correct behandeld. Morgenwaarden blijven ontbrekend wanneer de bron niet voldoende gegevens levert. Deze repository past geen gezondheids- of dashboardclassificatie toe. De 0–3-index en het attribuut `state_tomorrow` voor HaCasa staan in de bridge.

## Actualiteit en storingen

### Meer pollensoorten via Kleenex

Voor een breder aanbod soortspecifieke pollenwaarschuwingen kun je [Kleenex Pollen Radar](https://github.com/MarcoGos/kleenex_pollenradar) gebruiken, samen met [HaCasa Bridge 1.1.0 of nieuwer](https://github.com/MartijnThomas/hacasa-bridge#aanbevolen-voor-pollen-kleenex). De bridge gebruikt alle ingeschakelde pollengroepen en detailsoorten van de gekozen Kleenex-installatie, met behoud van de providerclassificatie. Het beschikbare aanbod verschilt per regio.

Je hoeft deze integratie daarvoor niet te verwijderen: behoud ILM-luchtkwaliteit en eventueel AQI. Schakel alleen de optionele pollenmodeldata uit als je die niet meer gebruikt. Bestaande Open-Meteo-pollensensoren blijven ondersteund; er worden geen entiteiten of geschiedenis automatisch verwijderd. Kleenex' `ppm` is niet uitwisselbaar met de `grains/m³` van deze integratie, dus de bronnen worden niet vermengd.

ILM-meetwaarden worden standaard maximaal drie uur oud geaccepteerd. Het verversinterval en de maximale meetleeftijd zijn instelbaar. Verbindingsfouten, ongeldige tijdstippen, te oude data en geheel ongeldige meetrijen maken de betrokken bron onbeschikbaar. Een mislukte eerste ILM-setup wordt automatisch opnieuw geprobeerd.

Ontbrekende waarden zijn geen nul. Geldige nulwaarden blijven nul. Een ontbrekende losse stof maakt alleen die sensor onbeschikbaar. AQI en pollen hebben eigen coordinators, zodat een modelstoring de ILM-metingen niet uitschakelt. Er wordt geen oudere losse meetwaarde teruggezocht om een gat in de nieuwste rij te verbergen.

## Home Assistant en dashboards

De sensoren gebruiken passende device classes en `state_class: measurement`. Hierdoor werken geschiedenis, langetermijnstatistieken en het sensorgerichte **Air quality** building block zonder een verouderde gecombineerde `AirQualityEntity`. Zie [het automatiseringsvoorbeeld](examples/automation.yaml).

Gebruik de standaard sensoren rechtstreeks in een dashboard. Voor afwijkende invoerformaten van HaCasa staat de lokale omzetting in de afzonderlijke [HaCasa Bridge](https://github.com/MartijnThomas/hacasa-bridge).

## Privacy en diagnostiek

De thuiscoördinaten worden uitsluitend lokaal voor stationsafstanden gebruikt. Na expliciet inschakelen van modeldata worden openbare stationscoördinaten en het tijdzonegebied naar Open-Meteo gestuurd, nooit de thuiscoördinaten. Er staan geen woonadres, persoonlijke coördinaten of API-sleutels in deze repository.

Diagnostiek bevat bronstatus, station, meettijd, meetleeftijd en meetwaarden; geen Home Assistant-thuiscoördinaten of configuratie-ID's. Het gekozen station kan wel iets over je regio zeggen.

## Testen en onderhouden

```sh
python3.14 -m venv .venv
.venv/bin/pip install -r requirements_test.txt
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/pytest --cov=custom_components.ilm_eindhoven --cov-report=term-missing
```

Netwerktoegang is in de tests geblokkeerd. API, schema, paginering, actualiteit, bronstoringen, config flow, opties, registraties, tijdzones en dagelijkse pollenaggregatie worden getest. Elke repository heeft eigen tests, HACS-validatie en hassfest. Brands is nog niet aangevraagd; de custom-repositoryworkflow slaat uitsluitend die controle over.

## Licenties en bronnen

Code: [MIT](LICENSE). ILM-data en metadata: **TNO / Gemeente Eindhoven**, CC BY-SA 4.0. Modeldata: **Open-Meteo / CAMS ENSEMBLE**, CC BY 4.0; de gratis API is voor persoonlijk, niet-commercieel gebruik. Er is geen officiële affiliatie met de bronhouders of Home Assistant.

- [Eindhoven realtime dataset](https://data.eindhoven.nl/explore/dataset/real-time-fijnstof-monitoring/)
- [TNO meetnetviewer](https://ilm2.site.dustmonitoring.nl/)
- [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api)
- [Open-Meteo-voorwaarden](https://open-meteo.com/en/terms)
