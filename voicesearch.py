import difflib, glob, json, os, re, select, socket, subprocess, time

def cfg(naam, standaard):
    return os.environ.get(naam) or standaard

TAAL = cfg('TAAL', 'nl')
SECONDEN = cfg('SECONDEN', '3')
USB_ID = cfg('USB_ID', '4842:0001')
KNOP = bytes.fromhex(cfg('KNOPCODE', '03cf00'))
KAART = cfg('GELUIDSKAART', 'Device')
WAV = '/tmp/voice.wav'
URL = 'http://127.0.0.1:9000/asr?language=%s&output=txt' % TAAL

TEKSTEN = {
    'nl': ('Spraakzoeken', 'Spreek nu...', 'Even denken...', 'Niets verstaan', 'Er ging iets mis'),
    'en': ('Voice search', 'Speak now...', 'Thinking...', 'Nothing heard', 'Something went wrong'),
}
TITEL, SPREEK, DENK, NIETS, FOUT = TEKSTEN.get(TAAL, TEKSTEN['en'])

def kodi(action):
    subprocess.run(['kodi-send', '--action=' + action])

def melding(tekst, ms=3000):
    kodi('Notification(%s,%s,%d)' % (TITEL, tekst, ms))

def open_remote():
    vendor, product = USB_ID.upper().split(':')
    hid_id = ':0000%s:0000%s' % (vendor, product)
    fds = []
    for d in glob.glob('/sys/class/hidraw/hidraw*'):
        with open(d + '/device/uevent') as f:
            if hid_id in f.read().upper():
                fds.append(os.open('/dev/' + os.path.basename(d), os.O_RDONLY | os.O_NONBLOCK))
    return fds

def bibliotheek(methode, sleutel):
    with socket.create_connection(('127.0.0.1', 9090), timeout=10) as c:
        c.sendall(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': methode}).encode())
        buf = b''
        while True:
            deel = c.recv(65536)
            if not deel:
                raise OSError('verbinding met Kodi verbroken')
            buf += deel
            try:
                return json.loads(buf)['result'].get(sleutel, [])
            except ValueError:
                pass

def corrigeer(tekst):
    titels = {}
    try:
        for methode, sleutel in (('VideoLibrary.GetMovies', 'movies'),
                                 ('VideoLibrary.GetTVShows', 'tvshows')):
            for item in bibliotheek(methode, sleutel):
                titels[item['label'].lower()] = item['label']
    except Exception as e:
        print('Titels ophalen mislukt:', e, flush=True)
    beste = difflib.get_close_matches(tekst.lower(), list(titels), n=1, cutoff=0.75)
    return titels[beste[0]] if beste else tekst

def rpc(methode, params):
    with socket.create_connection(('127.0.0.1', 9090), timeout=10) as c:
        c.sendall(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': methode, 'params': params}).encode())
        buf = b''
        while True:
            deel = c.recv(4096)
            if not deel:
                raise OSError('Geen antwoord van Kodi')
            buf += deel
            rest = buf.decode(errors='ignore').strip()
            while rest:
                try:
                    bericht, einde = json.JSONDecoder().raw_decode(rest)
                except ValueError:
                    break
                if bericht.get('id') == 1:  # meldingen van Kodi overslaan
                    return bericht['result']
                rest = rest[einde:].strip()

def vul_toetsenbord(tekst):
    vraag = 'Window.IsVisible(virtualkeyboard)'
    try:
        if not rpc('XBMC.GetInfoBooleans', {'booleans': [vraag]})[vraag]:
            return False
        print('Invullen:', tekst, flush=True)
        rpc('Input.SendText', {'text': tekst, 'done': True})   # invullen en bevestigen
        return True
    except Exception as e:
        print('Toetsenbord invullen mislukt:', e, flush=True)
        return False

def zoek():
    melding(SPREEK)
    subprocess.run(['/storage/arecord', '-q', '-D', 'plughw:CARD=%s,DEV=0' % KAART,
                    '-f', 'S16_LE', '-r', '16000', '-c', '1', '-d', SECONDEN, WAV],
                   check=True, timeout=int(SECONDEN) + 10)
    melding(DENK, 2000)
    r = subprocess.run(['curl', '-sf', '-F', 'audio_file=@' + WAV, URL],
                       capture_output=True, text=True, check=True, timeout=60)
    tekst = ' '.join(re.sub(r"[^\w' -]", ' ', r.stdout).split())
    print('Herkend:', tekst, flush=True)
    if not tekst:
        melding(NIETS)
        return
    # vraagt een add-on om een zoekterm, vul die dan in het toetsenbord in
    if vul_toetsenbord(tekst):
        return
    # komma's en haakjes breken RunScript: gebruik het langste stuk van de titel
    term = max(re.split(r'[,()"]', corrigeer(tekst)), key=len).strip()
    print('Zoeken naar:', term, flush=True)
    kodi('RunScript(script.globalsearch,searchstring=%s)' % term)

while True:
    fds = open_remote()
    try:
        while fds:
            for fd in select.select(fds, [], [])[0]:
                if os.read(fd, 64).startswith(KNOP):
                    try:
                        zoek()
                    except Exception as e:
                        print('Fout:', e, flush=True)
                        melding(FOUT)
                    while select.select([fd], [], [], 0)[0]:
                        os.read(fd, 64)
    except OSError as e:
        print('Remote weg:', e, flush=True)
    for fd in fds:
        os.close(fd)
    time.sleep(3)
