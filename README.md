# ILM Air Quality

Home Assistant-integratie voor Regionaal Meetnet ILM Eindhoven en optionele US AQI-modeldata. **Versie 3.0.0: de oude pollenbron is verwijderd.** Voor pollen gebruik je Kleenex Pollen Radar met HaCasa Bridge 2.0.0.

Voorheen Air Quality & Pollen. De GitHub-URL blijft `MartijnThomas/air-quality-pollen` en het technische Home Assistant-domein blijft `ilm_eindhoven`. Hierdoor blijven bestaande installaties, luchtkwaliteitsentiteiten en hun geschiedenisverwijzingen bruikbaar. Alleen de zichtbare integratienaam wordt ILM Air Quality.

## Wat hoort waar?

| Functie | Integratie |
| --- | --- |
| PM1, PM2.5, PM10, NO₂, UFP en meettijd | ILM Air Quality |
| Optionele US AQI van Open-Meteo/CAMS | ILM Air Quality |
| Pollenvoorspellingen en soortspecifieke providerklassen | [Kleenex Pollen Radar / Scottex](https://github.com/MarcoGos/kleenex_pollenradar) |
| Kleenex-pollen voor HaCasa, NL Weather-waarschuwingomzetting en export | [HaCasa Bridge](https://github.com/MartijnThomas/hacasa-bridge) |

Deze integratie bevat geen pollenclient, pollenoptie, pollenconcentraties of HaCasa-classificatie meer. Ook met een oude ingeschakelde pollenoptie worden na de upgrade geen pollen opgehaald.

## Installeren via HACS

1. Open **HACS → menu → Custom repositories**.
2. Voeg `https://github.com/MartijnThomas/air-quality-pollen` toe, categorie **Integration**.
3. Download **ILM Air Quality** en herstart Home Assistant.
4. Open **Instellingen → Apparaten & diensten → Integratie toevoegen → ILM Air Quality**.
5. Bevestig het voorgeselecteerde station of kies een ander. Afstanden worden lokaal berekend vanaf je Home Assistant-locatie.
6. Schakel eventueel bij **Configureer** de optionele US AQI-modeldata in.

Minimum: Home Assistant 2026.10.0. Voor de ondersteunde persoonlijke, niet-commerciële toepassing is geen API-sleutel nodig. Dit is een HACS custom repository; officiële HACS-opname is niet aangevraagd. De historische repositorynaam met 'pollen' is behouden zodat bestaande HACS-installaties blijven werken.

Handmatig installeren kan met uitsluitend `custom_components/ilm_eindhoven` in je Home Assistant-configuratiemap, gevolgd door een herstart. Voor HACS hoef je geen bestanden te uploaden.

## Overstappen naar 3.0.0

**Verwijder je bestaande ILM-configuratievermelding niet.** Werk deze integratie en HaCasa Bridge bij en herstart Home Assistant. Zie [de migratiehandleiding](https://github.com/MartijnThomas/hacasa-bridge/blob/main/docs/MIGRATION.md).

- ILM-meetwaarden, AQI, stationkeuze en hun unieke ID's veranderen niet.
- De oude pollenoptie wordt uit de configuratie verwijderd. De voormalige pollenconcentraties worden niet meer bijgewerkt en kunnen als niet-beschikbaar achterblijven.
- Er worden geen historische meetgegevens gewist en geen oude entity-registryvermeldingen automatisch verwijderd. Opgeslagen geschiedenis blijft wel afhankelijk van de normale Home Assistant-bewaartermijn.
- Kleenex krijgt eigen sensoren en eigen geschiedenis. Oude modelhistorie wordt niet hernoemd tot Kleenex-data.
- Selecteer Kleenex in HaCasa Bridge en exporteer/importeer de nieuwe HaCasa-selectie. Pas eventuele eigen automatiseringen die oude pollen-ID's gebruiken zelf aan.

## Waarom de oude pollenbron is verwijderd

De oude Open-Meteo/CAMS-bron bood expliciete modelconcentraties in `grains/m³`, omgerekend naar volledige lokale daggemiddelden. Dat is een ander product dan Kleenex-providerklassen, maar geen lokale pollenmeting en geen noodzakelijk extra voor de gekozen HaCasa-Weerinfo-toepassing.

Open-Meteo documenteert zes soorten (inclusief olijf); onze oude client gebruikte er vijf. Dat is geen route naar hetzelfde brede, dynamische soortenaanbod als Kleenex. Daarom behouden of verbreden we deze tweede pollenbron niet. Wie die specifieke modelconcentraties voor een eigen toepassing nodig heeft, moet daarvoor een afzonderlijke bron kiezen. Zie [Open-Meteo's pollenvelden](https://open-meteo.com/en/docs/air-quality-api).

## Databronnen en actualiteit

De vaste openbare [Eindhoven-dataset](https://data.eindhoven.nl/explore/dataset/real-time-fijnstof-monitoring/) bevat regionale ILM-metingen. Stations worden opgehaald uit de API; er is geen vast voorkeursstation of woonadres ingebakken. De dichtstbijzijnde actuele bron wordt voorgeselecteerd, maar je bevestigt zelf het station. De meting is regionaal, niet een meting bij je huis.

Er is één aanvraag per station per meetcyclus. Standaard verversen we iedere 900 seconden; meetwaarden mogen maximaal drie uur oud zijn. Interval en maximale leeftijd zijn instelbaar. De nieuwste rij bepaalt de waarden: ontbrekende stoffen worden niet uit oudere rijen aangevuld en zijn geen nul. Geldige nulwaarden blijven nul. UFP gebruikt `particles/cm³`; fijnstof en NO₂ gebruiken `µg/m³`.

De optionele US AQI wordt apart opgehaald bij [Open-Meteo/CAMS](https://open-meteo.com/en/docs/air-quality-api), is modeldata en wordt niet berekend door een ILM-fijnstofwaarde te hernoemen. Een storing van deze modelbron schakelt de ILM-metingen niet uit.

## Home Assistant, privacy en diagnostiek

De sensoren hebben passende device classes en `state_class: measurement`. Ze werken met geschiedenis, statistieken en het sensorgerichte Air quality-building block, zonder verouderde gecombineerde AirQualityEntity. Zie [het automatiseringsvoorbeeld](examples/automation.yaml). De HaCasa-fork gebruikt US AQI-grenzen; selecteer daarvoor de US AQI-sensor.

Je thuiscoördinaten worden uitsluitend lokaal gebruikt om stations te rangschikken. Alleen bij expliciet ingeschakelde AQI worden openbare stationscoördinaten naar Open-Meteo gestuurd, niet je thuiscoördinaten. Geen woonadres, persoonlijke coördinaten of API-sleutels staan in deze repository.

Diagnostiek bevat bronstatus, station, meettijd, meetleeftijd, meetwaarden en eventuele AQI-status; geen thuiscoördinaten of configuratie-ID's. Het gekozen station kan wel iets over je regio zeggen.

## Tests en licentie

Tests blokkeren netwerktoegang en controleren API/schema, paginering, actualiteit, stationkeuze, bronstoringen, AQI, registraties en migratie zonder pollenverzoeken. CI voert tests, lint, opmaakcontrole, hassfest en HACS-validatie uit. Alleen de Brands-controle blijft uitgezonderd voor custom-repositoryontwikkeling. Zie [testverslag](docs/TEST_REPORT.md).

Code: [MIT](LICENSE). ILM-data: TNO / Gemeente Eindhoven, CC BY-SA 4.0. Model-AQI: Open-Meteo / CAMS ENSEMBLE, CC BY 4.0; de gratis API is voor persoonlijk, niet-commercieel gebruik. Geen officiële affiliatie met de bronhouders of Home Assistant.
