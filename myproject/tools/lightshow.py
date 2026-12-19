# Light show on the 53 SK6812 key LEDs of the running SEQ, from the Mac over USB MIDI (terminal command 'ledset').
# No firmware change: the SEQ stops driving its LEDs during the show and gets them back with 'ledtest off' at the end.
#   /usr/bin/python3 lightshow.py [seconds]     (default 120 s; Ctrl-C ends cleanly)
# Chain: 0-4 = Rew Fwd Stop Play Pause (left PCB), then per column 12 LEDs: GP 1-4, select 1-4, function 1-4.
import math, random, sys, time, colorsys, mido

#   /usr/bin/python3 lightshow.py kitt [seconds]  only the Knight Rider scanner in the SEQ's own amber
KITT = len(sys.argv) > 1 and sys.argv[1] == "kitt"
if KITT:
    del sys.argv[1]
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 120.0
AMBER = (0xff * 128 // 256, 0x60 * 128 // 256, 0)   # = what seq_rgbled.c sends for amber at hwcfg brightness 128
MAXC = 110          # max drive per channel (0..255): bright enough through the smoked caps, keeps the 5 V current sane
FPS = 30
W, H = 16, 3        # key grid: 16 keys wide, rows GP / select / function
N = 5 + 4 * 12
CHUNK = 12          # colours per 'ledset': the SEQ terminal line holds 99 characters, 14 colours would be cut off

def idx(x, r):
    return 5 + (x // 4) * 12 + r * 4 + (x % 4)

outs = [n for n in mido.get_output_names() if "MIOS32" in n or "MIDIbox" in n]
if not outs:
    sys.exit("geen MIOS32-poort")
port = mido.open_output(outs[0])

def term(cmd):
    port.send(mido.Message("sysex", data=[0x00, 0x00, 0x7e, 0x32, 0x00, 0x0d, 0x00] + list((cmd + "\n").encode())))

def send(buf):
    hx = []
    for r, g, b in buf:
        r, g, b = (max(0, min(1, v)) for v in (r, g, b))
        hx.append("%02x%02x%02x" % tuple(int(MAXC * v ** 2.2 + 0.5) for v in (r, g, b)))   # gamma
    for first in range(0, N, CHUNK):
        term("ledset %d %s" % (first, " ".join(hx[first:first + CHUNK])))

def hsv(h, s=1.0, v=1.0):
    return colorsys.hsv_to_rgb(h % 1.0, s, v)

def blank():
    return [(0, 0, 0)] * N

def put(buf, x, r, c):
    if 0 <= x < W and 0 <= r < H:
        buf[idx(x, r)] = c

# ---- effects: f(t, buf) fills buf; t = seconds since the effect started ----
def rainbow(t, buf):
    for x in range(W):
        for r in range(H):
            put(buf, x, r, hsv(x / W + r * 0.08 - t * 0.35))
    for i in range(5):
        buf[i] = hsv(-0.3 + i * 0.05 - t * 0.35)

def scanner(t, buf):
    p = (math.sin(t * 2.2) * 0.5 + 0.5) * (W - 1)
    for x in range(W):
        v = max(0.0, 1 - abs(x - p) / 2.5) ** 1.5
        for r in range(H):
            put(buf, x, r, (v, v * 0.08, 0))
    k = int(t * 4) % 8
    for i in range(5):
        buf[i] = (1, 0.05, 0) if i == (k if k < 5 else 8 - k) else (0.1, 0, 0)

class Rain:
    def __init__(self):
        self.drops = []
    def __call__(self, t, buf):
        if random.random() < 0.45:
            self.drops.append([random.randrange(W), -0.5, random.uniform(5, 9), random.choice([0.55, 0.6, 0.5])])
        for d in self.drops:
            d[1] += d[2] / FPS
            for r in range(H):
                v = max(0.0, 1 - abs(r - d[1]) / 1.2)
                if v:
                    o = buf[idx(d[0], r)]
                    c = hsv(d[3], 0.85, v)
                    buf[idx(d[0], r)] = tuple(max(a, b) for a, b in zip(o, c))
        self.drops = [d for d in self.drops if d[1] < H + 1]
        hit = any(d[1] > H - 0.5 for d in self.drops)
        for i in range(5):
            buf[i] = (0.05, 0.25, 0.6) if hit else (0, 0.03, 0.1)

class Sparkle:
    def __init__(self):
        self.v = [0.0] * N
        self.h = [0.0] * N
    def __call__(self, t, buf):
        for i in range(N):
            self.v[i] *= 0.88
            if random.random() < 0.025:
                self.v[i] = 1.0
                self.h[i] = random.choice([0.08, 0.1, 0.12, 0.0, 0.95])
            buf[i] = hsv(self.h[i], 0.6, self.v[i])

def plasma(t, buf):
    for x in range(W):
        for r in range(H):
            v = (math.sin(x * 0.45 + t * 1.7) + math.sin(r * 1.1 - t * 1.3) + math.sin((x + r * 3) * 0.25 + t * 0.9)) / 3
            put(buf, x, r, hsv(0.6 + v * 0.35 + t * 0.03, 0.9, 0.55 + 0.45 * v))
    for i in range(5):
        buf[i] = hsv(0.6 + math.sin(i * 0.7 + t * 1.5) * 0.3, 0.9, 0.8)

class Fireworks:
    def __init__(self):
        self.b = []
    def __call__(self, t, buf):
        if random.random() < 0.06 or not self.b:
            self.b.append([random.uniform(1, W - 2), random.uniform(0, H - 1), t, random.random()])
        for x in range(W):
            for r in range(H):
                c = [0.0, 0.0, 0.0]
                for bx, by, t0, h in self.b:
                    age = t - t0
                    d = math.hypot(x - bx, (r - by) * 1.6)
                    v = max(0.0, 1 - abs(d - age * 9) / 1.3) * max(0.0, 1 - age / 0.9)
                    if d < 0.8 and age < 0.12:
                        v = 1
                    col = hsv(h, 0.75 if age > 0.12 else 0, v)
                    c = [max(a, b) for a, b in zip(c, col)]
                put(buf, x, r, tuple(c))
        self.b = [b for b in self.b if t - b[2] < 0.9]
        for i in range(5):
            buf[i] = (0.3, 0.3, 0.3) if any(t - b[2] < 0.1 for b in self.b) else (0, 0, 0)

def heartbeat(t, buf):   # the panel palette: amber, warm white, sage green
    ph = t % 1.1
    v = max(math.exp(-((ph - 0.1) / 0.06) ** 2), 0.7 * math.exp(-((ph - 0.32) / 0.07) ** 2))
    pal = [(1, 0.71, 0.28), (1, 0.94, 0.85), (0.62, 0.85, 0.6)]
    for x in range(W):
        for r in range(H):
            dist = abs(x - 7.5) / 8
            put(buf, x, r, tuple(c * max(0.04, v * (1 - dist * 0.6)) for c in pal[r]))
    for i in range(5):
        buf[i] = tuple(c * max(0.04, v) for c in ((1, 0.94, 0.85) if i != 3 else (0.62, 0.85, 0.6)))

def chase(t, buf):   # the 4 columns take turns, like a running sequencer
    step = int(t * 8) % 16
    for x in range(W):
        for r in range(H):
            on = x == step
            col = x // 4
            base = hsv(col * 0.25 + t * 0.05, 0.9, 0.12)
            put(buf, x, r, (1, 0.94, 0.85) if on else base)
    for i in range(5):
        buf[i] = (0.62, 0.85, 0.6) if i == 3 else (0, 0, 0)

SHOW = [("chase", chase), ("rainbow", rainbow), ("scanner", scanner), ("rain", Rain), ("plasma", plasma),
        ("fireworks", Fireworks), ("sparkle", Sparkle), ("heartbeat", heartbeat)]
PART = 14.0

def kitt_loop():
    # head bounces linearly over the 16 key columns (all 3 rows), the tail fades out behind it; raw drive values in the
    # SEQ's amber ratio (scaling r and g together keeps the hue, gamma only on the level)
    WW = 5 + W                                           # transport LEDs 0-4 (left PCB) left of the 16 key columns
    lvl = [0.0] * WW
    t0 = time.time()
    SPAN = 1.4                                           # seconds for one sweep left -> right
    while time.time() - t_start < DUR:
        fr = time.time()
        ph = ((fr - t0) / SPAN) % 2.0
        head = (ph if ph < 1 else 2 - ph) * (WW - 1)
        for x in range(WW):
            lvl[x] = max(lvl[x] * 0.78, max(0.0, 1 - abs(x - head)))
        hx = ["000000"] * N
        for x in range(WW):
            v = lvl[x] ** 2.2
            col = "%02x%02x00" % (int(AMBER[0] * v + 0.5), int(AMBER[1] * v + 0.5))
            if x < 5:
                hx[x] = col
            else:
                for r in range(H):
                    hx[idx(x - 5, r)] = col
        for first in range(0, N, CHUNK):
            term("ledset %d %s" % (first, " ".join(hx[first:first + CHUNK])))
        time.sleep(max(0.0, 1 / FPS - (time.time() - fr)))


t_start = time.time()
try:
    k = 0
    if KITT:
        print("effect: knight rider (amber)", flush=True)
        kitt_loop()
    while not KITT and time.time() - t_start < DUR:
        name, eff = SHOW[k % len(SHOW)]
        if isinstance(eff, type):
            eff = eff()
        print("effect:", name, flush=True)
        t0 = time.time()
        while time.time() - t0 < PART and time.time() - t_start < DUR:
            fr = time.time()
            t = fr - t0
            buf = blank()
            eff(t, buf)
            fade = min(1.0, t / 0.6, (PART - t) / 0.6)      # cross-fade through black between effects
            send([tuple(c * fade for c in px) for px in buf])
            time.sleep(max(0.0, 1 / FPS - (time.time() - fr)))
        k += 1
finally:
    send(blank())
    time.sleep(0.1)
    term("ledtest off")
    print("klaar: de SEQ stuurt de leds weer zelf aan")
