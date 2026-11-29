> Vanaf 3.0.0 is de pollenclient verwijderd. De hieronder beschreven pollencontrole betreft uitsluitend oudere releases, niet de huidige integratie. AQI en ILM blijven ondersteund.

# Bronvalidatie

De Eindhoven Open Data-API is op 28 november 2026 live gecontroleerd: het schema bevat `location`, `lossetimestamps_timestamp`, `pm1`, `pm25`, `pm10`, `no2`, `ufp`, tekstcoördinaten en `geopoint`. Drie pagina's leverden samen 212 meetrijen en 21 stations. Dit is een tijdgebonden snapshot, geen garantie op een constant aantal stations.

De gebouwde ILM-client is rechtstreeks tegen de bron getest. Het station wordt strikt als positief integer bevraagd, met aflopende meettijd en limiet 1. De metadata noemen een uurlijkse verversing. Coördinaten kunnen fluctueren of ontbreken, waardoor stations uit de feed kunnen verdwijnen.

Open-Meteo is live gecontroleerd voor `current=us_aqi`, met `USAQI` en een actueel modeltijdstip. Pollen is afzonderlijk gecontroleerd op uurwaarden in `grains/m³`, per soort. De gebouwde pollenclient heeft volledige lokale daggemiddelden voor vandaag en morgen uit echte responsen verwerkt. Een hercontrole op 29 november leverde 72 geldige nulwaarden per gebruikte soort, zonder nulls. Dat waren modelwaarden, geen fysieke tellingen.

Versie 2.0.0 verandert de databronnen niet. De dashboardclassificatie en waarschuwingomzetting zijn verplaatst naar HaCasa Bridge. Er is geen persoonlijke locatie of API-sleutel in de repository opgenomen.

Bronnen: [Eindhoven Open Data](https://data.eindhoven.nl/explore/dataset/real-time-fijnstof-monitoring/), [Open-Meteo](https://open-meteo.com/en/docs/air-quality-api).
