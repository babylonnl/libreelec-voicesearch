# LibreELEC voice search

*[Nederlands](README.nl.md)*

Press the microphone button on your remote, say a title, and Kodi searches for it. Speech recognition runs locally with Whisper.

## Tested on

NUC 15 Pro i5 (16 GB), LibreELEC 12.2.1, G20S PRO 2.4 GHz remote. Other hardware is untested.

## Requirements

- SSH enabled
- Kodi add-on **Global Search** (Kodi Add-on repository, Program add-ons)
- LibreELEC add-on **Docker** (Services), then reboot
- Internet for the first download of the Whisper image and model

## Install

Copy this folder to `/storage` (for example with WinSCP), then:

    sh /storage/libreelec-voicesearch/install.sh

## Settings

Edit `/storage/voicesearch.conf` (setting names are Dutch: `TAAL` = language, `SECONDEN` = seconds, `KNOPCODE` = button code, `GELUIDSKAART` = sound card). Set `TAAL=en` for English.

After changing settings: `systemctl restart voicesearch`. After changing `MODEL`: run `install.sh` again.

`medium` is a good balance on the test machine. `small` is faster, `large-v3-turbo` took about 12 seconds per command.

## Limitations

Title correction only covers movies and TV shows in your Kodi library.

## Troubleshooting

    journalctl -u voicesearch -n 30 --no-pager
    docker logs --tail 30 whisper

## Uninstall

    systemctl disable --now voicesearch
    docker rm -f whisper
    rm -rf /storage/voicesearch.py /storage/voicesearch.conf /storage/arecord /storage/whisper-cache /storage/.config/system.d/voicesearch.service

Provided as is, without guaranteed support. MIT license.
