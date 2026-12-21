# Kanal Deneyi - "Tester ol" Short'u (Joje + ekran kaydi tarzi telefon). 1080x1920, 30 fps.
import sys, subprocess
from ortak import *

MAIL = "dukkan.tvstudio@gmail.com"
INK = (.10, .10, .14); SOFT = (.45, .46, .52); LINE_ = (.86, .87, .90); PAPER = (.98, .98, .99)
LINK = (.10, .45, .90); PLAYG = (.07, .55, .35)

ALT = ["Want to *play our | *new *Android *games | before *anyone *else? | For *free?",
       "Before a new game | can *launch, | *Google *Play asks us | to *test it for | *14 *days, | with *real *people. | That's where | *you *come *in!",
       "*Step *one. | Send us an *email | from the *Gmail account | you use on | *Google *Play. | In the subject, write: | *I *want *to *test.",
       "*Step *two. | We'll send you | an *email *back. | Tap the *links | in order, | *join *the *group, | and press, | *become *a *tester.",
       "*Step *three. | *Download the game | from *Google *Play. | And *that's *it!",
       "We only ask | *one *thing. | *Keep the game | for *14 *days. | *Open it | now and then, | and *play for | a few minutes.",
       "If you find a *bug, | *tell us, | and we'll make the game | *better *together. | Our *email is | on the *screen. | *See *you | *in *the *game!"]
GRUP = []
for q in ALT:
    g, n = [], 0
    for p in q.split("|"):
        ws = p.split(); g.append((n, ws)); n += len(ws)
    GRUP.append((g, n))

def dw(i, k): return KEL[i][min(k, len(KEL[i]) - 1)][1]     # k. kelimenin sahne ici baslangici (metinle birebir)
def ds(i, k): return KEL[i][min(k, len(KEL[i]) - 1)][2]     # bitisi

def txt(cv, s, x, y, size, col, font="Inter Display SemiBold", anchor=0, a=1.0, maxw=None):
    text(cv, s, x, y, size, col, a, font, anchor, golge=False, maxw=maxw)

# ---------- telefon (ekran kaydi gorunumu) ----------
PW, PH = 580, 1000            # mantiksal ekran; ekranda SC kat buyuk cizilir
SC = 1.17; PX, PY = 540 - PW * SC / 2, 225
def telefon(cv, t, icerik, gir=1.0):
    oy = (1 - gir) * 1500
    with tr(cv, PX, PY + oy, 0, SC):
        x, y, w, h = 0, 0, PW, PH
        box(cv, x - 18, y - 18, w + 36, h + 36, 66, (.05, .05, .07), 1, WHT, 9, .22)
        c, g = cv.c, cv.g
        c.save(); rr(c, x, y, w, h, 50); c.clip(); g.save(); rr(g, x, y, w, h, 50); g.clip()
        box(cv, x, y, w, h, 0, PAPER)
        icerik(cv, x, y, w, h)
        box(cv, x, y, w, 64, 0, (.93, .93, .95))
        yan = .55 + .45 * math.sin(t * 6)          # ekran kaydi gostergesi
        box(cv, x + 26, y + 16, 142, 36, 18, RED)
        circ(cv, x + 48, y + 34, 8, WHT, yan); txt(cv, "REC", x + 64, y + 34, 24, WHT, "Inter Display Black")
        for j in range(4): box(cv, x + w - 120 + j * 13, y + 40 - 6 * j, 9, 6 + 6 * j, 2, INK)
        box(cv, x + w - 62, y + 22, 34, 20, 5, INK, 1, None)
        c.restore(); g.restore()
        box(cv, x + w / 2 - 55, y + 14, 110, 26, 13, (.05, .05, .07))

def dokunus(cv, x, y, t, tap):
    """Android 'dokunuslari goster' noktasi + halka. tap: dokunma ani"""
    u = t - tap
    if u < -.5 or u > .55: return
    a = cl((u + .5) / .2) * (1 - pr(u, .3, .25))
    s = 1 - .25 * math.sin(math.pi * pr(u, -.08, .2))
    circ(cv, x, y, 40 * s, (.35, .35, .40), .55 * a); circ(cv, x, y, 40 * s, WHT, .9 * a, 5)
    if 0 < u < .5: circ(cv, x, y, 40 + 120 * eo(u / .5), WHT, .8 * (1 - u / .5), 6)

