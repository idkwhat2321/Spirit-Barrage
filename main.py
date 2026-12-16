import asyncio
# SPIRIT BARRAGE - FIRST PERSON  (pygame, touch + keyboard, with menus)
# Android: install "Pydroid 3" -> Pip -> install "pygame" -> open this file -> Play.   Desktop: pip install pygame
# Touch : drag left side = move | hold BARRAGE = punch | tap top numbers = swap stand | II = pause
# Keys  : WASD/arrows move, SPACE punch, 1-8 stand, ESC pause/back, R reset
import pygame, random, math, sys, os, json, array

try: pygame.mixer.pre_init(11025, -16, 1, 512)
except Exception: pass
pygame.init()
MIX = pygame.mixer.get_init()
if not MIX:
    try: pygame.mixer.init(11025, -16, 1, 512); MIX = pygame.mixer.get_init()
    except Exception: MIX = None
W, H, F = 900, 500, 420
ANDROID = bool(os.environ.get("ANDROID_ARGUMENT")) or hasattr(sys, "getandroidapilevel")
try:    screen = pygame.display.set_mode((W, H))
except Exception: screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("SPIRIT BARRAGE")
clock = pygame.time.Clock()
view = pygame.Surface((W, H)); glow = pygame.Surface((W, H), pygame.SRCALPHA); RED = pygame.Surface((W, H), pygame.SRCALPHA)
SHOT = sys.argv[sys.argv.index("--shot") + 1:] if "--shot" in sys.argv else None
R = pygame.Rect

_rect, _ell, _line, _circ = pygame.draw.rect, pygame.draw.ellipse, pygame.draw.line, pygame.draw.circle
def _ri(r): return tuple(int(v) for v in r)
def rrect(surf, col, rect, width=0, border_radius=0):
    try: _rect(surf, col, _ri(rect), int(width), border_radius=border_radius)
    except TypeError: _rect(surf, col, _ri(rect), int(width))
def eclip(surf, col, rect, width=0): _ell(surf, col, _ri(rect), int(width))
def line(surf, col, a, b, width=1): _line(surf, col, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), int(width))
def circ(surf, col, c, r, width=0): _circ(surf, col, (int(c[0]), int(c[1])), max(1, int(r)), int(width))

_fc = {}
def FNT(sz):
    if sz not in _fc: _fc[sz] = pygame.font.SysFont("impact", sz)
    return _fc[sz]
def text(surf, msg, sz, col, x, y, anchor="c", shadow=True):
    def put(c, dx):
        im = FNT(sz).render(msg, True, c); r = im.get_rect()
        if anchor == "c": r.center = (x, y)
        elif anchor == "l": r.midleft = (x, y)
        else: r.midright = (x, y)
        surf.blit(im, r.move(dx, dx))
    if shadow: put((0, 0, 0), 2)
    put(col, 0)
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def lerp(a, b, t): return a + (b - a) * t

# Change any "cry" to your own battle cry!
STANDS = [
    dict(name="Iron Comet",    color=(80, 140, 255),  rate=3, dmg=1.0, cry="HAH",    desc="Balanced all-rounder", fist=.23),
    dict(name="Crimson Gale",  color=(255, 80, 80),   rate=2, dmg=.6,  cry="TATATA", desc="Blazing rapid fire",  fist=.20),
    dict(name="Golden Dusk",   color=(255, 210, 60),  rate=5, dmg=2.2, cry="BAMBAM", desc="Slow, crushing hits", fist=.30, knock=2.0),
    dict(name="Jade Tempest",  color=(60, 220, 120),  rate=6, dmg=.7,  cry="WHAM",   desc="Fan of fists",        fist=.23, spread=True),
    dict(name="Violet Echo",   color=(180, 100, 255), rate=3, dmg=.8,  cry="ZUZUZU", desc="Perfect aim",         fist=.22, homing=True),
    dict(name="Frost Pulse",   color=(120, 240, 255), rate=4, dmg=.8,  cry="CHILL",  desc="Freezes enemies",     fist=.22, freeze=True),
    dict(name="Ember Rush",    color=(255, 150, 40),  rate=4, dmg=.7,  cry="BURN",   desc="Sets them on fire",   fist=.22, burn=True),
    dict(name="Obsidian Ward", color=(170, 170, 190), rate=4, dmg=.8,  cry="GRAH",   desc="Blocks boss shots",   fist=.25, knock=3.0, guard=True),
    dict(name="Neon Phantom",  color=(255, 90, 200),  rate=3, dmg=.9,  cry="ZAP",    desc="Critical hits",       fist=.22, crit=True),
    dict(name="Terra Colossus",color=(180, 125, 70),  rate=4, dmg=1.4, cry="THUD",   desc="Takes half damage",   fist=.28, knock=2.0, armor=True),
    dict(name="Mist Dancer",   color=(190, 245, 225), rate=3, dmg=.8,  cry="SWISH",  desc="Dodges 1 in 3 shots", fist=.21, phase=True),
    dict(name="Venom Gnaw",    color=(170, 230, 50),  rate=3, dmg=.9,  cry="SKREE",  desc="Heals as you hit",    fist=.22, leech=True),
]
for s in STANDS: s["dark"] = mix(s["color"], (0, 0, 0), .35); s.setdefault("knock", 1.0)
GLOW = (255, 255, 230)

