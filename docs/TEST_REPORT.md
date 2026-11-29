# Testverslag 2.0.1

Getest met Python 3.14 en Home Assistant 2026.10.4.

Voor 2.0.1 zijn alle 84 tests opnieuw geslaagd, evenals lint en opmaakcontrole. Deze versie wijzigt alleen de installatie-uitleg voor gebruik naast Kleenex en het versienummer; het datagedrag blijft gelijk aan 2.0.0.

- **84 tests geslaagd**, **97%** statementdekking van de dataintegratie.
- De tests blokkeren netwerktoegang.
- Meetwaarden, AQI en pollenconcentraties behouden hun oude unieke ID's.
- De dataintegratie registreert geen HaCasa-exportactie en maakt geen HaCasa-indices of waarschuwingen meer.
- Optiewijzigingen bewaren oude broninstellingen voor de eenmalige bridge-import.
- Providerfouten, actualiteit, tijdzones, zomertijd, null en geldige nulwaarden zijn getest.

De zelfstandige HaCasa Bridge heeft een eigen testset, inclusief de migratie van entity-ID's, eigen namen en gebieden. Er is geen visuele test in een persoonlijke Home Assistant-installatie uitgevoerd.

GitHub Actions voert tests, lint, hassfest en HACS-validatie uit. De Brands-controle blijft uitgezonderd voor custom-repositoryontwikkeling; officiële HACS-opname is niet aangevraagd.
