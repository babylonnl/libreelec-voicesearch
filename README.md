# LibreELEC voice search

*[Nederlands](README.nl.md)*

Press the microphone button on your remote, say a title, and Kodi searches for it. Speech recognition runs locally with Whisper.

## How it works

- **On-screen keyboard open** (for example the search function of an internet radio add-on, or a prompt shown in Yatse): the recognised text is entered and confirmed. Title correction is skipped.
- **Otherwise:** the text is matched against your movie and TV show titles and passed to Global Search.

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

A shorter `SECONDEN` gives a faster result, but long titles may be cut off.

`medium` is a good balance on the test machine. `small` is faster, `large-v3-turbo` took about 12 seconds per command.

## Limitations

- Title correction only covers movies and TV shows in your Kodi library.
- The keyboard stays open while recording and recognising, and closes without visibly showing the text. Closing it earlier would cancel the add-on's search.

## Troubleshooting

    journalctl -u voicesearch -n 30 --no-pager
    docker logs --tail 30 whisper

## Uninstall

    systemctl disable --now voicesearch
    docker rm -f whisper
    rm -rf /storage/voicesearch.py /storage/voicesearch.conf /storage/arecord /storage/whisper-cache /storage/.config/system.d/voicesearch.service

Provided as is, without guaranteed support. MIT license.