# ---------- shaded sphere ----------
def ball2d(surf, sx, sy, Rr, col, n=7, lt_mix=.65, outline=False):
    if Rr < 1 or sx + Rr < 0 or sx - Rr > W or sy + Rr < 0 or sy - Rr > H: return
    dk, lt = mix(col, (0, 0, 0), .6), mix(col, (255, 255, 255), lt_mix)
    if outline: circ(surf, mix(col, (0, 0, 0), .8), (int(sx), int(sy)), int(Rr) + 2)
    for k in range(n):
        t = k / max(1, n - 1); circ(surf, mix(dk, lt, t ** 1.3), (int(sx - .22 * Rr * t), int(sy - .28 * Rr * t)), max(1, int(Rr * (1 - .15 * t))))
def proj(x, y, z):
    z = max(z, .12); s = F / z; return W / 2 + x * s, H / 2 - y * s, s
def sphere(x, y, z, r, col, surf=None, n=7):
    if z < .25: return
    sx, sy, s = proj(x, y, z); ball2d(surf or view, sx, sy, int(min(r * s, 1200)), col, n)
def limb(p0, p1, r0, r1, col, steps=9):
    n = 3 if steps > 12 else 7
    for i in range(steps + 1):
        t = i / steps; sphere(lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t), lerp(p0[2], p1[2], t), lerp(r0, r1, t), col, None, n)

