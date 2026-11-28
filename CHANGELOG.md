# Wijzigingen

## 1.1.0

- Optionele sensor **US AQI (model)** voor HaCasa **Weerinfo: luchtkwaliteit**.
- De AQI komt uit Open-Meteo/CAMS Europe; bron en modeltijd zijn expliciet zichtbaar. De ILM-metingen blijven afzonderlijke sensoren.
- Inschakelen via de bestaande integratieopties. Standaard uit; alleen de openbare meetstationcoördinaten worden naar de nieuwe bron verstuurd.
- Afzonderlijke coordinator: modelstoringen beïnvloeden de ILM-metingen niet.
- Tests voor HaCasa's AQI-filter, eenheden, bronvermelding, privacy, actualiteit, storingen, herstel en inschakelen bij bestaande installaties.

## 1.0.0

- Eerste versie met stationskeuze, ILM-sensoren, apparaatgroepering, diagnostiek en HACS custom-repositorystructuur.
