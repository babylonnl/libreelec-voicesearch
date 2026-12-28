# LibreELEC spraakzoeken

*[English](README.md)*

Druk op de microfoonknop van je remote, zeg een titel, en Kodi zoekt ernaar. De spraakherkenning draait lokaal met Whisper.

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

`medium` is een goede balans op de testmachine. `small` is sneller, `large-v3-turbo` deed ongeveer 12 seconden over een opdracht.

## Beperkingen

De titelcorrectie werkt alleen voor films en series in je Kodi-bibliotheek.

## Problemen oplossen

    journalctl -u voicesearch -n 30 --no-pager
    docker logs --tail 30 whisper

## Verwijderen

    systemctl disable --now voicesearch
    docker rm -f whisper
    rm -rf /storage/voicesearch.py /storage/voicesearch.conf /storage/arecord /storage/whisper-cache /storage/.config/system.d/voicesearch.service

Geleverd zoals het is, zonder gegarandeerde ondersteuning. MIT-licentie.