# ---------- 3D stand models (same designs as the .glb files) built from shaded spheres ----------
def build_model(i):
    S = STANDS[i]; body, arm = S["color"], S["dark"]; P = []
    def ball(c, r, col): P.append((c[0], c[1], c[2], r, col))
    def chain(a, b, r0, r1, col):
        n = max(2, int(math.dist(a, b) / (min(r0, r1) * .7)))
        for k in range(n + 1): t = k / n; ball([lerp(a[j], b[j], t) for j in range(3)], lerp(r0, r1, t), col)
    def ell(c, s, col):
        ax = max(range(3), key=lambda j: s[j]); r = sum(s[j] for j in range(3) if j != ax) / 2
        n = max(1, round(s[ax] / r)); L = s[ax] - r
        for k in range(n):
            p = list(c); p[ax] += 0 if n == 1 else lerp(-L, L, k / (n - 1)); ball(p, r, col)
    def spike(b, d, r, h, col):
        ln = math.sqrt(sum(x * x for x in d)); u = [x / ln for x in d]
        for k in range(6): t = k / 5; ball([b[j] + u[j] * h * t for j in range(3)], max(.012, r * (1 - t)), col)
    for s in (1, -1):
        fw = 0 if s == 1 else -.08; sh, el = (s * .56, 1.88, 0), (s * .62, 1.5, .18 + fw); wr = (s * .34, 1.74, .6 + fw); fi = (s * .31, 1.76, .72 + fw)
        ball(sh, .17, body); chain(sh, el, .105, .1, body); chain(el, wr, .095, .085, body)
        chain([lerp(el[j], wr[j], .6) for j in range(3)], wr, .125, .125, arm); ball(fi, .13, body)
        for k in range(4): ball((fi[0] + (k - 1.5) * .05, fi[1] + .05, fi[2] + .1), .04, mix(body, (255, 255, 255), .3))
        fz = .28 if s == 1 else -.05; kn = .1 if s == 1 else 0
        chain((s * .2, 1.0, 0), (s * .22, .55, kn), .15, .13, body); chain((s * .22, .55, kn), (s * .22, .14, fz - .1), .12, .1, body)
        ell((s * .22, .07, fz + .06), (.12, .08, .22), arm)
    ell((0, 1.45, 0), (.42, .55, .26), body); ell((.2, 1.72, .15), (.2, .15, .12), body); ell((-.2, 1.72, .15), (.2, .15, .12), body)
    ell((0, 1.02, 0), (.33, .2, .22), arm); chain((0, 1.95, 0), (0, 2.12, 0), .1, .1, body)
    ell((0, 2.34, .02), (.2, .26, .23), body); ell((0, 2.2, .08), (.15, .12, .17), body); ell((0, 2.4, .17), (.2, .035, .1), arm)
    for s in (1, -1): ball((s * .09, 2.35, .22), .04, GLOW)
    for y in (1.5, 1.35, 1.2):
        for s in (1, -1): ball((s * .08, y, .23), .07, body)
    if i == 0:
        ell((0, 2.62, -.02), (.03, .22, .3), arm); ell((.6, 2.0, 0), (.26, .1, .24), arm); ell((-.6, 2.0, 0), (.26, .1, .24), arm); ball((0, 1.75, .27), .06, GLOW)
    elif i == 1:
        for s in (1, -1):
            chain((s * .42, 1.7, 0), (s * .5, 1.35, .25), .08, .08, body); chain((s * .5, 1.35, .25), (s * .3, 1.45, .6), .07, .07, body)
            ball((s * .28, 1.46, .7), .1, body); spike((s * .14, 2.55, 0), (s * .6, 1, -.2), .05, .3, arm)
    elif i == 2:
        for s in (1, -1): ball((s * .31, 1.76, .72 + (0 if s == 1 else -.08)), .2, arm); ell((s * .6, 2.0, 0), (.24, .14, .24), arm)
        for k in range(7): a = k * 2 * math.pi / 7; spike((.2 * math.cos(a), 2.56, .2 * math.sin(a)), (0, 1, 0), .05, .28, arm)
    elif i == 3:
        for a in (-1.0, -.5, 0, .5, 1.0): spike((math.sin(a) * .3, 1.9, -.28), (math.sin(a), .5 * math.cos(a), -.9), .08, 1.1, arm)
        ell((0, 1.75, -.27), (.3, .4, .1), arm)
    elif i == 4:
        for k in range(36): a = k * 2 * math.pi / 36; ball((.84 * math.cos(a), 1.5, .84 * math.sin(a)), .02, arm)
        for k in range(10): a = k * 2 * math.pi / 10; ball((.84 * math.cos(a), 1.5, .84 * math.sin(a)), .08, GLOW)
    elif i == 5:
        ice = mix(body, (255, 255, 255), .3)
        for s in (1, -1):
            spike((s * .3, 2.5, 0), (s * .5, 1, 0), .08, .5, ice); spike((s * .62, 2.0, 0), (s * .7, 1, 0), .1, .6, ice); spike((s * .15, 2.52, -.1), (s * .2, .6, -.6), .06, .4, ice)
        spike((0, 2.55, 0), (0, 1, 0), .1, .7, ice)
    elif i == 6:
        fl = [(255, 200, 60), (255, 120, 20)]
        for k, x in enumerate((-.2, 0, .2)): spike((x, 2.55, 0), (x * 2, 1, -.1), .08, .45 + .25 * (k == 1), fl[k % 2])
        for x in (-.25, 0, .25): spike((x, 1.8, -.28), (x, .5, -1), .12, .8, fl[0 if x == 0 else 1])
    elif i == 7:
        for a in range(0, 360, 30):
            ball((.7 * math.cos(math.radians(a)) * .85, 1.5 + .7 * math.sin(math.radians(a)) * .85, 1.0), .09, arm)
        ell((0, 1.5, 1.0), (.55, .55, .1), arm); ball((0, 1.5, 1.12), .2, body)
        for s in (1, -1): spike((s * .6, 2.0, 0), (s * .8, 1, 0), .08, .35, arm); spike((s * .45, 2.05, 0), (s * .4, 1, 0), .06, .3, arm)
    elif i == 8:
        for s_ in (1, -1):
            pts = [(s_ * .5, 2.6, 0), (s_ * .65, 2.4, 0), (s_ * .55, 2.3, 0), (s_ * .75, 2.05, 0)]
            for a_, b_ in zip(pts, pts[1:]): chain(a_, b_, .04, .03, GLOW)
        ell((0, 2.36, .2), (.19, .05, .05), GLOW); ell((0, 1.75, .27), (.12, .12, .04), GLOW); spike((0, 2.55, 0), (0, 1, 0), .06, .4, arm)
    elif i == 9:
        for s_ in (1, -1): ball((s_ * .62, 2.0, 0), .3, arm); ball((s_ * .7, 1.85, .05), .2, arm); ball((s_ * .31, 1.76, .72 + (0 if s_ == 1 else -.08)), .2, arm)
        for x_, y_ in ((-.2, 1.9), (.2, 1.9), (0, 1.5)): ball((x_, y_, -.35), .22, arm)
    elif i == 10:
        for s_ in (1, -1):
            pts = [(s_ * .3, 1.9, -.25), (s_ * .55, 1.6, -.5), (s_ * .7, 1.2, -.7), (s_ * .6, .8, -.95), (s_ * .75, .4, -1.1)]
            for a_, b_ in zip(pts, pts[1:]): chain(a_, b_, .07, .04, GLOW)
        ell((0, 2.62, 0), (.2, .04, .2), GLOW)
    else:
        for s_ in (1, -1): spike((s_ * .15, 2.5, 0), (s_ * .9, 1, .1), .07, .5, arm); spike((s_ * .6, 2.0, 0), (s_ * .8, .7, 0), .1, .5, arm)
        for k_ in range(8): a_ = k_ * 2 * math.pi / 8; ball((.55 * math.cos(a_), 1.0, .55 * math.sin(a_)), .08, GLOW)
        ell((0, 2.18, .2), (.14, .04, .04), GLOW)
    return P
