# Pollen in HaCasa Weerinfo

## Installatie en inschakelen

1. Werk **Regionaal Meetnet ILM Eindhoven** via HACS bij naar versie **1.2.0** en herstart Home Assistant.
2. Open **Instellingen → Apparaten & diensten → Regionaal Meetnet ILM Eindhoven → Configureer/Opties** bij het gewenste station.
3. Zet **Pollen voor HaCasa Weerinfo inschakelen (modeldata)** aan en sla op. De AQI-optie mag onafhankelijk aan of uit blijven.

Onder **ILM [stationnummer] Weerinfo** verschijnen tien sensoren: een concentratie en een index voor **els, berk, gras, bijvoet en ambrosia**. De index heeft een schaal 0–3 en het attribuut `state_tomorrow`. Kies voor HaCasa de indexsensoren, nooit de concentraties.

## Koppelen zonder bestanden in het Home Assistant-bestandssysteem

Deze HaCasa-fork zoekt automatisch alleen naar het platform `dwd_pollenflug`. De integratie doet zich niet voor als DWD. De fork ondersteunt daarnaast een expliciete lijst `outPollen`, die via de normale instellingenimport kan worden gezet.

1. Open **Ontwikkelaarstools → Acties** in Home Assistant.
2. Kies **Regionaal Meetnet ILM Eindhoven: HaCasa-pollenconfiguratie exporteren** (actie `ilm_eindhoven.hacasa_pollen_config`).
3. Kies je ILM-station waarvoor pollen is ingeschakeld en voer de actie uit.
4. De antwoordwaarde **`configuration`** bevat een JSON-tekst die begint met `{` en eindigt met `}`. Kopieer alleen die tekst, niet het omringende antwoordveld. Sla deze op je eigen computer op als een tekstbestand met de naam **`hacasa-pollen.json`**. Gebruik platte tekst, geen Word- of rich-textbestand. De inhoud heeft deze vorm, met jouw werkelijke entiteitsnamen:

   ```json
   {
     "outPollen": [
       "sensor.jouw_pollen_els_index",
       "sensor.jouw_pollen_berk_index",
       "sensor.jouw_pollen_gras_index",
       "sensor.jouw_pollen_bijvoet_index",
       "sensor.jouw_pollen_ambrosia_index"
     ]
   }
   ```

5. Open **HaCasa → Instellingen → Importeren** en kies dit bestand. De fork voegt de inhoud samen met je bestaande instellingen. Alleen de expliciete pollenselectie `outPollen` wordt vervangen; andere instellingen blijven behouden.
6. Kies in HaCasa de weerkaart **Weerinfo** als die nog niet actief is. Sla zo nodig op en vernieuw de dashboardpagina.

Dit is een browserimport in HaCasa, **geen upload naar `/config` of andere toegang tot het Home Assistant-bestandssysteem**. De exportactie verandert zelf niets aan het dashboard en houdt rekening met hernoemde entiteiten. Uitgeschakelde indexsensoren worden niet meegenomen. HaCasa bewaart instellingen per gebruiker; herhaal de import voor andere gebruikers die deze selectie ook willen.

Je kunt de JSON ook opnemen in een bestaande HaCasa-configuratie als je die al zelf beheert. Een wijziging van de fork of een DWD-installatie is niet nodig.

## Betekenis van de waarden

De bron is het **CAMS Europe-pollenmodel via Open-Meteo**. Het zijn regionale voorspellingen, geen ILM-pollenmetingen of officiële DWD-verwachtingen. Voor elk type wordt de gemiddelde voorspelde concentratie over de volledige lokale kalenderdag berekend. Het tijdzonegebied van Home Assistant wordt gebruikt, inclusief dagen met 23 of 25 uur door de zomertijd.

| Soort | Index 1: laag, positief en onder | Index 2: vanaf | Index 3: vanaf |
| --- | --- | --- | --- |
| Els | 11 | 11 | 70 |
| Berk | 11 | 11 | 70 |
| Gras | 20 | 20 | 50 |
| Bijvoet | 6 | 6 | 15 |
| Ambrosia | 6 | 6 | 11 |

Alle grenswaarden zijn dagelijkse gemiddelde concentraties in **grains/m³**. Index **0** betekent een geldige voorspelde concentratie van nul. De index is een transparante dashboardafleiding van de [MeteoSwiss-grenzen voor dagelijkse gemiddelde pollenconcentraties](https://www.meteoswiss.admin.ch/dam/jcr:43b4f361-8bc1-4af7-a232-c126de0f2f80/Belastungsklassen-der-allergenen-Pollenarten_E.pdf). De klassen hoog en zeer hoog zijn samengevoegd tot 3 om bij de HaCasa-weergave te passen. Het is geen officiële Nederlandse of DWD-gezondheidsindex. De ruwe concentraties blijven apart beschikbaar.

Open-Meteo biedt geen hazelaar, es of rogge in deze API. Olijf wordt niet naar een index omgezet omdat de gebruikte classificatiebron daarvoor geen grenswaarden bevat. De classificatie wordt dus niet op ongetoetste soorten toegepast.

## Geen pollenregel zichtbaar?

- **Vandaag én morgen nul:** de fork verbergt de pollenregel bewust. In november is nul mogelijk. De Home Assistant-sensoren blijven dan gewoon beschikbaar met waarde 0.
- **`unavailable`:** de bron heeft ontbrekende/ongeldige data, of de laatste verversing is te oud. Dit wordt niet als pollenwaarde 0 weergegeven. Een index vereist volledige gegevens voor zowel vandaag als morgen, omdat de fork een ontbrekende morgenwaarde anders zelf als nul zou tonen.
- **Concentratie zichtbaar, index niet beschikbaar:** controleer de morgenvoorspelling; de index is hier bewust strenger.
- **Wel positieve index maar niets in HaCasa:** controleer dat je de export voor het juiste station en de juiste HaCasa-gebruiker hebt geïmporteerd, en dat de weerkaart op Weerinfo staat.

Bij een gewijzigd station of hernoemde sensoren kun je opnieuw exporteren en importeren. De AQI- en ILM-sensoren werken onafhankelijk van een pollenstoring.

## Bron, privacy en verificatie

Pollen staat standaard uit. Na inschakelen worden alleen openbare meetstationcoördinaten en het tijdzonegebied naar Open-Meteo gestuurd, nooit je thuiscoördinaten. Geen sleutel nodig voor persoonlijk, niet-commercieel gebruik. Brondata: **Open-Meteo / CAMS ENSEMBLE, CC BY 4.0**; classificatie afgeleid van MeteoSwiss, met bovenstaande aanpassing. Zie [API-documentatie](https://open-meteo.com/en/docs/air-quality-api) en [voorwaarden](https://open-meteo.com/en/terms).

Het live pollenschema en de bron-eenheden zijn gecontroleerd. De integratie is offline getest met Home Assistant. Daarnaast zijn `outsideSources`, `pollenToday` en `POLLEN_WORD` uit de daadwerkelijk opgehaalde HaCasa-fork uitgevoerd met expliciete sensor-ID's, waarden voor vandaag/morgen, nul en ontbrekende data. Dit is geen visuele test in je actieve dashboard.
