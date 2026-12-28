# -*- coding: utf-8 -*-
"""Yayın kapağı (1280x720): sunucu, sorulu atkı, tek vaat.  python canli/uzman/kapak.py cikti.jpg"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import sahne as sh, cv2, numpy as np
def main(yol):
    w, h = 782, 720; Y = sh.sy.Yuz(w, h); A = sh.Atki(w, h); A.tak("SENİN ŞEHRİN?", (.80, .08, .12))
    for i in range(16): Y.atki = A.al(1 / 15); k = Y.ciz(.55 if i > 6 else 0, 0, 1 / 15, i > 5)
    G = np.zeros((720, 1280, 3), np.uint8); K = sh.Kalem(1280, 720); K.zemin((.10, .13, .30), (.03, .04, .10)); G[:] = K.al(); m = np.clip(np.linspace(6, 0, w) , 0, 1)[None, :, None]; G[:, :w] = (k * m + G[:, :w] * (1 - m)).astype(np.uint8)
    K = sh.Kalem(1280, 720, True); K.kut(690, 40, 276, 82, 18, (.86, .06, .12)); K.c.arc(728, 81, 13, 0, 7); K.c.set_source_rgb(1, 1, 1); K.c.fill(); K.yaz("CANLI", 754, 104, 60, (1, 1, 1))
    def kontur(t, x, y, b, r, mx=None):
        g = K.tw(t, b); b = b * min(1, (mx or 1e9) / g); K.c.set_font_size(b); K.c.move_to(x, y); K.c.text_path(t); K.c.set_line_width(b * .20); K.c.set_line_join(sh.cairo.LINE_JOIN_ROUND); K.c.set_source_rgb(.03, .03, .08); K.c.stroke_preserve(); K.c.set_source_rgb(*r); K.c.fill()
    kontur("ŞEHRİNİ", 690, 262, 150, (1, 1, 1), 560); kontur("YAZ,", 690, 392, 150, (1, 1, 1), 560); kontur("ATKISINI", 690, 520, 132, (1., .80, .22), 560); kontur("TAKSIN!", 690, 640, 132, (1., .80, .22), 560); a = K.al4(); al = a[..., 3:] / 255; G = (G * (1 - al) + a[..., :3]).astype(np.uint8); cv2.imwrite(yol, G, [1, 93])
main(sys.argv[1])