MODELS = [build_model(i) for i in range(len(STANDS))]

def draw_model(surf, i, yaw, cx, cy, sc):
    c, s = math.cos(yaw), math.sin(yaw); L = []
    for (x, y, z, r, col) in MODELS[i]:
        L.append((-x * s + (z - .2) * c, cx + (x * c + (z - .2) * s) * sc, cy - (y - 1.35) * sc, r * sc, col))
    L.sort(key=lambda q: q[0])
    for zr, sx, sy, rr, col in L: ball2d(surf, sx, sy, int(rr), col, 4, .3, True)

# ---------- state ----------
DZ, REACH, DHP = 6.5, 5.6, 500
btns = [R(216 + i * 39, 40, 36, 44) for i in range(12)]
FIRE = (790, 390); FIRE_R = 80
U = dict(mode="menu", sound=True, scores=[], sel=0, yaw=.5, frm="menu", flash=None, ft=0, best=0, parts=[[random.randint(0, W), random.randint(0, H), random.uniform(.3, 1.2), random.randint(2, 6)] for _ in range(40)])
touches = {}
try: SAVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spirit_save.json")
except Exception: SAVE = "spirit_save.json"

def reset(stand=0):
    return dict(px=0.0, pz=3.5, yaw=0.0, ph=0.0, lock=False, stand=stand, t=0, ehp=470, mhp=470, a=0.0, av=0.0, flash=0, frozen=0, burn=0, broke=0,
                level=1, kills=0, boss=False, points=0, lvlstart=0, php=100, combo=0, ctimer=0, shots=[], btimer=0, dmgflash=0, msg=None, rec=False,
                ptimer=0, gtimer=0, nextf=0, shake=0, ghosts=[], sparks=[], texts=[],
                fists=[dict(p=None, side=-1, hit=False), dict(p=None, side=1, hit=False)])

g = reset()
def save():
    if SHOT: return
    try: json.dump(dict(stand=g["stand"], best=U["best"], scores=U["scores"], sound=U["sound"]), open(SAVE, "w"))
    except Exception: pass

try:
    d = json.load(open(SAVE)); g["stand"] = int(d.get("stand", 0)) % len(STANDS); U["best"] = int(d.get("best", 0))
    U["scores"] = [list(r) for r in d.get("scores", [])][:5]; U["sound"] = bool(d.get("sound", True))
except Exception: pass

HPMUL = .03 if (SHOT and "fast" in SHOT) else 1.0
SND = {}; CH = [None]
def _mk(samples):
    a = array.array("h", samples)
    if MIX[2] == 2:
        b = array.array("h")
        for v in a: b.append(v); b.append(v)
        a = b
    return pygame.mixer.Sound(buffer=a.tobytes())
