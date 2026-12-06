"""CI/CD izah videosu (1280x720) — səsləndirmə aud/*.wav, səhnələr burada çəkilir."""
import json, math, re, subprocess, wave, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r"C:\Users\user\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
W, H, FPS = 1280, 720, 30
PAD = 0.9  # səhnə sonu fasilə
BG, PANEL, PANEL2 = (14, 20, 38), (30, 41, 68), (44, 58, 92)
WHITE, MUTE = (240, 244, 250), (140, 152, 178)
YEL, GRN, RED, BLU, PUR, ORG = (255, 210, 40), (52, 199, 89), (255, 69, 58), (40, 140, 255), (175, 100, 245), (255, 149, 0)
FONT, FONTB, FONTSB, EMO, MONO = ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguisb.ttf",
                                  "C:/Windows/Fonts/seguiemj.ttf", "C:/Windows/Fonts/consola.ttf")
_fc, _ec = {}, {}


def F(s, p=FONTB):
    s = max(6, int(s))
    if (p, s) not in _fc:
        _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]


def emoji(ch, size):
    size = max(4, int(size))
    if (ch, size) not in _ec:
        tmp = Image.new("RGBA", (420, 220), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((10, 20), ch, font=F(109, EMO), embedded_color=True)
        tmp = tmp.crop(tmp.getbbox())
        sc = size / 109
        _ec[(ch, size)] = tmp.resize((max(1, int(tmp.width * sc)), max(1, int(tmp.height * sc))), Image.LANCZOS)
    return _ec[(ch, size)]


def put_emoji(im, ch, cx, cy, size, alpha=1.0):
    if size < 4 or alpha <= 0:
        return
    e = emoji(ch, size)
    if alpha < 1:
        e = e.copy(); a = e.getchannel("A").point(lambda v: int(v * alpha)); e.putalpha(a)
    im.paste(e, (int(cx - e.width / 2), int(cy - e.height / 2)), e)


def cl(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = cl(x); return x * x * (3 - 2 * x)


def eob(x):
    x = cl(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * cl(k)) for i in range(3))


def tc(d, cx, y, s, f, col=WHITE):
    w = d.textlength(s, font=f)
    d.text((cx - w / 2, y), s, font=f, fill=col)


def box(d, x, y, w, h, fill=PANEL, outline=None, r=16, wid=3):
    d.rounded_rectangle((x, y, x + w, y + h), r, fill=fill, outline=outline, width=wid)


def lbox(d, cx, cy, w, h, text, fill=PANEL, outline=None, f=None, col=WHITE, k=1.0):
    """mərkəzli qutu, k = böyümə (0..1)"""
    s = eob(k)
    if s <= 0.02:
        return
    ww, hh = w * s, h * s
    box(d, cx - ww / 2, cy - hh / 2, ww, hh, fill, outline, r=int(14 * s))
    if s > 0.6 and text:
        f = f or F(24)
        lines = text.split("\n")
        lh = f.size * 1.2
        y0 = cy - lh * len(lines) / 2
        for i, ln in enumerate(lines):
            tc(d, cx, y0 + i * lh - 2, ln, f, col)


def arrow(d, x1, y1, x2, y2, col=WHITE, wid=5, k=1.0, head=16):
    k = cl(k)
    if k <= 0:
        return
    xe, ye = x1 + (x2 - x1) * k, y1 + (y2 - y1) * k
    d.line((x1, y1, xe, ye), fill=col, width=wid)
    a = math.atan2(ye - y1, xe - x1)
    p = [(xe, ye), (xe - head * math.cos(a - 0.45), ye - head * math.sin(a - 0.45)),
         (xe - head * math.cos(a + 0.45), ye - head * math.sin(a + 0.45))]
    d.polygon(p, fill=col)


def check(im, cx, cy, size, k=1.0, ok=True):
    if k <= 0:
        return
    put_emoji(im, "✅" if ok else "❌", cx, cy, size * eob(k))


def spinner(d, cx, cy, r, t, col=YEL):
    for i in range(8):
        a = t * 6 + i * math.pi / 4
        v = (i + 1) / 8
        d.ellipse((cx + r * math.cos(a) - 4, cy + r * math.sin(a) - 4, cx + r * math.cos(a) + 4, cy + r * math.sin(a) + 4),
                  fill=mix(BG, col, v))


# ------------------------------------------------------------------ ümumi çərçivə
STATIONS = ["Push", "Test", "Giriş", "Build", "Rollout", "Yoxlama"]
SCENE_ST = {"push": 0, "trigger": 0, "tests": 1, "login": 2, "diff": 2, "build": 3, "rollout": 4, "smoke": 5}
REPL = [("si-ay, si-di", "CI/CD"), ("Githaba", "GitHub-a"), ("Githabda", "GitHub-da"), ("Githab", "GitHub"), ("payplaynı", "pipeline-ı"),
        ("Payplayn", "Pipeline"), ("payplayn", "pipeline"), ("Openşiftə", "OpenShift-ə"), ("Openşiftin", "OpenShift-in"), ("Openşift", "OpenShift"),
        ("git puş", "git push"), ("Devops-un", "DevOps-un"), ("devops", "DevOps"), ("şell", "shell"), ("Dokerfayl", "Dockerfile"),
        ("branca", "branch-a"), ("branç", "branch"), ("pul rikvest", "pull request")]


def disp(t):
    for a, b in REPL:
        t = t.replace(a, b)
    return t


def chrome(im, d, key, t):
    # yuxarı: addım xətti
    st = SCENE_ST.get(key)
    n = len(STATIONS)
    x0, x1, y = 120, W - 120, 42
    gap = (x1 - x0) / (n - 1)
    d.line((x0, y, x1, y), fill=PANEL2, width=4)
    for i, s in enumerate(STATIONS):
        x = x0 + i * gap
        on = key == "summary" or (st is not None and i <= st)
        cur = st == i
        col = YEL if cur else (GRN if on else PANEL2)
        r = 13 if cur else 10
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        f = F(17, FONTB if cur else FONTSB)
        tc(d, x, y + 16, s, f, WHITE if (on or cur) else MUTE)


def subtitles(im, d, text, t, dur):
    sents = [s.strip() for s in re.split(r"(?<=[.!?:])\s+", disp(text)) if s.strip()]
    tot = sum(len(s) for s in sents)
    speak = dur - PAD
    acc, cur = 0, sents[-1]
    for s in sents:
        acc += len(s)
        if t <= speak * acc / tot:
            cur = s; break
    d.rectangle((0, H - 108, W, H), fill=(8, 12, 24))
    f = F(28, FONTSB)
    words, lines, ln = cur.split(), [], ""
    for w_ in words:
        if d.textlength(ln + " " + w_, font=f) > W - 120:
            lines.append(ln); ln = w_
        else:
            ln = (ln + " " + w_).strip()
    lines.append(ln)
    y0 = H - 54 - len(lines) * 19
    for i, l in enumerate(lines[:3]):
        tc(d, W / 2, y0 + i * 38, l, f, WHITE)


def title(d, s, k=1.0, y=88):
    if k > 0:
        tc(d, W / 2, y, s, F(38), mix(BG, WHITE, ease(k * 3)))


# ------------------------------------------------------------------ səhnələr (t: saniyə, D: müddət)
def s_intro(im, d, t, D):
    tc(d, W / 2, 140, "Koddan canlı sayta", F(64), mix(BG, WHITE, ease(t / 0.6)))
    tc(d, W / 2, 222, "CI/CD necə işləyir — addım-addım", F(32, FONTSB), mix(BG, YEL, ease((t - .4) / .6)))
    items = [("💻", "Developer"), ("⚙️", "Pipeline"), ("☸️", "OpenShift"), ("🌐", "Sayt")]
    for i, (e, s) in enumerate(items):
        k = (t - 1.0 - i * 0.7) / 0.5
        x = 220 + i * 280
        put_emoji(im, e, x, 400, 110 * eob(k))
        if k > 0.5:
            tc(d, x, 470, s, F(26), WHITE)
        if i and k > 0:
            arrow(d, x - 280 + 75, 400, x - 75, 400, MUTE, 5, k)


def s_manual(im, d, t, D):
    title(d, "Əvvəl: hər şey əl ilə", t)
    put_emoji(im, "😰", 230, 330, 150 * eob(t / .5))
    steps = ["Kodu kopyala", "Serverə qoşul", "Faylları köçür", "Əmrləri bir-bir yaz", "Restart et"]
    for i, s in enumerate(steps):
        k = (t - .6 - i * .55) / .3
        if k > 0:
            y = 170 + i * 62
            box(d, 420, y, 420, 50, PANEL)
            d.text((440, y + 8), f"{i+1}. {s}", font=F(26, FONTSB), fill=WHITE)
            put_emoji(im, "⏳", 810, y + 25, 30)
    if t > 4.2:
        k = (t - 4.2) / .4
        lbox(d, 1060, 230, 300, 90, "1 səhv =\nsayt düşür 💥", (90, 20, 25), RED, F(26), k=k)
    if t > D * 0.72:
        lbox(d, 1060, 420, 300, 90, "Həll: avtomatik!", (20, 70, 40), GRN, F(30), k=(t - D * .72) / .4)


def editor(im, d, x, y, w, h, lines, hl=None):
    box(d, x, y, w, h, (22, 27, 40), PANEL2, 12)
    for i, c in enumerate([RED, YEL, GRN]):
        d.ellipse((x + 16 + i * 22, y + 14, x + 30 + i * 22, y + 28), fill=c)
    for i, (ln, col) in enumerate(lines):
        yy = y + 46 + i * 34
        if hl == i:
            d.rectangle((x + 6, yy - 3, x + w - 6, yy + 30), fill=(60, 55, 20))
        d.text((x + 20, yy), ln, font=F(23, MONO), fill=col)


def s_push(im, d, t, D):
    title(d, "1. Developer kodu yazır və göndərir", t)
    put_emoji(im, "💻", 140, 330, 120)
    tgt = "Bopa Bank v2"
    typed = min(len(tgt), 9 + int(max(0, t - 1.2) / 0.35)) if t > 1.2 else 9
    lines = [("// App.tsx", MUTE), ("<h1>", BLU), ("  " + tgt[:typed] + ("|" if int(t * 3) % 2 and typed < len(tgt) else ""), YEL), ("</h1>", BLU)]
    editor(im, d, 240, 170, 420, 210, lines, hl=2 if t > 1.2 else None)
    # git push: nöqtə uçur
    if t > 3.4:
        k = ease((t - 3.4) / 1.6)
        arrow(d, 680, 280, 920, 280, MUTE, 4, k)
        tc(d, 800, 236, "git push", F(26, MONO), YEL)
        put_emoji(im, "📦", 680 + 240 * k, 280, 44)
    k2 = (t - 4.6) / .5
    if k2 > 0:
        lbox(d, 1060, 280, 240, 150, "", PANEL, WHITE, k=k2)
        put_emoji(im, "🐙", 1060, 255, 62 * eob(k2))
        if k2 > .6:
            tc(d, 1060, 300, "GitHub", F(30))
    if t > 6.0:
        tc(d, 1060, 380, "kodun evi", F(22, FONTSB), MUTE)


def s_trigger(im, d, t, D):
    title(d, "GitHub pipeline-ı işə salır", t)
    lbox(d, 200, 320, 220, 130, "GitHub", PANEL, WHITE, F(30), k=t / .4)
    put_emoji(im, "⚡", 380, 320, 70 * eob((t - .8) / .4))
    yaml = [("on: push", YEL), ("jobs:", WHITE), ("  test:   ...", GRN), ("  deploy:", WHITE), ("    needs: test", MUTE), ("    oc start-build", BLU), ("    oc rollout", BLU)]
    n = int(cl((t - 1.2) / 3.5) * len(yaml) + 0.999)
    hl = min(n - 1, len(yaml) - 1) if n else None
    box(d, 470, 150, 460, 320, (22, 27, 40), PANEL2, 12)
    d.text((490, 162), ".github/workflows/cicd.yml", font=F(20, MONO), fill=MUTE)
    for i in range(n):
        yy = 200 + i * 37
        if i == hl:
            d.rectangle((476, yy - 3, 924, yy + 31), fill=(60, 55, 20))
        d.text((496, yy), yaml[i][0], font=F(24, MONO), fill=yaml[i][1])
    if t > 5:
        lbox(d, 1110, 320, 250, 110, "Resept:\nnə, hansı sıra", PANEL, YEL, F(26), k=(t - 5) / .4)


def s_tests(im, d, t, D):
    title(d, "2. Testlər — 6 maşın eyni anda", t)
    jobs = ["account", "transaction", "notification", "shell", "mfe-accounts", "mfe-transfers"]
    red_at = D * 0.62
    for i, j in enumerate(jobs):
        r, c = divmod(i, 3)
        cx, cy = 260 + c * 300, 210 + r * 150
        k = (t - .4 - i * .15) / .4
        fail = t > red_at and i == 1
        done = t > 2.6 + i * 0.45
        out = RED if fail else (GRN if done else PANEL2)
        lbox(d, cx, cy, 280, 100, "", PANEL, out, k=k)
        if eob(k) > .7:
            put_emoji(im, "☕" if r == 0 else "⚛️", cx - 108, cy, 34)
            d.text((cx - 84, cy - 16), j, font=F(21, FONTSB), fill=WHITE)
            if fail:
                check(im, cx + 112, cy, 34, (t - red_at) / .3, ok=False)
            elif done:
                check(im, cx + 112, cy, 34, (t - 2.6 - i * .45) / .3)
            else:
                spinner(d, cx + 112, cy, 14, t)
    # deploy qapısı
    gx = 1150
    lbox(d, gx, 285, 170, 90, "Deploy", PANEL, GRN if t < red_at else RED, F(28), k=(t - 2) / .4)
    if t < red_at:
        arrow(d, 1000, 285, gx - 90, 285, GRN, 5, (t - 5.5) / .6)
    else:
        k = eob((t - red_at - .3) / .4)
        if k > 0:
            d.rounded_rectangle((990, 230, 1050, 340), 8, fill=RED)
            tc(d, 1020, 262, "STOP", F(16), WHITE)
            put_emoji(im, "🛑", 1020, 315, 34 * k)


def s_login(im, d, t, D):
    title(d, "3. OpenShift-ə təhlükəsiz giriş", t)
    lbox(d, 210, 300, 240, 120, "Deploy job\n(GitHub)", PANEL, BLU, F(26), k=t / .4)
    # seyf
    kv = (t - 1) / .5
    lbox(d, 640, 300, 300, 200, "", (40, 30, 60), PUR, k=kv)
    if eob(kv) > .7:
        put_emoji(im, "🔐", 640, 240, 56)
        tc(d, 640, 280, "GitHub Secrets", F(26), WHITE)
        for i, s in enumerate(["OPENSHIFT_TOKEN  ••••••", "OPENSHIFT_SERVER", "OPENSHIFT_PROJECT"]):
            tc(d, 640, 318 + i * 30, s, F(18, MONO), YEL if i == 0 else MUTE)
    lbox(d, 1080, 300, 260, 170, "", PANEL, (238, 0, 0), k=(t - 2) / .4)
    if t > 2.3:
        put_emoji(im, "☸️", 1080, 270, 60)
        tc(d, 1080, 320, "OpenShift", F(28))
    if t > 3.2:
        k = ease((t - 3.2) / 2.0)
        x = 330 + (930 - 330) * k
        put_emoji(im, "🔑", x, 420, 46)
        arrow(d, 330, 450, 330 + 600 * k, 450, YEL, 3, 1)
    if t > 5.4:
        lbox(d, 1080, 430, 220, 50, "oc login OK", (20, 70, 40), GRN, F(24, MONO), k=(t - 5.4) / .4)
    if t > D * .65:
        k = (t - D * .65) / .4
        lbox(d, 640, 500, 520, 56, "Token kodda YOX → gizli və şifrəli", (60, 20, 25), RED, F(24), k=k)


def s_diff(im, d, t, D):
    title(d, "Nə dəyişib? Yalnız onu yığ", t)
    dirs = ["services/account-service", "services/transaction-service", "services/notification-service", "frontend/shell", "frontend/mfe-accounts", "frontend/mfe-transfers"]
    scan = cl((t - .8) / 3.0) * len(dirs)
    for i, s in enumerate(dirs):
        y = 150 + i * 56
        ch = i == 3
        seen = scan > i
        col = (70, 60, 15) if (ch and seen) else PANEL
        box(d, 140, y, 560, 46, col, YEL if (ch and seen) else None, 10)
        d.text((160, y + 8), s, font=F(23, MONO), fill=WHITE if (ch or not seen) else MUTE)
        if seen:
            d.text((600, y + 9), "dəyişib" if ch else "eyni", font=F(21, FONTSB), fill=YEL if ch else MUTE)
    if 0 < scan < len(dirs):
        yy = 150 + scan * 56
        d.line((130, yy, 710, yy), fill=YEL, width=3)
    if t > 4.2:
        k = ease((t - 4.2) / 1.2)
        tc(d, 1000, 160, "Deploy vaxtı", F(28))
        for j, (lab, val, col) in enumerate([("1-ci (hamısı)", 9.0, RED), ("2-ci (yalnız shell)", 1.5, GRN)]):
            y = 230 + j * 120
            d.text((800, y - 34), lab, font=F(22, FONTSB), fill=WHITE)
            wv = 380 * val / 9 * k
            d.rounded_rectangle((800, y, 800 + max(8, wv), y + 46), 8, fill=col)
            d.text((800 + max(8, wv) + 10, y + 6), f"{val:g} dəq", font=F(26), fill=WHITE)


def s_build(im, d, t, D):
    title(d, "4. Image build: kod → konteyner", t)
    df = [("FROM node:20", BLU), ("COPY . .", WHITE), ("RUN npm run build", YEL), ("FROM nginx", BLU), ("COPY dist /html", WHITE)]
    box(d, 90, 150, 380, 260, (22, 27, 40), PANEL2, 12)
    d.text((110, 160), "Dockerfile", font=F(20, MONO), fill=MUTE)
    n = int(cl((t - .5) / 3.0) * len(df) + .999)
    for i in range(n):
        d.text((110, 200 + i * 40), df[i][0], font=F(24, MONO), fill=df[i][1])
    # qatlar konteynerə yığılır
    cols = [BLU, PUR, YEL, ORG, GRN]
    for i in range(n):
        k = ease((t - .8 - i * .6) / .6)
        y_t = 400 - i * 38
        y = 200 + i * 40 + (y_t - 200 - i * 40) * k
        x = 470 + (600 - 470) * k
        d.rounded_rectangle((x, y, x + 230, y + 32), 6, fill=cols[i])
    if t > 3.8:
        d.rounded_rectangle((590, 240, 840, 444), 14, outline=WHITE, width=4)
        tc(d, 715, 452, "konteyner imici", F(22, FONTSB), WHITE)
        put_emoji(im, "📦", 715, 205, 48)
    if t > 5.0:
        k = ease((t - 5.0) / 1.4)
        arrow(d, 850, 340, 850 + 140 * k, 340, MUTE, 5, 1)
        lbox(d, 1110, 340, 230, 150, "Registry\n(anbar)", PANEL, GRN, F(28), k=(t - 5.4) / .4)
        if t > 6.2:
            tc(d, 1110, 430, "shell:latest", F(20, MONO), YEL)


def pod(d, im, cx, cy, r, label, col, alpha=1.0, prog=None):
    if alpha <= 0:
        return
    c = mix(BG, col, alpha)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=mix(BG, PANEL, alpha), outline=c, width=5)
    tc(d, cx, cy - 18, label, F(30), mix(BG, WHITE, alpha))
    if prog is not None and prog < 1:
        d.arc((cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10), -90, -90 + 360 * prog, fill=YEL, width=5)