def tus(cv, x, y, w, h, yazi, col, bas=0.0, yazi_col=WHT, size=32):
    s = 1 - .06 * math.sin(math.pi * cl(bas))
    with tr(cv, x + w / 2, y + h / 2, 0, s):
        box(cv, -w / 2, -h / 2, w, h, h / 2, col)
        txt(cv, yazi, 0, 0, size, yazi_col, "Inter Display ExtraBold", .5, maxw=w - 30)

def rozet(cv, n, t, yazi):
    k = back(pr(t, 0, .4))
    with tr(cv, 540, 118, 0, k):
        box(cv, -330, -58, 660, 116, 58, (.08, .16, .12), 1, GREEN, 6, .7)
        circ(cv, -268, 0, 42, GREEN); txt(cv, str(n), -268, 0, 56, DARK, "Inter Display Black", .5)
        txt(cv, yazi, -210, 0, 46, WHT, "Inter Display Black", 0, maxw=500)

def mini_joje(cv, t, g, p, x=965, y=1395, s=.40):
    joje(cv, x, y, s, p, g)

# ---------- ekranlar ----------
def yaziyor(s, k):
    n = int(len(s) * cl(k)); return s[:n]

def mail_ekrani(cv, x, y, w, h, t, i):
    k1 = pr(t, dw(i, 5), dw(i, 11) - dw(i, 5)); k2 = pr(t, dw(i, 17), ds(i, 22) - dw(i, 17))
    gon = ds(i, 22) + .22
    box(cv, x, y + 64, w, 100, 0, (.96, .96, .98)); line(cv, [(x, y + 164), (x + w, y + 164)], 2, LINE_)
    txt(cv, "New email", x + 40, y + 114, 36, INK, "Inter Display ExtraBold")
    # gonder ikonu
    gx, gy = x + w - 70, y + 114; on = pr(t, gon, .15)
    circ(cv, gx, gy, 36, mixc(LINE_, LINK, max(cl(k2 * 3 - 2), on)))
    def ok(c, m):
        c.new_path(); c.move_to(gx - 18, gy - 14); c.line_to(gx + 20, gy); c.line_to(gx - 18, gy + 14); c.line_to(gx - 10, gy); c.close_path()
        c.set_source_rgba(1, 1, 1, m); c.fill()
    ok(cv.c, 1)
    rows = [("From", "you@gmail.com", 1.0), ("To", yaziyor(MAIL, k1), k1), ("Subject", yaziyor("I want to test", k2), k2)]
    for j, (a, b, kk) in enumerate(rows):
        yy = y + 230 + j * 108
        txt(cv, a, x + 40, yy, 28, SOFT, "Inter Display Medium")
        hi = (j == 1 and 0 < k1 < 1) or (j == 2 and 0 < k2 < 1)
        txt(cv, b, x + 150, yy, 32, INK if j else SOFT, "Inter Display SemiBold", maxw=w - 175)
        if hi and (t * 2) % 1 < .6:
            bw = tw(cv, b, 32, "Inter Display SemiBold")
            line(cv, [(x + 152 + bw + 4, yy - 20), (x + 152 + bw + 4, yy + 20)], 3, LINK)
        line(cv, [(x + 30, yy + 54), (x + w - 30, yy + 54)], 2, LINE_ if not hi else LINK)
    for j in range(5): box(cv, x + 40, y + 600 + j * 52, (w - 80) * (.9 if j < 4 else .5), 18, 9, (.92, .92, .94))
    # klavye
    ky = y + h - 330 + 330 * pr(t, gon + .1, .3)
    box(cv, x, ky, w, 330, 0, (.88, .89, .92))
    for r in range(3):
        for q in range(10 - r):
            box(cv, x + 16 + r * 27 + q * 55, ky + 20 + r * 74, 47, 62, 9, WHT)
    box(cv, x + 140, ky + 245, 300, 62, 9, WHT)
    dokunus(cv, gx, gy, t, gon)
    if t > gon + .15:
        a = pr(t, gon + .15, .2)
        box(cv, x + 80, y + h - 170, w - 160, 84, 42, INK, a)
        tik(cv, x + 140, y + h - 128, 20, pr(t, gon + .25, .3), GREEN, 8)
        txt(cv, "Sent!", x + 180, y + h - 128, 32, WHT, "Inter Display ExtraBold", 0, a)

