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

## Andere hardware: je microfoon vinden

Doe dit via SSH met de dongle ingeplugd. De microfoon van de G20S PRO werd op LibreELEC 12.2.1 standaard herkend.

1. Zoek het opnameapparaat. Een regel die begint met `01-00` betekent kaart 1, apparaat 0. De naam van de kaart staat tussen `[ ]`. Geeft het eerste commando niets, dan is er geen microfoon herkend.

       grep capture /proc/asound/pcm
       cat /proc/asound/cards

2. Test een opname (vervang `Device` door de naam van jouw kaart) en houd zo nodig de microfoonknop ingedrukt. Beluister `test.wav` via de netwerkshare Downloads.

       ln -sf "$(command -v aplay)" /storage/arecord
       /storage/arecord -D plughw:CARD=Device,DEV=0 -f S16_LE -r 16000 -c 1 -d 5 /storage/downloads/test.wav

3. Zoek de knopcode. Start dit, druk op de microfoonknop en stop met Ctrl+C. De eerste regel bij het indrukken is je code (hier `03cf0000`, dus `KNOPCODE=03cf00`). Zie je niets, dan werkt deze methode niet voor jouw remote.

       python3 - <<'EOF'
       import glob, os, select
       fds = {os.open(p, os.O_RDONLY): p for p in glob.glob('/dev/hidraw*')}
       while True:
           for fd in select.select(list(fds), [], [])[0]:
               print(fds[fd], os.read(fd, 64).hex(), flush=True)
       EOF

4. Vul `GELUIDSKAART` (kaartnaam), `KNOPCODE` en `USB_ID` (uit `lsusb`) in bij `/storage/voicesearch.conf` en voer `systemctl restart voicesearch` uit.

Een Raspberry Pi is niet getest. Herkenning is daar veel trager, dus begin met `MODEL=small` of `base`.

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