def s_rollout(im, d, t, D):
    title(d, "5. Rollout: sayt dayanmadan yenilənir", t)
    put_emoji(im, "👥", 140, 330, 90)
    old_a = 1 - ease((t - D * .72) / .8)
    newk = cl((t - 1.5) / 2.0)
    ready = t > 4.2
    switch = ease((t - 5.2) / 1.2)
    pod(d, im, 620, 230, 80, "v1", BLU, old_a)
    if newk > 0:
        pod(d, im, 620, 440, 80, "v2", GRN if ready else MUTE, eob(newk), prog=cl((t - 2) / 2.2))
        if not ready:
            tc(d, 760, 430, "hazırlanır…", F(22, FONTSB), YEL)
        else:
            tc(d, 760, 430, "sağlam", F(22, FONTSB), GRN)
    # trafik
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        to_new = switch
        ty = 230 + (440 - 230) * to_new
        x = 200 + (520 - 200) * ph
        y = 330 + (ty - 330) * ph
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=YEL)
    if old_a < .5:
        tc(d, 760, 220, "silindi", F(22, FONTSB), MUTE)
    lbox(d, 1070, 330, 280, 110, "0 saniyə\nfasilə", (20, 70, 40), GRN, F(30), k=(t - D * .75) / .4)


def s_smoke(im, d, t, D):
    title(d, "6. Son yoxlama (smoke test)", t)
    urls = ["/", "/api/accounts", "/api/transfers", "/api/notifications"]
    for i, u in enumerate(urls):
        k = (t - .6 - i * .7) / .3
        if k > 0:
            y = 160 + i * 64
            box(d, 90, y, 470, 50, PANEL)
            d.text((110, y + 10), "curl " + u, font=F(23, MONO), fill=WHITE)
            if t > 1.0 + i * .7:
                d.text((470, y + 9), "200", font=F(26), fill=GRN)
                check(im, 535, y + 25, 30, (t - 1 - i * .7) / .3)
    # brauzer
    bk = (t - D * .55) / .5
    if bk > 0:
        s = eob(bk)
        x, y, w, h = 650, 150, 540 * s, 330 * s
        box(d, x, y, w, h, (245, 246, 250), None, 14)
        if s > .8:
            d.rectangle((x, y, x + w, y + 40), fill=(220, 224, 232))
            for i, c in enumerate([RED, YEL, GRN]):
                d.ellipse((x + 14 + i * 22, y + 13, x + 28 + i * 22, y + 27), fill=c)
            d.rounded_rectangle((x + 90, y + 9, x + w - 20, y + 31), 10, fill=WHITE)
            d.text((x + 104, y + 10), "bopa-bank…openshiftapps.com", font=F(16, FONT), fill=(90, 90, 100))
            put_emoji(im, "🏦", x + 120, y + 130, 64)
            d.text((x + 170, y + 100), "Bopa Bank v2", font=F(46), fill=(20, 20, 30))
            d.text((x + 50, y + 200), "Yeni versiya canlıdadır 🎉".replace(" 🎉", ""), font=F(26, FONTSB), fill=(30, 140, 60))