def gelen_ekrani(cv, x, y, w, h, t, i):
    T1, T2, T3, T4 = ds(i, 7), ds(i, 10), dw(i, 13) + .35, dw(i, 18) + .25   # maile, linke, gruba katil, test kullanicisi olun
    if t < T1 + .25:
        box(cv, x, y + 64, w, 100, 0, (.96, .96, .98)); txt(cv, "Inbox", x + 40, y + 114, 36, INK, "Inter Display ExtraBold")
        gel = eo(pr(t, .05, .4))
        for j in range(5):
            yy = y + 180 + j * 150 + 150 * gel - 150
            if j == 0:
                if gel <= 0: continue
                box(cv, x + 16, yy, w - 32, 136, 20, (.90, .95, 1.0), gel)
                circ(cv, x + 78, yy + 68, 38, RED, gel); txt(cv, "D", x + 78, yy + 68, 38, WHT, "Inter Display Black", .5, gel)
                txt(cv, "Dükkan TV", x + 134, yy + 44, 32, INK, "Inter Display Black", 0, gel)
                txt(cv, "Your test links", x + 134, yy + 92, 28, INK, "Inter Display SemiBold", 0, gel)
            else:
                circ(cv, x + 78, yy + 68, 38, (.85, .86, .9)); box(cv, x + 134, yy + 32, 240, 22, 11, (.86, .87, .9)); box(cv, x + 134, yy + 80, 320, 18, 9, (.92, .92, .94))
        dokunus(cv, x + w - 90, y + 250, t, T1)
    elif t < T2 + .25:
        box(cv, x, y + 64, w, 100, 0, (.96, .96, .98)); txt(cv, "‹  Your test links", x + 30, y + 114, 32, INK, "Inter Display ExtraBold")
        circ(cv, x + 78, y + 236, 38, RED); txt(cv, "D", x + 78, y + 236, 38, WHT, "Inter Display Black", .5)
        txt(cv, "Dükkan TV", x + 134, y + 220, 30, INK, "Inter Display Black"); txt(cv, "to me", x + 134, y + 258, 24, SOFT, "Inter Display Medium")
        txt(cv, "Hi! Tap these in order:", x + 40, y + 350, 32, INK, "Inter Display SemiBold")
        for j, s in enumerate(("1. Join the test group", "2. Test the game")):
            yy = y + 440 + j * 90; on = (j == 0) and pr(t, T2, .12)
            box(cv, x + 30, yy - 36, w - 60, 72, 14, (.90, .95, 1.0), on)
            txt(cv, s, x + 46, yy, 34, LINK, "Inter Display ExtraBold"); line(cv, [(x + 46, yy + 24), (x + 46 + tw(cv, s, 34, "Inter Display ExtraBold"), yy + 24)], 3, LINK)
        txt(cv, "We only use your address for testing.", x + 40, y + 650, 24, SOFT, "Inter Display Medium")
        dokunus(cv, x + 200, y + 440, t, T2)
    elif t < T3 + .45:
        box(cv, x, y + 64, w, 100, 0, (.96, .96, .98)); txt(cv, "Google Groups", x + 40, y + 114, 34, INK, "Inter Display ExtraBold")
        box(cv, x + 40, y + 230, 120, 120, 26, (.30, .55, .95)); circ(cv, x + 85, y + 278, 18, WHT); circ(cv, x + 120, y + 278, 18, WHT)
        box(cv, x + 62, y + 302, 80, 30, 15, WHT)
        txt(cv, "Dükkan TV", x + 184, y + 266, 36, INK, "Inter Display Black"); txt(cv, "Testers", x + 184, y + 314, 32, SOFT, "Inter Display SemiBold")
        txt(cv, "Anyone can join", x + 40, y + 420, 28, SOFT, "Inter Display Medium")
        kat = t > T3
        tus(cv, x + 40, y + 480, w - 80, 92, "Joined" if kat else "Join group", PLAYG if kat else LINK, pr(t, T3, .2), size=36)
        if kat: tik(cv, x + 150, y + 526, 18, pr(t, T3, .3), WHT, 7)
        dokunus(cv, x + w / 2, y + 526, t, T3)
    else:
        box(cv, x, y + 64, w, 100, 0, (.96, .96, .98)); txt(cv, "Google Play", x + 40, y + 114, 34, PLAYG, "Inter Display Black")
        koi(cv, x + w / 2, y + 300, 120, t)
        txt(cv, "Testing program", x + w / 2, y + 460, 40, INK, "Inter Display Black", .5)
        ok_ = t > T4
        if not ok_:
            txt(cv, "Get early access to this game.", x + w / 2, y + 530, 27, SOFT, "Inter Display Medium", .5, maxw=w - 60)
            tus(cv, x + 50, y + 600, w - 100, 96, "BECOME A TESTER", PLAYG, size=32)
        else:
            a = pr(t, T4, .25)
            tik(cv, x + w / 2 - 20, y + 590, 40, pr(t, T4, .4), PLAYG, 14)
            txt(cv, "You are now a tester!", x + w / 2, y + 690, 34, PLAYG, "Inter Display Black", .5, a, maxw=w - 60)
            txt(cv, "Download it on Google Play", x + w / 2, y + 770, 30, LINK, "Inter Display ExtraBold", .5, a)
        dokunus(cv, x + w / 2, y + 648, t, T4)

