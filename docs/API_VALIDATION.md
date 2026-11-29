# Live verificatie op 28 november 2026

Gecontroleerd via rechtstreekse HTTPS GET-verzoeken op 28 november 2026, rond 16:50–16:58 UTC (17:50–17:58 CET). Dit is een tijdgebonden waarneming, geen belofte dat het schema of netwerk permanent hetzelfde blijft.

## API en schema

Basis: `https://data.eindhoven.nl/api/explore/v2.1/catalog/datasets/real-time-fijnstof-monitoring`.

- Metadata: GET van de basis-URL, HTTP 200.
- Meetrijen: GET `/records?limit=100&offset=0&order_by=lossetimestamps_timestamp%20DESC`, daarna offset 100 en 200, HTTP 200. Responsen: 100 + 100 + 12 rijen; `total_count: 212`; 21 unieke `location`-waarden.
- Nieuwste tijd: `2026-11-28T16:00:01+00:00` voor sommige stations.
- Metadata `data_processed` / `modified`: `2026-11-28T16:01:15+00:00`.
- Metadata: elk uur verversen, per station de 10 recentste metingen; GPS kan ontbreken of fluctueren en een ontbrekende GPS kan een station geheel uit deze feed laten verdwijnen. De waargenomen aantallen kunnen hiervan afwijken tijdens updates.

| Veld | Schematype | Gebruik |
| --- | --- | --- |
| `location` | int | stabiel stationnummer |
| `lossetimestamps_timestamp` | datetime | meettijd met tijdzone |
| `pm1`, `pm25`, `pm10`, `no2` | double, nullable | µg/m³ |
| `ufp` | double, nullable | aantal deeltjes/cm³ |
| `latitude`, `longitude` | text | converteren naar float voor afstand |
| `geopoint` | geo_point_2d | object met `lat` / `lon` |

Er is geen API-key gebruikt. De implementatie bevraagt een vast station met `where=location = <gekozen stationnummer>`, `order_by=lossetimestamps_timestamp DESC`, `limit=1`. Het stationnummer wordt eerst strikt naar een positief integer genormaliseerd. Er is geen ruimtelijke SQL-expressie of getemplateerde datumfilter nodig. De schema-validatie en actualiteitstoets gebeuren lokaal.

## Stationsselectie en privacy

De volledige beschikbare feed is onderzocht. De integratie haalt stationcoördinaten live op; afstandsberekeningen gebruiken uitsluitend lokaal de Home Assistant-thuislocatie. Er staan geen woonadres, thuiscoördinaten of persoonlijke stationkeuze in deze repository. Tests gebruiken synthetische coördinaten en stationnummers.

De door veldmetadata genoemde locatiecatalogus `locaties-airboxen` antwoordde HTTP 404. Daarom worden geen ongetoetste stationsnamen of classificaties gebruikt.

## Aanvullende live test van de gebouwde client

Na implementatie is de daadwerkelijke `ILMClient` met een echte aiohttp-sessie opnieuw tegen de bron uitgevoerd. Stationsontdekking vond 21 stations. Een vaste stationsquery leverde inmiddels een nieuwe rij van **17:00 UTC (18:00 CET)**. Daarmee is ook gezien dat de bron tijdens de uitvoering verder is bijgewerkt. De gebruikte persoonlijke stationsselectie wordt niet gepubliceerd.

## Aanvulling versie 1.2.0: pollen

De live API is met de vijf gebruikte pollenvariabelen en `timeformat=unixtime`, een lokale tijdzone en `forecast_days=3` gecontroleerd. `hourly_units` levert `grains/m³` en de tijdreeksen bevatten uurwaarden. De gebouwde client verwerkt volledige lokale kalenderdagen voor vandaag en morgen. Geldige nulwaarden worden behouden; ontbrekende uren of nullwaarden worden niet tot nul gereduceerd.

De HaCasa-fork gebruikt automatisch het platform `dwd_pollenflug`, maar ondersteunt een expliciete `outPollen`-lijst. Haar `pollenToday` leest `state_tomorrow` en haar classificatie verwacht waarden op schaal 0–3. De integratie biedt hiervoor een read-only configuratie-export, die via de bestaande HaCasa-import kan worden samengevoegd. De echte functies uit de fork zijn afzonderlijk uitgevoerd met deze vorm van data; dat is geen visuele test van een actieve installatie.