def s_pr(im, d, t, D):
    title(d, "Real işdə: branch + pull request", t)
    # birbaşa main — yanlış
    if t < D * .3:
        lbox(d, 640, 170, 520, 60, "birbaşa main-ə push", (60, 20, 25), RED, F(28), k=t / .4)
        check(im, 920, 170, 44, (t - .8) / .3, ok=False)
    my = 470
    k = ease((t - 1.5) / 1.0)
    d.line((120, my, 120 + 1040 * k, my), fill=BLU, width=8)
    tc(d, 90, my - 14, "main", F(22), BLU) if False else d.text((60, my - 16), "main", font=F(22), fill=BLU)
    if t > 2.5:
        kb = ease((t - 2.5) / 1.0)
        d.line((300, my, 380, 300), fill=PUR, width=6)
        d.line((380, 300, 380 + 380 * kb, 300), fill=PUR, width=6)
        d.text((390, 255), "feature branch", font=F(22, FONTSB), fill=PUR)
        for i in range(int(kb * 3)):
            cx = 440 + i * 110
            d.ellipse((cx - 13, 287, cx + 13, 313), fill=PUR, outline=WHITE, width=3)
    if t > 4.0:
        pk = (t - 4.0) / .4
        lbox(d, 900, 235, 280, 150, "", PANEL, YEL, k=pk)
        if eob(pk) > .7:
            tc(d, 900, 175, "Pull Request", F(26), YEL)
            d.text((790, 220), "testlər", font=F(24, FONTSB), fill=WHITE)
            check(im, 990, 235, 34, (t - 5) / .3)
            d.text((790, 263), "review", font=F(24, FONTSB), fill=WHITE)
            check(im, 990, 277, 34, (t - 6.5) / .3)
    if t > 7.5:
        km = ease((t - 7.5) / .8)
        arrow(d, 760, 300, 760 + (900 - 760) * km, 300 + (my - 300) * km, GRN, 6, 1)
        d.ellipse((887, my - 15, 917, my + 15), fill=GRN, outline=WHITE, width=3)
        d.text((930, my - 60), "merge → deploy 🚀".replace(" 🚀", ""), font=F(24), fill=GRN)


