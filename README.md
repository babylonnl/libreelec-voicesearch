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

## Other hardware: find your microphone

Do this over SSH with the dongle plugged in. The G20S PRO microphone was recognised out of the box on LibreELEC 12.2.1.

1. Find the capture device. A line starting with `01-00` means card 1, device 0. The card name is between `[ ]`. No output from the first command means no microphone was detected.

       grep capture /proc/asound/pcm
       cat /proc/asound/cards

2. Test a recording (replace `Device` with your card name), holding the mic button if needed. Listen to `test.wav` in the Downloads share.

       ln -sf "$(command -v aplay)" /storage/arecord
       /storage/arecord -D plughw:CARD=Device,DEV=0 -f S16_LE -r 16000 -c 1 -d 5 /storage/downloads/test.wav

3. Find the button code. Run this, press the mic button, and stop with Ctrl+C. The first line shown for the press is your code (here `03cf0000`, so `KNOPCODE=03cf00`). No output means this method does not work for your remote.

       python3 - <<'EOF'
       import glob, os, select
       fds = {os.open(p, os.O_RDONLY): p for p in glob.glob('/dev/hidraw*')}
       while True:
           for fd in select.select(list(fds), [], [])[0]:
               print(fds[fd], os.read(fd, 64).hex(), flush=True)
       EOF

4. Set `GELUIDSKAART` (card name), `KNOPCODE` and `USB_ID` (from `lsusb`) in `/storage/voicesearch.conf`, then run `systemctl restart voicesearch`.

Raspberry Pi is untested. Expect much slower recognition and start with `MODEL=small` or `base`.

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