def oyun_ikon(cv, cx, cy, r, t):
    box(cv, cx - r, cy - r, 2 * r, 2 * r, r * .42, (.98, .52, .18))
    box(cv, cx - r, cy, 2 * r, r, r * .42, (.95, .35, .25)); box(cv, cx - r, cy, 2 * r, r * .5, 0, (.95, .35, .25))
    # gamepad
    box(cv, cx - r * .62, cy - r * .32, r * 1.24, r * .64, r * .3, WHT)
    box(cv, cx - r * .44, cy - r * .06, r * .3, r * .1, 3, INK); box(cv, cx - r * .34, cy - r * .16, r * .1, r * .3, 3, INK)
    circ(cv, cx + r * .28, cy - r * .06, r * .07, RED); circ(cv, cx + r * .42, cy + r * .06, r * .07, BLUE)

def koi(cv, cx, cy, r, t):
    box(cv, cx - r, cy - r, 2 * r, 2 * r, r * .42, (.05, .45, .52))
    for k in (.55, .82): circ(cv, cx, cy, r * k, (.35, .80, .82), .35, r * .035)
    q = math.sin(t * 5) * .12
    with tr(cv, cx, cy, -.6 + q * .5):
        def f(c, m):
            c.new_path(); c.move_to(r * .62, 0); c.curve_to(r * .35, -r * .42, -r * .15, -r * .32, -r * .42, 0)
            c.curve_to(-r * .15, r * .32, r * .35, r * .42, r * .62, 0); c.close_path(); c.set_source_rgba(1, .97, .92, m); c.fill()
            c.move_to(-r * .36, 0); c.line_to(-r * .78, -r * (.30 + q)); c.line_to(-r * .66, r * q); c.line_to(-r * .78, r * (.30 - q)); c.close_path(); c.set_source_rgba(.98, .42, .16, m); c.fill()
        cv.both(f)
        circ(cv, r * .16, -r * .08, r * .17, (.98, .42, .16)); circ(cv, -r * .16, r * .05, r * .13, (.98, .42, .16)); circ(cv, r * .44, -r * .08, r * .045, INK)
def kavanoz(cv, cx, cy, r, t):
    box(cv, cx - r, cy - r, 2 * r, 2 * r, r * .42, (.48, .20, .52))
    for k, c in ((-.42, (.98, .72, .15)), (.0, (.90, .25, .18)), (.42, (.45, .72, .25))):
        x = cx + k * r; w = r * .36
        box(cv, x - w / 2, cy - r * .25, w, r * .75, r * .1, (.96, .94, .90)); box(cv, x - w / 2 + r * .04, cy + r * .02, w - r * .08, r * .44, r * .07, c)
        box(cv, x - w / 2 - r * .02, cy - r * .42, w + r * .04, r * .17, r * .05, (.60, .38, .20))
