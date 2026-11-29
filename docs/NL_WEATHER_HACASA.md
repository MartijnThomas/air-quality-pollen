# NL Weather-waarschuwingen in HaCasa Weerinfo

## Waarom dit niet rechtstreeks werkte

[NL Weather](https://github.com/PaulVanSchayck/ha-nl-weather) publiceert KNMI-waarschuwingen via een aparte tekstsensor met een `alerts`-lijst. Elk item bevat `code`, `headline`, `description`, `details`, `onset` en `expires`.

De gecontroleerde HaCasa-fork verwacht een ander formaat: `warning_count` plus `warning_1_name`, `warning_1_level`, `warning_1_start`, enzovoort. Ook de keuzelijst **Weerinfo: waarschuwingen** filtert op `warning_count`. Daardoor is de oorspronkelijke NL Weather-sensor niet rechtstreeks selecteerbaar of uitleesbaar.

Versie **1.3.0** van de ILM-integratie bevat hiervoor een optionele lokale omzetting. De weersverwachting blijft van NL Weather komen. Er wordt geen nieuwe KNMI-aanvraag gedaan en er zijn geen extra API-sleutels nodig.

## Instellen

1. Werk de ILM-integratie via **HACS** bij naar **1.3.0** en herstart Home Assistant.
2. Open **Instellingen → Apparaten & diensten → Regionaal Meetnet ILM Eindhoven → Configureer/Opties**.
3. Kies bij **NL Weather-waarschuwingssensor voor HaCasa** de bestaande **tekst-/waarschuwingssensor van NL Weather met een `alerts`-attribuut**. Kies niet de `weather.*`-entiteit, de losse waarschuwingsniveausensor of de kaartafbeelding. **—** betekent uit.
4. Sla op. De integratie wordt automatisch herladen en maakt de sensor **KNMI-waarschuwingen voor HaCasa** op het apparaat **ILM [stationnummer] Waarschuwingen**.
5. Open **HaCasa → Instellingen**, kies de weerkaart **Weerinfo** en selecteer de nieuwe sensor bij **Weerinfo: waarschuwingen**. Sla zo nodig op en vernieuw de dashboardpagina.

Geen YAML, configuratie-import of toegang tot het Home Assistant-bestandssysteem nodig voor deze koppeling. AQI en pollen kunnen onafhankelijk aan of uit blijven.

## Wat wordt overgenomen?

- Alle door de gekozen bron geleverde, nog niet verlopen waarschuwingen.
- Code geel, oranje of rood, met bijbehorende kleur en rangorde.
- Kop, omschrijving en aanvullende details.
- Begin- en eindtijd met expliciete tijdzone.

De bron bepaalt welke waarschuwingen voor de geconfigureerde NL Weather-locatie gelden. De omzetting kiest geen eigen provincie of locatie. Gewijzigde bronwaarden worden direct verwerkt. Verlopen waarschuwingen worden daarnaast elke minuut opnieuw gefilterd, ook als de bron zelf niet verandert.

Een geldige lege lijst levert `warning_count: 0`. Een ontbrekende, onbeschikbare of ongeldige bron levert **`unavailable`**, geen verzonnen nulwaarschuwingen. Een onverwachte ernstcode of een ongeldige geldigheidsperiode wordt eveneens niet als veilig of groen gepresenteerd.

De sensor gebruikt een apart apparaat met **KNMI / NL Weather** als bron, zodat officiële waarschuwingen niet met de Open-Meteo-modeldata worden verward.

## Wel waarschuwingen op de kaart, maar geen banner?

In de gecontroleerde actuele NL Weather-code bevat de tekstsensor alleen waarschuwingen die **nu actief zijn en waarvan het waarschuwingsgebied de ingestelde locatie omvat**. De overzichtskaart kan ook andere gebieden en toekomstige waarschuwingen tonen. Een zichtbare waarschuwing op die kaart betekent dus niet automatisch dat de lokale tekstsensor die op dit moment bevat.

Controleer de gekozen bron bij **Ontwikkelaarstools → Statussen**:

- `alerts: []`: NL Weather levert voor deze bron momenteel geen actieve lokale waarschuwing. HaCasa heeft dan geen banner om te tonen.
- Bronstatus `unavailable` of `unknown`: herstel eerst de NL Weather-bron.
- Geen `alerts`-attribuut: kies de juiste NL Weather-tekstsensor en controleer de geïnstalleerde NL Weather-versie. De omzetting ondersteunt het hier beschreven `alerts`-schema.
- Bron bevat waarschuwingen, maar de nieuwe sensor is onbeschikbaar: controleer of ieder item `code`, een geldige `onset` en een geldige `expires` bevat. Deel bij een probleem alleen die velden en de foutstatus; API-sleutels zijn niet nodig.

## Privacy en verificatie

Deze uitbreiding leest uitsluitend de geselecteerde sensor **binnen je eigen Home Assistant**. Er worden geen locatiegegevens of sleutels naar een extra dienst verstuurd en geen sensorwaarden naar GitHub gepubliceerd. De bestaande NL Weather-integratie blijft verantwoordelijk voor het ophalen en geografisch selecteren van officiële KNMI-waarschuwingen.

Bronnen: [NL Weather-sensorcode](https://github.com/PaulVanSchayck/ha-nl-weather/blob/main/custom_components/nl_weather/sensor.py), [actieve en lokale selectie](https://github.com/PaulVanSchayck/ha-nl-weather/blob/main/custom_components/nl_weather/KNMI/alerts.py), [HaCasa-waarschuwingen](https://github.com/coasting24/HaCasa/blob/fork-improvements/src/outside.js) en [HaCasa-keuzelijst](https://github.com/coasting24/HaCasa/blob/fork-improvements/src/settings.js).

De schemaomzetting, ernstcodes, tijdzones, updates, vervallen waarschuwingen, storingen en herstel zijn met echte Home Assistant-code getest. Daarnaast zijn de functies voor automatische bronkeuze, waarschuwingenuitlezing en bannergegevens uit de opgehaalde HaCasa-fork uitgevoerd met synthetische waarschuwingen. Een visuele test of live controle van jouw persoonlijke KNMI-configuratie is niet uitgevoerd.