def s_rollback(im, d, t, D):
    title(d, "Səhv çıxsa: rollback", t)
    vs = [("v1", GRN), ("v2", GRN), ("v3", RED)]
    for i, (v, c) in enumerate(vs):
        k = (t - .4 - i * .6) / .3
        cx = 260 + i * 300
        lbox(d, cx, 320, 180, 110, v, PANEL, c, F(40), k=k)
        if i:
            arrow(d, cx - 300 + 95, 320, cx - 95, 320, MUTE, 4, k)
    if t > 2.4:
        put_emoji(im, "💥", 1010, 300, 60 * eob((t - 2.4) / .3))
        put_emoji(im, "😡", 1010, 360, 50 * eob((t - 2.7) / .3))
    if t > 3.6:
        k = ease((t - 3.6) / 1.2)
        arrow(d, 860, 240, 860 + (560 - 860) * k, 240, YEL, 6, 1)
        tc(d, 710, 180, "oc rollout undo", F(26, MONO), YEL)
    if t > 5.2:
        lbox(d, 560, 470, 360, 70, "v2 yenidən canlı", (20, 70, 40), GRN, F(28), k=(t - 5.2) / .4)
        tc(d, 560, 518, "saniyələr içində", F(22, FONTSB), MUTE)


def s_summary(im, d, t, D):
    title(d, "Bütün yol bir baxışda", t)
    st = [("💻", "Push"), ("🧪", "Test"), ("🔐", "Giriş"), ("📦", "Build"), ("🔄", "Rollout"), ("✅", "Yoxlama"), ("🌐", "Canlı")]
    n = len(st)
    for i, (e, s) in enumerate(st):
        k = (t - .4 - i * .9) / .4
        x = 110 + i * (1060 / (n - 1))
        lbox(d, x, 300, 140, 140, "", PANEL, YEL if 0 < (t - .4 - i * .9) < .9 else GRN, k=k)
        if eob(k) > .7:
            put_emoji(im, e, x, 285, 56)
            tc(d, x, 322, s, F(22), WHITE)
        if i and k > 0:
            arrow(d, x - 1060 / (n - 1) + 72, 300, x - 72, 300, MUTE, 3, k, head=10)
    if t > D * .7:
        tc(d, W / 2, 440, "DevOps = bu yolu qurmaq, sürətli və təhlükəsiz saxlamaq", F(30), mix(BG, YEL, ease((t - D * .7) / .6)))