def tone(dur, f0, f1, vol, noise=0.0, decay=2.0, wave="sq"):
    fr = MIX[0]; n = max(1, int(fr * dur)); out = []; ph = 0.0
    for i in range(n):
        t = i / n; ph += (f0 + (f1 - f0) * t) / fr; x = ph % 1
        v = (1.0 if x < .5 else -1.0) if wave == "sq" else 2 * x - 1
        if noise: v = v * (1 - noise) + random.uniform(-1, 1) * noise
        out.append(int(v * vol * 30000 * (1 - t) ** decay))
    return out
def music_samples(fr):
    step = int(fr * 60 / 132 / 2); chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (130.8, 164.8, 196.0), (196.0, 246.9, 293.7)]
    bass = [110.0, 87.3, 65.4, 98.0]; pat = (0, 1, 2, 1, 0, 1, 2, 2); nc = 4 if fr <= 22050 else 2; out = [0] * (step * 8 * nc)
    for c in range(nc):
        for k in range(8):
            f = chords[c][pat[k]] * (2 if k in (3, 7) else 1); st = (c * 8 + k) * step; ph = 0.0
            for i in range(step):
                ph += f / fr; out[st + i] += int((1500 if ph % 1 < .5 else -1500) * (1 - i / step) ** 1.5)
        for q in range(2):
            f = bass[c]; st = (c * 8 + q * 4) * step; ph = 0.0; ln = step * 4
            for i in range(ln):
                ph += f / fr; out[st + i] += int((2 * (ph % 1) - 1) * 2600 * (1 - i / ln) ** .7)
    return out
def start_music():
    try:
        if U["sound"] and CH[0] and "music" in SND: CH[0].play(SND["music"], loops=-1)
    except Exception: pass
def init_sound():
    if not MIX or MIX[1] != -16 or SND: return
    try:
        def add(name, samples, vol=1.0): sd = _mk(samples); sd.set_volume(vol); SND[name] = sd
        add("hit", tone(.10, 220, 60, .7, .55, 2), .9); add("tick", tone(.035, 800, 500, .5, .2, 1.5), .22); add("click", tone(.05, 900, 700, .5, 0, 1), .35)
        add("break", tone(.55, 140, 40, .8, .9, 1.3), .9); add("hurt", tone(.28, 240, 70, .7, .3, 1.2), .8); add("shot", tone(.22, 700, 200, .5, .1, 1.5), .4)
        add("boss", tone(.6, 100, 45, .8, .2, 1), .9)
        jg = []
        for f in (523.3, 659.3, 784.0, 1046.5): jg += tone(.11, f, f, .55, 0, 1.2)
        add("clear", jg, .7); add("music", music_samples(MIX[0]), .35); CH[0] = pygame.mixer.Channel(0); start_music()
    except Exception: SND.clear()
def snd(n):
    if U["sound"] and n in SND:
        try: SND[n].play()
        except Exception: pass
def toggle_sound():
    U["sound"] = not U["sound"]
    try:
        if U["sound"]: start_music()
        elif CH[0]: CH[0].stop()
    except Exception: pass
    save()

def setmode(m): U["mode"] = m; touches.clear()

def buttons():
    m = U["mode"]; sl = "SOUND: ON" if U["sound"] else "SOUND: OFF"
    if m == "menu": return [(R(60, 160, 340, 56), "PLAY", "play", None), (R(60, 225, 340, 56), "SPIRITS", "stands", None), (R(60, 290, 340, 56), "SCORES", "scores", None), (R(60, 355, 340, 56), "HOW TO PLAY", "how", None), (R(60, 420, 200, 44), sl, "snd", None)]
    if m in ("how", "scores"): return [(R(360, 420, 180, 60), "BACK", "back", None)]
    if m == "pause": return [(R(280, 130, 340, 62), "RESUME", "resume", None), (R(280, 200, 340, 62), "SPIRITS", "stands", None), (R(280, 270, 340, 62), "MAIN MENU", "menu", None), (R(280, 340, 340, 50), sl, "snd", None)]
    if m == "clear": return [(R(280, 250, 340, 64), "NEXT LEVEL", "nextlevel", None), (R(280, 325, 340, 64), "MAIN MENU", "menu", None)]
    if m == "over": return [(R(280, 250, 340, 64), "RETRY", "retry", None), (R(280, 325, 340, 64), "MAIN MENU", "menu", None)]
    if m == "select":
        L = [(R(80, 240, 70, 80), "<", "prev", None), (R(750, 240, 70, 80), ">", "next", None), (R(10, 430, 130, 60), "BACK", "back", None), (R(760, 430, 130, 60), "EQUIP", "equip", None)]
        return L + [(R(int(450 + (i - 5.5) * 50 - 22), 436, 44, 48), str(i + 1), f"pick:{i}", STANDS[i]["color"]) for i in range(len(STANDS))]
    if m == "play": return [(R(10, 62, 64, 42), "II", "pause", None), (R(780, 36, 100, 40), "LOCK", "lock", None)] + [(btns[i], str(i + 1), f"stand:{i}", STANDS[i]["color"]) for i in range(len(STANDS))]
    return []

