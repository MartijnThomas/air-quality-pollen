# Wijzigingen

## 3.0.0 — ILM Air Quality

- Open-Meteo-pollenclient, concentratiesensoren en pollenoptie volledig verwijderd.
- Zichtbare integratienaam vereenvoudigd; repository-URL, domein en bestaande ILM-/AQI-ID's blijven behouden.
- Oude pollenoptie wordt bij configuratiemigratie verwijderd; geen automatische registry- of geschiedenisverwijdering.
- Pollen uitsluitend via Kleenex en HaCasa Bridge 2.0.0; overstapinstructies en beperkingen verduidelijkt.

## 2.0.1

- Handleiding voor pollen via Kleenex en HaCasa Bridge 1.1.0 toegevoegd; bestaande pollenmodeldata blijven optioneel en achterwaarts compatibel.
- Geen wijzigingen aan locatiekeuze, bronentiteiten of luchtkwaliteitsmetingen.

## 2.0.0 — Air Quality & Pollen

- Repository en zichtbare integratienaam verbreed naar Air Quality & Pollen.
- Alleen databronnen: ILM-metingen, standaard US AQI en dagelijkse pollenconcentraties.
- HaCasa-pollenindices, NL Weather-omzetting en exportactie verplaatst naar de zelfstandige HaCasa Bridge.
- Bestaand Home Assistant-domein en bronentity-ID's behouden. Oude bronopties blijven bewaard voor de eenmalige bridge-import.
- Algemene pollenattributen gebruiken `concentration_tomorrow`. Voor overstappen met behoud van adapter-ID's: zie de migratiehandleiding van HaCasa Bridge.

## 1.3.0

- Optionele lokale NL Weather/KNMI-waarschuwingskoppeling voor HaCasa Weerinfo.
- Selecteer de bestaande tekstsensor met een `alerts`-lijst in de integratieopties. De nieuwe sensor biedt `warning_count` en de door de fork verwachte detailvelden.
- Behoud van ernstcode, kleur, kop, tekst, begin- en eindtijd. Gebeurtenisgestuurde updates en elke minuut verlopen waarschuwingen filteren.
- Onbeschikbare of ongeldige bron wordt niet als nulwaarschuwingen gepresenteerd. Geen extra API-verzoeken of sleutels.
- Tests met Home Assistant en de echte waarschuwingsfuncties uit de HaCasa-fork.

## 1.2.0

- Optionele pollenmodeldata voor els, berk, gras, bijvoet en ambrosia.
- Aparte daggemiddelde concentraties en 0–3-dashboardindices voor vandaag en morgen. Indexgrenzen zijn afgeleid van MeteoSwiss en expliciet gedocumenteerd.
- HaCasa-exportactie met werkelijke sensor-ID's voor de bestaande configuratie-import van de fork. Geen aanpassing of nagebootst DWD-platform nodig.
- Standaard uit. Openbare stationcoördinaten, afzonderlijke storingsafhandeling en strenge validatie zonder ontbrekende gegevens naar nul om te zetten.
- Tests voor soortgrenzen, volledige lokale dagen, zomertijd, storingen, export met hernoemde sensoren en de echte pollenfuncties uit de fork.

## 1.1.0

- Optionele sensor **US AQI (model)** voor HaCasa **Weerinfo: luchtkwaliteit**.
- De AQI komt uit Open-Meteo/CAMS Europe; bron en modeltijd zijn expliciet zichtbaar. De ILM-metingen blijven afzonderlijke sensoren.
- Inschakelen via de bestaande integratieopties. Standaard uit; alleen de openbare meetstationcoördinaten worden naar de nieuwe bron verstuurd.
- Afzonderlijke coordinator: modelstoringen beïnvloeden de ILM-metingen niet.
- Tests voor HaCasa's AQI-filter, eenheden, bronvermelding, privacy, actualiteit, storingen, herstel en inschakelen bij bestaande installaties.

## 1.0.0

- Eerste versie met stationskeuze, ILM-sensoren, apparaatgroepering, diagnostiek en HACS custom-repositorystructuur.
