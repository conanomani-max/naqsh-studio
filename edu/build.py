#!/usr/bin/env python3
# Build one vertical educational short from a lesson of the Naqsh workshop site.
# usage: build.py <index> <outdir>
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

IDX = int(sys.argv[1]); OUT = os.path.abspath(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
AR = json.load(open(f"{HERE}/lessons.json"))[IDX]
EN = json.load(open(f"{HERE}/en.json"))[IDX]
IMGMAP = {
 'lesson-strokes':['engine'], 'lesson-timing':['engine'], 'lesson-water':['cooling'], 'lesson-oil':['engine'],
 'lesson-fuel':['fuel'], 'lesson-exhaust':['exhaust'], 'lesson-gearbox':['gearbox'], 'lesson-fourwd':['drive','awd'],
 'lesson-brake':['brakes'], 'lesson-abs':['brakes'], 'lesson-susp':['suspension'], 'lesson-steer':['suspension'],
 'lesson-start':['starter','electric'], 'lesson-charge':['electric'], 'lesson-ac':['ac'], 'lesson-ev':['ev','hybrid'],
}
W, H = 1080, 1920
FB = f"{HERE}/fonts/IBMPlexSansArabic-Bold.ttf"; FR = f"{HERE}/fonts/IBMPlexSansArabic-Regular.ttf"
FK = f"{HERE}/fonts/ReemKufi-Bold.ttf"
RED = (196, 22, 28); INK = (20, 24, 27); MUTE = (82, 92, 98); OK = (10, 106, 75)
PIPER = os.path.expanduser("~/tts/v/bin/piper"); VOICE = os.path.expanduser("~/voices/ar_JO-kareem-medium.onnx")
os.makedirs(OUT, exist_ok=True)

def F(p, s):
    f = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    if p == FK:
        try: f.set_variation_by_axes([700])
        except Exception: pass
    return f

def bg():
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    cx, cy = W / 2, H * 0.4
    for r in range(1400, 0, -8):
        t = r / 1400
        c = tuple(int(255 * (1 - t) + v * t) for v in (194, 202, 206))
        d.ellipse([cx - r * 1.1, cy - r, cx + r * 1.1, cy + r], fill=c)
    return im

BG = bg()

def wrap(d, text, font, maxw, direction):
    words = text.split(); lines = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font, direction=direction) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def draw_lines(d, lines, font, y, fill, direction, lh, align="right", x0=70, x1=W - 70):
    for ln in lines:
        w_ = d.textlength(ln, font=font, direction=direction)
        x = x1 - w_ if align == "right" else (x0 if align == "left" else (W - w_) / 2)
        d.text((x, y), ln, font=font, fill=fill, direction=direction); y += lh
    return y

def header(im):
    d = ImageDraw.Draw(im)
    ch = AR['ch']; f = F(FB, 34)
    tw = d.textlength(ch, font=f, direction="rtl")
    d.rounded_rectangle([W - 70 - tw - 40, 70, W - 70, 70 + 62], 8, fill=RED)
    d.text((W - 70 - tw - 20, 76), ch, font=f, fill="white", direction="rtl")
    y = draw_lines(d, wrap(d, AR['name'], F(FK, 66), W - 140, "rtl"), F(FK, 66), 160, INK, "rtl", 92)
    d.text((W - 70 - d.textlength(EN['name'], font=F(FR, 32)), y + 4), EN['name'], font=F(FR, 32), fill=MUTE)
    d.text((70, 82), "ورشة نقش | شرح 3D", font=F(FB, 30), fill=MUTE, direction="rtl")
    return im