def do(a):
    global g
    snd("click")
    if a == "play": lk = g["lock"]; g = reset(g["stand"]); g["lock"] = lk; setmode("play")
    elif a == "lock": g["lock"] = not g["lock"]
    elif a == "stands": U["frm"] = U["mode"]; U["sel"] = g["stand"]; setmode("select")
    elif a in ("how", "scores"): setmode(a)
    elif a == "back": setmode(U["frm"] if U["mode"] == "select" else "menu")
    elif a == "resume": setmode("play")
    elif a == "menu": record(); save(); setmode("menu")
    elif a == "pause": setmode("pause")
    elif a == "snd": toggle_sound()
    elif a == "prev": U["sel"] = (U["sel"] - 1) % len(STANDS)
    elif a == "next": U["sel"] = (U["sel"] + 1) % len(STANDS)
    elif a.startswith("pick:"): U["sel"] = int(a[5:])
    elif a == "equip": g["stand"] = U["sel"]; save(); setmode(U["frm"])
    elif a.startswith("stand:"): g["stand"] = int(a[6:])
    elif a == "nextlevel": g["level"] += 1; g["kills"] = 0; g["boss"] = False; g["php"] = 100; g["lvlstart"] = g["points"]; g["combo"] = 0; respawn(); setmode("play")
    elif a == "retry": g["php"] = 100; g["points"] = g["lvlstart"]; g["kills"] = 0; g["boss"] = False; g["combo"] = 0; g["rec"] = False; respawn(); setmode("play")

def press(i, x, y):
    for r, lab, a, c in buttons():
        if r.inflate(10, 10).collidepoint(x, y): U["flash"] = r; U["ft"] = 7; do(a); return
    if U["mode"] == "play":
        role = "fire" if (x - FIRE[0]) ** 2 + (y - FIRE[1]) ** 2 < (FIRE_R * 1.3) ** 2 else ("joy" if x < W * .45 and y > 110 else ("look" if y > 110 else None))
        touches[i] = dict(role=role, x=x, y=y, ox=x, oy=y)
    elif U["mode"] == "select": touches[i] = dict(role="rot", x=x, y=y, ox=x, oy=y)
def drag(i, x, y):
    t = touches.get(i)
    if t:
        if t["role"] == "rot": U["yaw"] += (x - t["x"]) * .012
        elif t["role"] in ("look", "fire"): g["yaw"] += (x - t["x"]) * .006
        t["x"], t["y"] = x, y
def release(i): touches.pop(i, None)
FD, FM, FU = (getattr(pygame, n, -1) for n in ("FINGERDOWN", "FINGERMOTION", "FINGERUP"))

# ---------- gameplay ----------
def cam(x, z):
    dx, dz = x - g["px"], z - g["pz"]; c, sn = math.cos(g["yaw"]), math.sin(g["yaw"]); return dx * c - dz * sn, dx * sn + dz * c
def dworld(): return 4.5 * math.sin(g["ph"]), 4.0 + 4.5 * math.cos(g["ph"])
def dummy_pos(): return cam(*dworld())
def aligned():
    Xd, Zd = dummy_pos(); return Zd > .8 and abs(Xd) < .55 * Zd + .5

def torso_target():
    Xd, Zd = dummy_pos(); a = g["a"]; k = 1.3 if g["boss"] else 1.0
    return Xd, -.5 + .7 * k * math.cos(a), Zd + .7 * k * math.sin(a) - .52 * k

def burst(x, y, z, col, n=10):
    sx, sy, _ = proj(x, y, z)
    for _ in range(n):
        ang = random.uniform(0, 6.28); sp = random.uniform(3, 11); g["sparks"].append([sx, sy, math.cos(ang) * sp, math.sin(ang) * sp, random.randint(8, 16), col])
def hp_for(): return int(((1200 + 400 * g["level"]) if g["boss"] else (350 + 120 * g["level"])) * HPMUL) + 1
def respawn():
    g.update(a=0.0, av=0.0, flash=0, frozen=0, burn=0, broke=0, ghosts=[], shots=[], 