SCENES = dict(intro=s_intro, manual=s_manual, push=s_push, trigger=s_trigger, tests=s_tests, login=s_login, diff=s_diff,
              build=s_build, rollout=s_rollout, smoke=s_smoke, pr=s_pr, rollback=s_rollback, summary=s_summary)


def wav_len(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def main():
    script = json.loads(Path("script.json").read_text(encoding="utf-8"))
    only = sys.argv[1] if len(sys.argv) > 1 else None
    plan = []
    for k, txt in script:
        a = Path("aud") / f"{k}.wav"
        dur = (wav_len(a) if a.exists() else len(txt) / 14) + PAD
        plan.append((k, txt, dur, a))
    if only:  # sınaq: bir səhnənin kadrları
        k, txt, dur, a = next(p for p in plan if p[0] == only)
        for frac in (0.15, 0.5, 0.9):
            im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
            chrome(im, d, k, dur * frac); SCENES[k](im, d, dur * frac, dur); subtitles(im, d, txt, dur * frac, dur)
            im.save(f"_chk_{k}_{int(frac*100)}.jpg", quality=80)
        return
    # səs: hamısını birləşdir (24 kHz mono)
    SR = 24000
    chunks = []
    for k, txt, dur, a in plan:
        buf = np.zeros(int(SR * dur), dtype=np.float32)
        if a.exists():
            with wave.open(str(a)) as w:
                x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            buf[: len(x)] = x[: len(buf)]
        chunks.append(buf)
    audio = np.concatenate(chunks)
    audio = audio / max(1e-6, np.abs(audio).max()) * 0.9
    with wave.open("narration.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "narration.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "medium",
                          "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", "cicd-izah.mp4"], stdin=subprocess.PIPE)
    for k, txt, dur, a in plan:
        for fi in range(int(dur * FPS)):
            t = fi / FPS
            im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
            chrome(im, d, k, t); SCENES[k](im, d, t, dur); subtitles(im, d, txt, t, dur)
            p.stdin.write(im.tobytes())
        print(k, round(dur, 1), flush=True)
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    main()
