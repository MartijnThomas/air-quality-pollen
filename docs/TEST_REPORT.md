# Testverslag 3.0.0

Getest met Python 3.14 en Home Assistant 2026.10.4, met geblokkeerde netwerktoegang.

- **67 tests geslaagd**, **97%** statementdekking.
- ILM en AQI behouden hun unieke ID's en bronlogica.
- Geen pollenclient, coordinator, sensoren of pollenoptie meer.
- Upgrade van een oudere configuratie met pollen ingeschakeld verwijdert de optie en start uitsluitend de ILM-aanvraag wanneer AQI uit staat.
- Oude pollen-registryvermeldingen worden niet gewist of vervangen; de oude concentratie wordt niet meer als actieve sensor aangemaakt.
- AQI-, API-, actualiteits-, stationkeuze-, config flow-, opties-, diagnostiek- en storingsscenario's blijven getest.
- Oude NL Weather-broninstellingen blijven bewaard voor eenmalige bridge-import.
- Toekomstige configuratieversies worden niet stilzwijgend teruggezet.

De tests voor de verwijderde pollenclient zijn verwijderd; de zelfstandige HaCasa Bridge test nu uitsluitend Kleenex-pollen. Er is geen visuele test in de persoonlijke Home Assistant-installatie uitgevoerd.

CI voert tests, lint, opmaakcontrole, hassfest en HACS-validatie uit. Brands en officiële HACS-opname zijn niet aangevraagd.