def card(kind, i=None, n=None, ar="", en="", opts=None, ok=None, reveal=False):
    im = header(BG.copy()); d = ImageDraw.Draw(im)
    top = 1270
    d.rounded_rectangle([40, top, W - 40, H - 120], 22, fill=(255, 255, 255), outline=(205, 211, 214), width=2)
    y = top + 40
    if kind == "step":
        lab = f"{i}/{n}"; f = F(FB, 40)
        d.rounded_rectangle([W - 80 - 130, y, W - 80, y + 64], 32, fill=INK)
        d.text((W - 80 - 65 - d.textlength(lab, font=f) / 2, y + 6), lab, font=f, fill="white")
        y += 90
        fa = F(FB, 48); y = draw_lines(d, wrap(d, ar, fa, W - 160, "rtl"), fa, y, INK, "rtl", 74, x1=W - 80)
        fe = F(FR, 30); draw_lines(d, wrap(d, en, fe, W - 160, "ltr"), fe, y + 16, MUTE, "ltr", 42, align="left", x0=80)
    elif kind == "quiz":
        d.text((W - 80 - d.textlength("سؤال للمحترفين 🔧", font=F(FB, 40), direction="rtl"), y), "سؤال للمحترفين", font=F(FB, 40), fill=RED, direction="rtl")
        y += 70
        fa = F(FB, 44); y = draw_lines(d, wrap(d, ar, fa, W - 160, "rtl"), fa, y, INK, "rtl", 66, x1=W - 80) + 20
        fo = F(FB, 38)
        for k, o in enumerate(opts):
            good = reveal and k == ok
            lines = wrap(d, o, fo, W - 260, "rtl"); h = 30 + 56 * len(lines)
            d.rounded_rectangle([80, y, W - 80, y + h], 14, fill=(225, 245, 236) if good else (238, 240, 241), outline=OK if good else (205, 211, 214), width=4 if good else 2)
            d.text((W - 120 - 20, y + 14), "أبج"[k], font=fo, fill=RED, direction="rtl")
            draw_lines(d, lines, fo, y + 14, OK if good else INK, "rtl", 56, x1=W - 180)
            y += h + 18
        if reveal:
            fw = F(FR, 34); draw_lines(d, wrap(d, en, fw, W - 160, "rtl"), fw, y + 6, MUTE, "rtl", 50, x1=W - 80)
        else:
            d.text((W - 80 - d.textlength("اكتب جوابك في التعليقات 👇", font=F(FB, 38), direction="rtl"), y + 10), "اكتب جوابك في التعليقات", font=F(FB, 38), fill=RED, direction="rtl")
    elif kind == "outro":
        fa = F(FK, 60); t = "تابع النجم للسيارات"; d.text(((W - d.textlength(t, font=fa, direction="rtl")) / 2, y + 60), t, font=fa, fill=INK, direction="rtl")
        fb = F(FB, 38); t = "كل يوم نظام جديد من داخل سيارتك"; d.text(((W - d.textlength(t, font=fb, direction="rtl")) / 2, y + 180), t, font=fb, fill=MUTE, direction="rtl")
    return im

def tts(text, path):
    subprocess.run([PIPER, "-m", VOICE, "-f", path, "--length_scale", "1.05", "--sentence_silence", "0.25"], input=text.encode(), check=True, capture_output=True)
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode())

def clean(t):
    return " ".join(s for s in re.split(r"(?<=\.)\s+", t) if not s.startswith("راقب")).strip()

segs = []  # (png, wav, img, dur)
imgs = IMGMAP[AR['id']]
steps = AR['steps']; n = len(steps)
hook = AR['name'] + "؟ خلني أوريك من الداخل."
p = f"{OUT}/s0"; d0 = tts(hook, p + ".wav"); card("hook").save(p + ".png")
# hook card shows the first step box empty -> use outro-less header only
im = header(BG.copy()); im.save(p + ".png"); segs.append((p, imgs[0], d0 + 0.4))
for i, t in enumerate(steps):
    t = clean(t); p = f"{OUT}/s{i+1}"
    du = tts(t, p + ".wav")
    card("step", i + 1, n, t, EN['steps'][i] if i < len(EN['steps']) else "").save(p + ".png")
    segs.append((p, imgs[min(i * len(imgs) // n, len(imgs) - 1)], du + 0.5))
q = AR['q']; p = f"{OUT}/q"
du = tts("سؤال للمحترفين: " + q['t'] + " اكتب جوابك في التعليقات.", p + ".wav")
card("quiz", ar=q['t'], opts=q['a']).save(p + ".png"); segs.append((p, imgs[-1], du + 1.5))
p = f"{OUT}/a"
du = tts("الجواب: " + q['a'][q['ok']] + ". " + q['why'], p + ".wav")
card("quiz", ar=q['t'], opts=q['a'], ok=q['ok'], reveal=True, en=q['why']).save(p + ".png"); segs.append((p, imgs[-1], du + 0.6))
p = f"{OUT}/o"; du = tts("تابع قناة النجم للسيارات، وكل يوم نشرح لك نظام جديد من داخل سيارتك.", p + ".wav")
card("outro").save(p + ".png"); segs.append((p, imgs[0], du + 0.5))

# render each segment: static card + zooming model image + logo + voice
parts = []
for k, (p, img, du) in enumerate(segs):
    z0 = 1.0 + 0.04 * (k % 2)
    zf = f"scale=w='trunc(980*({z0}+0.05*t/{du:.2f})/2)*2':h=-2:eval=frame"
    cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{du:.2f}", "-i", p + ".png",
           "-loop", "1", "-t", f"{du:.2f}", "-i", f"{HERE}/img/{img}.webp",
           "-i", os.path.expanduser("~/logo.png"), "-i", p + ".wav",
           "-filter_complex",
           f"[1:v]format=rgba,{zf}[m];[0:v][m]overlay=x='(W-w)/2':y='780-h/2':eval=frame[b];"
           f"[2:v]scale=150:150[l];[b][l]overlay=60:1720-150+0,fps=30,format=yuv420p[v];[3:a]apad=whole_dur={du:.2f},aresample=44100[a]",
           "-map", "[v]", "-map", "[a]", "-t", f"{du:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-b:a", "160k", f"{p}.mp4"]
    subprocess.run(cmd, check=True); parts.append(p + ".mp4")
open(f"{OUT}/list.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/final.mp4"], check=True)
print(AR['id'], sum(s[2] for s in segs))
