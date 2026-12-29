# LibreELEC spraakzoeken

*[English](README.md)*

Druk op de microfoonknop van je remote, zeg een titel, en Kodi zoekt ernaar. De spraakherkenning draait lokaal met Whisper.

## Hoe het werkt

- **Schermtoetsenbord open** (bijvoorbeeld de zoekfunctie van een internetradio-add-on, of een zoekprompt in Yatse): de herkende tekst wordt ingevuld en bevestigd. De titelcorrectie wordt overgeslagen.
- **Anders:** de tekst wordt vergeleken met je film- en serietitels en doorgegeven aan Global Search.

## Getest op

NUC 15 Pro i5 (16 GB), LibreELEC 12.2.1, G20S PRO 2,4 GHz-remote. Andere hardware is niet getest.

## Vereisten

- SSH ingeschakeld
- Kodi-add-on **Global Search** (Kodi Add-on repository, Programma-add-ons)
- LibreELEC-add-on **Docker** (Services), daarna herstarten
- Internet voor de eerste download van de Whisper-image en het model

## Installeren

Kopieer deze map naar `/storage` (bijvoorbeeld met WinSCP) en voer uit:

    sh /storage/libreelec-voicesearch/install.sh

## Instellingen

Pas `/storage/voicesearch.conf` aan. Na een wijziging: `systemctl restart voicesearch`. Na het wijzigen van `MODEL`: voer `install.sh` opnieuw uit.

Met een kortere `SECONDEN` heb je sneller resultaat, maar lange titels kunnen worden afgekapt.

`medium` is een goede balans op de testmachine. `small` is sneller, `large-v3-turbo` deed ongeveer 12 seconden over een opdracht.

## Beperkingen

- De titelcorrectie werkt alleen voor films en series in je Kodi-bibliotheek.
- Het toetsenbord blijft open tijdens het opnemen en herkennen, en sluit zonder de tekst zichtbaar te tonen. Eerder sluiten zou de zoekvraag van de add-on annuleren.

## Problemen oplossen

    journalctl -u voicesearch -n 30 --no-pager
    docker logs --tail 30 whisper

## Verwijderen

    systemctl disable --now voicesearch
    docker rm -f whisper
    rm -rf /storage/voicesearch.py /storage/voicesearch.conf /storage/arecord /storage/whisper-cache /storage/.config/system.d/voicesearch.service

Geleverd zoals het is, zonder gegarandeerde ondersteuning. MIT-licentie.