def harf(cv, cx, cy, r, t):
    box(cv, cx - r, cy - r, 2 * r, 2 * r, r * .42, (.16, .38, .85))
    for j, (h, c) in enumerate(zip("WORD", ((.98, .80, .25), WHT, WHT, (.45, .88, .60)))):
        x = cx + (j % 2 - .5) * r * .82; y = cy + (j // 2 - .5) * r * .82
        box(cv, x - r * .36, y - r * .36, r * .72, r * .72, r * .14, c); txt(cv, h, x, y, r * .54, INK, "Inter Display Black", .5)

def magaza_ekrani(cv, x, y, w, h, t, i):
    Y, A = dw(i, 2) + .15, ds(i, 7) - .05
    box(cv, x, y + 64, w, 100, 0, (.96, .96, .98)); txt(cv, "Google Play", x + 40, y + 114, 34, PLAYG, "Inter Display Black")
    koi(cv, x + 120, y + 290, 80, t)
    txt(cv, "Koi Escape", x + 230, y + 262, 36, INK, "Inter Display Black"); txt(cv, "Dükkan TV", x + 230, y + 308, 28, PLAYG, "Inter Display ExtraBold")
    box(cv, x + 230, y + 340, 170, 40, 20, (.92, .97, .94)); txt(cv, "Early access", x + 315, y + 360, 22, PLAYG, "Inter Display ExtraBold", .5)
    yk = pr(t, Y + .1, A - Y - .25)
    if t < Y + .1: tus(cv, x + 40, y + 430, w - 80, 92, "Install", PLAYG, size=36)
    elif yk < 1:
        box(cv, x + 40, y + 456, w - 80, 40, 20, (.88, .93, .90)); box(cv, x + 40, y + 456, (w - 80) * eio(yk), 40, 20, PLAYG)
        txt(cv, f"{int(100 * eio(yk))}%", x + w / 2, y + 540, 30, SOFT, "Inter Display ExtraBold", .5)
    else:
        tus(cv, x + 40, y + 430, w - 80, 92, "Open", PLAYG, pr(t, A, .2), size=40)
    for j in range(3): box(cv, x + 40 + j * 175, y + 600, 160, 290, 18, [(.62, .86, .86), (.05, .45, .52), (.98, .80, .60)][j])
    for j in range(3): koi(cv, x + 120 + j * 175, y + 745 + 8 * math.sin(t * 4 + j), 62, t + j)
    dokunus(cv, x + w / 2, y + 476, t, Y); dokunus(cv, x + w / 2, y + 476, t, A)

# ---------- sahneler ----------
def s0(cv, t, d, g):
    k = back(pr(t, .05, .45))
    with tr(cv, 540, 300, -.04, k):
        box(cv, -420, -95, 840, 190, 40, RED, 1, None)
        text(cv, "TESTERS", 0, -2, 150, WHT, ol=0, isik=.3)
    with tr(cv, 540, 470, .03, back(pr(t, .35, .4))):
        text(cv, "WANTED!", 0, 0, 128, YEL, isik=.6, ol=14)
    zemin(cv)
    f = math.sin(t * 9)
    A = poz(el=(-120, -260), er=(120, -260), sev=.75, gul=1.1, kas=.6, renk=YEL)
    p = konus(A, g, 1.0)
    p["el"] = (-105 + 10 * f, -255); p["er"] = (105 - 10 * f, -255)
    joje(cv, 540, GROUND, .9, p, g)
    oyun_ikon(cv, 540, GROUND - 228, 58, t)
    for j, (f_, x_) in enumerate(((koi, 300), (kavanoz, 540), (harf, 780))):
        k_ = back(pr(t, dw(0, 4 + j) - .1, .35))
        if k_ > 0:
            with tr(cv, x_, 1288 + 5 * math.sin(t * 4 + j), 0, k_): f_(cv, 0, 0, 60, t)
    u = t - dw(0, 11)
    if u > 0:
        with tr(cv, 860, 760, .2, back(cl(u / .35))):
            circ(cv, 0, 0, 120, GREEN, 1, isik=.5); text(cv, "FREE", 0, 0, 72, DARK, maxw=200)
    u = t - dw(0, 8)
    if u > 0:
        with tr(cv, 220, 780, -.2, back(cl(u / .35))):
            box(cv, -150, -60, 300, 120, 30, (.12, .14, .32), 1, BLUE, 6, .5); text(cv, "BE FIRST", 0, 0, 52, WHT, maxw=260)

def s1(cv, t, d, g):
    gk = back(pr(t, .05, .4))
    with tr(cv, 540, 560, 0, gk):
        box(cv, -400, -330, 800, 660, 50, DARK, 1, (.4, .39, .48), 6)
        box(cv, -400, -330, 800, 120, 50, RED); box(cv, -400, -260, 800, 50, 0, RED)
        text(cv, "14-DAY TEST", 0, -268, 64, WHT)
        t0, t1 = dw(1, 11) - .1, ds(1, 15) + .1
        for j in range(14):
            cx = -300 + (j % 7) * 100; cy = -110 + (j // 7) * 150
            on = pr(t, t0 + j * (t1 - t0) / 14, .15)
            box(cv, cx - 40, cy - 50, 80, 100, 16, mixc((.2, .19, .26), (.06, .2, .14), on), 1, mixc((.3, .3, .38), GREEN, on), 4)
            text(cv, str(j + 1), cx, cy - 18, 30, WHT, .7, "Inter Display ExtraBold")
            tik(cv, cx, cy + 22, 18, on, GREEN, 8)
    # 12 kisi
    yk = pr(t, dw(1, 17) - .1, .3)
    for j in range(12):
        x = 120 + j * 76; y = 1150 - 40 * abs(math.sin(t * 6 + j)) * yk
        a = cl(yk * 3 - j * .15)
        if a <= 0: continue
        circ(cv, x, y - 110, 22, YEL, a); line(cv, [(x, y - 86), (x, y - 40)], 9, YEL, a)
        line(cv, [(x, y - 40), (x - 16, y)], 9, YEL, a); line(cv, [(x, y - 40), (x + 16, y)], 9, YEL, a)
        line(cv, [(x, y - 76), (x - 22, y - 100)], 9, YEL, a); line(cv, [(x, y - 76), (x + 22, y - 100)], 9, YEL, a)
    if yk > 0: text(cv, "TESTERS LIKE YOU", 540, 1210, 46, YEL, yk, isik=.4)

def adim(n, baslik, ekran, renk=GREEN):
    def f(cv, t, d, g):
        rozet(cv, n, t, baslik)
        telefon(cv, g, lambda cv_, x, y, w, h: ekran(cv_, x, y, w, h, t, n + 1), back(pr(t, 0, .45)))
        p = konus(poz(er=(140, -330), el=(-95, -160), sev=.7, renk=renk, gul=.9, kas=.5, bx=-.8), g, .9)
        mini_joje(cv, t, g, p)
    return f

s2 = adim(1, "Email us", mail_ekrani)
s3 = adim(2, "Tap the links", gelen_ekrani)
def s4(cv, t, d, g):
    adim(3, "Get the game", magaza_ekrani)(cv, t, d, g)
    u = t - dw(4, 9)
    if u > 0:
        with tr(cv, 540, 1000, -.05, back(cl(u / .35))):
            box(cv, -400, -90, 800, 180, 40, GREEN, 1, None); text(cv, "THAT'S IT!", 0, 0, 78, DARK, maxw=740)
        for j in range(50):
            v = u - rnd(j) * .4
            if v < 0: continue
            x = 540 + (rnd(j + 50) - .5) * 1200 * min(1, v * 1.4); y = 900 - 600 * math.sin(min(v, 1) * math.pi * .5) + 900 * v * v
            with tr(cv, x, y, v * 6 + j): box(cv, -12, -8, 24, 16, 4, [YEL, RED, GREEN, BLUE, PUR][j % 5], 1 - pr(v, 1.2, .4))

def s5(cv, t, d, g):
    zemin(cv)
    q = dw(5, 5) - .1
    if t < q + .3:
        with tr(cv, 540, 360, 0, back(pr(t, .05, .35)) * (1 - pr(t, q, .25))):
            box(cv, -380, -90, 760, 180, 44, (.2, .16, .05), 1, YEL, 6, .6); text(cv, "JUST ONE THING", 0, 0, 92, YEL, isik=.4, maxw=680)
    k = back(pr(t, dw(5, 5) - .1, .35))
    with tr(cv, 540, 330, 0, k):
        halka(cv, 0, 0, 170, eio(pr(t, dw(5, 5), 1.2)), GREEN, "14", 1, 150)
        text(cv, "DAYS", 0, 245, 56, GREEN, isik=.4)
    # cop kutusu + carpi (silme)
    u = dw(5, 7)
    if t > u:
        with tr(cv, 860, 820, 0, back(pr(t, u, .3))):
            box(cv, -70, -60, 140, 170, 16, (.35, .34, .42)); box(cv, -90, -90, 180, 28, 10, (.35, .34, .42)); box(cv, -25, -112, 50, 26, 8, (.35, .34, .42))
            carpi(cv, 0, 20, 100, pr(t, u + .15, .4))
        text(cv, "DON'T DELETE", 850, 1040, 46, RED, pr(t, u, .3), isik=.5)
    v = dw(5, 11) - .1
    oy = t > v
    f = math.sin(t * 16)
    P = poz(el=(-60 + 15 * f, -240), er=(60 - 15 * f, -240), sev=.8, renk=GREEN, gul=1.1, kas=.6, by=.6, bx=-.2)
    N = poz(er=(160, -360), el=(-95, -160), sev=.6, renk=YEL, gul=.6, kas=.8, kasr=.2)
    p = kare(t, [(0, N, 0), (v, P, .3)])
    joje(cv, 380, GROUND, .86, konus(p, g, .9), g)
    if oy:
        koi(cv, 380, GROUND - 212, 56, t)
        with tr(cv, 420, 1290, 0, back(pr(t, v, .3))): text(cv, "PLAY NOW AND THEN", 0, 0, 60, YEL, isik=.5, ol=12)

def s6(cv, t, d, g):
    k = back(pr(t, 0, .4))
    with tr(cv, 540, 360, 0, k):
        box(cv, -470, -150, 940, 300, 46, WHT, 1, None)
        box(cv, -400, -100, 130, 100, 14, RED); line(cv, [(-400, -100), (-335, -40), (-270, -100)], 9, WHT)
        text(cv, "Email us:", -240, -50, 54, INK, font="Inter Display Black", anchor=0)
        text(cv, MAIL, 0, 70, 66, RED, font="Inter Display Black", maxw=860)
    u = dw(6, 4) - .15
    if t > u:      # bocek (hata)
        with tr(cv, 210, 760 + 10 * math.sin(t * 9), .2, back(pr(t, u, .3))):
            circ(cv, 0, 0, 52, RED); circ(cv, 0, -58, 28, RED); [line(cv, [(sx * 40, yy), (sx * 85, yy - 20)], 9, RED) for sx in (-1, 1) for yy in (-15, 15, 45)]
            line(cv, [(0, -40), (0, 50)], 6, DARK)
    zemin(cv)
    f = math.sin(t * 10)
    A = poz(er=(188 + 16 * f, -372), el=(-95, -160), sev=.8, renk=YEL, gul=1.2, kas=.8)
    joje(cv, 560, GROUND, .9, konus(A, g, 1.0), g)
    w = dw(6, 20) - .1
    if t > w:
        with tr(cv, 800, 625, .05, back(pr(t, w, .35))):
            box(cv, -190, -80, 380, 160, 40, GREEN, 1, None); text(cv, "ANY COUNTRY!", 0, 0, 52, DARK, maxw=340)

SAHNE = [s0, s1, s2, s3, s4, s5, s6]

def altyazi(cv, i, t):
    grup, n = GRUP[i]
    akt = 0
    for j, (b, ws) in enumerate(grup):
        if t >= dw(i, b) - .06: akt = j
    b, ws = grup[akt]; t0 = dw(i, b) - .06
    size = 70; sp = size * .27
    sat, cur, cw = [], [], 0
    for k, w in enumerate(ws):
        s = w.lstrip("*"); gg = tw(cv, s, size)
        if cur and cw + sp + gg > 920: sat.append((cur, cw)); cur, cw = [], 0
        cw += (sp if cur else 0) + gg; cur.append((b + k, s, w[0] == "*", gg))
    sat.append((cur, cw)); pop = .88 + .12 * back(pr(t, t0, .2))
    with tr(cv, 540, 1575 if i in (2, 3, 4) else 1420, 0, pop):
        for r, (ln, gw) in enumerate(sat):
            x = -gw / 2; y = (r - (len(sat) - 1) / 2) * 88
            for k, s, hi, gg in ln:
                on = t >= dw(i, k) - .04
                text(cv, s, x, y, size, YEL if hi else WHT, 1 if on else .38, anchor=0, ol=14); x += gg + sp

def arka(renk):
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    r = np.sqrt((x - W / 16) ** 2 + ((y - 88) * .85) ** 2); k = np.exp(-(r / 85) ** 2)[..., None]
    im = np.array(BG, np.float32) + k * np.array([c * 62 for c in renk], np.float32)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    im += np.random.default_rng(1).normal(0, 1.6, (H, W, 1))
    im = np.clip(im, 0, 255).astype(np.uint8)[..., ::-1].copy()
    for yy in range(60, H, 90):
        for xx in range(45, W, 90): cv2.circle(im, (xx, yy), 2, (52, 46, 48), -1, cv2.LINE_AA)
    return im
ARKA = [arka(c) for c in (YEL, BLUE, GREEN, GREEN, GREEN, YEL, RED)]

def frame(t):
    i = max(k for k in range(7) if BAS[k] <= t + 1e-6); lt = t - BAS[i]
    cv = C(); SAHNE[i](cv, lt, SURE[i], t)
    if i not in (2, 3, 4): text(cv, "RING OUT RACE", 540, 96, 34, GREY, .9, "Inter Display ExtraBold")
    altyazi(cv, i, lt)
    cv.c.set_source_rgb(*RED); cv.c.rectangle(0, H - 10, W * t / DUR, 10); cv.c.fill()
    cv.sf.flush(); cv.gs.flush()
    fg = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(H, W, 4)
    gl = np.frombuffer(cv.gs.get_data(), np.uint8).reshape(H // 4, W // 4, 4)[..., :3]
    gl = cv2.add(cv2.GaussianBlur(gl, (0, 0), 5), cv2.GaussianBlur(gl, (0, 0), 16))
    out = cv2.add(ARKA[i], cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR))
    ia = cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR)
    return cv2.add(cv2.multiply(out, ia, scale=1 / 255), fg[..., :3])

def parca(i):
    a, b = round(BAS[i] * FPS), round((BAS[i] + SURE[i]) * FPS); ad = f"out/p{i}.mp4"; g = f"out/p{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-threads", "2", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", g], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(g, ad); return ad

def kapak():
    cv = C()
    with tr(cv, 540, 250, -.04): box(cv, -440, -110, 880, 220, 46, RED, 1, None); text(cv, "TESTERS", 0, 0, 170, WHT, isik=.3)
    with tr(cv, 540, 445, .03): text(cv, "WANTED!", 0, 0, 150, YEL, isik=.6, ol=16)
    with tr(cv, 335, 620, 0, .72):
        def ic(cv_, x, y, w, h):
            box(cv_, x, y + 64, w, 100, 0, (.96, .96, .98)); txt(cv_, "Google Play", x + 40, y + 114, 34, PLAYG, "Inter Display Black")
            koi(cv_, x + w / 2, y + 330, 130, 0)
            txt(cv_, "Testing program", x + w / 2, y + 520, 44, INK, "Inter Display Black", .5)
            tus(cv_, x + 40, y + 600, w - 80, 110, "BECOME A TESTER", PLAYG, size=38)
        global PX, PY
        o = PX, PY; PX, PY = -PW * SC / 2, 0; telefon(cv, 0, ic); PX, PY = o
    p = poz(el=(-178, -400), er=(178, -400), gul=1.3, kas=1, goz=1.2, sev=.85, renk=GREEN, agiz=.6)
    joje(cv, 840, 1520, .9, p, .3)
    with tr(cv, 800, 1650, -.03): box(cv, -250, -70, 500, 140, 40, GREEN, 1, None); text(cv, "FREE", 0, 0, 96, DARK)
    text(cv, "Play new games first", 540, 1820, 58, WHT, ol=12, maxw=980)
    cv.sf.flush(); cv.gs.flush()
    fg = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(H, W, 4)
    gl = np.frombuffer(cv.gs.get_data(), np.uint8).reshape(H // 4, W // 4, 4)[..., :3]
    gl = cv2.add(cv2.GaussianBlur(gl, (0, 0), 5), cv2.GaussianBlur(gl, (0, 0), 16))
    out = cv2.add(arka(GREEN), cv2.resize(gl, (W, H)))
    ia = cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR)
    cv2.imwrite("out/Testers_cover.jpg", cv2.add(cv2.multiply(out, ia, scale=1 / 255), fg[..., :3]), [1, 93])

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if sys.argv[1] == "kapak": kapak()
    elif sys.argv[1] == "kare":
        for t in map(float, sys.argv[2:]): cv2.imwrite(f"out/k_{t:05.2f}.jpg", frame(t), [1, 90])
    else:
        from multiprocessing import Pool
        with Pool(2) as h: h.map(parca, [3, 2, 4, 1, 5, 0, 6], chunksize=1)
        open("out/l.txt", "w").writelines(f"file 'p{i}.mp4'\n" for i in range(7))
        subprocess.run("ffmpeg -v error -y -f concat -i out/l.txt -c copy out/v.mp4", shell=True, check=True)