De concentraties zijn CAMS-modeldata. Dashboardindices zijn afgeleid van [MeteoSwiss-grenzen voor dagelijkse gemiddelden](https://www.meteoswiss.admin.ch/dam/jcr:43b4f361-8bc1-4af7-a232-c126de0f2f80/Belastungsklassen-der-allergenen-Pollenarten_E.pdf), met hoog/zeer hoog samengevoegd. Deze indices worden niet als DWD- of Nederlandse gezondheidsindex aangeduid.

## Aanvulling versie 1.3.0: NL Weather-waarschuwingen

Op 29 november 2026 is de openbare NL Weather-broncode gecontroleerd. De tekstsensor publiceert een `alerts`-lijst met `code`, `headline`, `description`, `details`, `onset` en `expires`. Het bijbehorende datamodel gebruikt tekstvelden en tijdzonebewuste ISO-datums. `get_active_alerts` selecteert op begin/eindtijd en het lokale waarschuwingsgebied.

De HaCasa-fork filtert haar keuzelijst op `warning_count` en leest losse `warning_N_*`-velden. De lokale adapter normaliseert daarom de bestaande Home Assistant-bron; er wordt geen extra KNMI-API benaderd. De echte forkfuncties `outsideSources`, `warnings` en `warningItem` zijn met de omgezette structuur uitgevoerd. Bron- en klokupdates zijn in Home Assistant getest. Persoonlijke NL Weather-instellingen, sleutels en echte lokale waarschuwingen van de gebruiker zijn niet opgehaald.

## Home Assistant en HaCasa

### Aanvulling versie 1.1.0

De gebruikte fork filtert in `src/settings.js` het veld **Weerinfo: luchtkwaliteit** op `device_class === "aqi"`. In `src/outside.js` gebruikt zij grenzen 50, 100 en 150 voor de getoonde kwalificatie. Gecontroleerde fork: [coasting24/HaCasa](https://github.com/coasting24/HaCasa/tree/2490762b28c56f0ba94804d95b565207e24c65f9). Daarom levert de optionele uitbreiding de US AQI-schaal, niet de afwijkende Europese index en geen hernoemde fijnstofconcentratie.

De live [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api) is gecontroleerd met `current=us_aqi`, `timeformat=unixtime`, `timezone=GMT` en `domains=cams_europe`. Respons: HTTP 200, `current_units.us_aqi: USAQI`, een numerieke US AQI en een actueel Unix-modeltijdstip. De gebouwde client is hierna rechtstreeks met een echte aiohttp-sessie tegen dezelfde bron getest. Er wordt uitsluitend een openbare stationcoördinaat gebruikt. De thuislocatie blijft lokaal. De aanvullende API wordt alleen na inschakelen van de optie aangeroepen.

Het betreft modeldata, geen uitbreiding van het ILM-meetnet. De oorspronkelijke ILM-bron bevat geen volledige AQI en onvoldoende garantie op de vereiste historische gemiddelden voor een volledige US AQI-berekening. De API-bron berekent de modelindex uit haar eigen tijdreeksen; de integratie neemt die expliciet als modelindex over. Licentie van de modeldata: Open-Meteo / CAMS ENSEMBLE, CC BY 4.0; gratis API voor persoonlijk, niet-commercieel gebruik.

- De [Home Assistant Air quality-documentatie](https://www.home-assistant.io/integrations/air_quality/) beschrijft sensorgebaseerde triggers en voorwaarden en noemt het een building block.
- De [ontwikkelaarsdocumentatie](https://contributors.home-assistant.io/core/entities/air-quality/) markeert de oude `AirQualityEntity` als deprecated en beveelt losse sensoren met device classes aan.
- De daadwerkelijk geïnstalleerde testversie Home Assistant 2026.10.4 bevat `air_quality/trigger.py`, `condition.py`, de PM25-drempeltrigger en overeenkomende sensordeviceclasses. Een echte automatisering met `air_quality.pm25_crossed_threshold` en `air_quality.is_pm25_value` is tegen de door de integratie geregistreerde sensor uitgevoerd: een update van 33.69 naar 40.0 overschreed de ingestelde drempel 35 en voerde de actie precies eenmaal uit.
- [HaCasa `src/model.js`](https://github.com/damianeickhoff/HaCasa/blob/70795463b4da5bb652f3b2081269c8c53177c82c/src/model.js), gecontroleerde commit `70795463b4da5bb652f3b2081269c8c53177c82c`: `AIR` bevat `pm1`, `pm25`, `pm10`, `nitrogen_dioxide`; `entitiesByArea` gebruikt entity area of device area; diagnostische en verborgen entiteiten worden overgeslagen. De verspreide `dist/hacasa-nova.js` bevat dezelfde klasselijst. Dit onderbouwt broncodecompatibiliteit. Een visuele test in een actieve HaCasa-installatie is niet uitgevoerd.

## Reproduceren

```sh
curl --get 'https://data.eindhoven.nl/api/explore/v2.1/catalog/datasets/real-time-fijnstof-monitoring/records' \
    --data-urlencode 'order_by=lossetimestamps_timestamp DESC' \
  --data-urlencode 'limit=1'
```

Brondata: TNO / Gemeente Eindhoven, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Meetvoorbeelden zijn geselecteerd uit de openbare dataset; afstanden zijn daaruit berekend. Deze documentatie en daarin opgenomen meetvoorbeelden mogen als data-afgeleide onder CC BY-SA 4.0 worden hergebruikt. De programmatuur zelf heeft een MIT-licentie.
