#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تنضيف الصوت: إزالة دوشة الخلفية، ثم ضبط المستوى على -14 LUFS (معيار يوتيوب وتيك توك).

تشغيل:
    python Audio/03_clean_audio.py --in output/voice.wav --out output/voice_clean.wav
"""
import argparse
import os
import shutil
import subprocess
import sys

import numpy as np

try:
    import noisereduce as nr
    import soundfile as sf
except ImportError:
    sys.exit("ناقص المكتبات: pip install -r Audio/requirements.txt")


def main() -> None:
    p = argparse.ArgumentParser(description="تنضيف الصوت")
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--strength", type=float, default=0.85, help="0.5 هادي، 1.0 قوي")
    p.add_argument("--lufs", default="-14")
    a = p.parse_args()

    data, rate = sf.read(a.inp, always_2d=True)
    cleaned = np.stack([nr.reduce_noise(y=data[:, c], sr=rate, prop_decrease=a.strength)
                        for c in range(data.shape[1])], axis=1)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    tmp = a.out + ".pre.wav"
    sf.write(tmp, cleaned, rate)

    ff = shutil.which("ffmpeg")
    if ff:
        subprocess.run([ff, "-y", "-i", tmp, "-af",
                        "loudnorm=I=" + a.lufs + ":TP=-1.5:LRA=11",
                        "-ar", "48000", a.out], check=True)
        os.remove(tmp)
        print("تم: " + a.out + " (منضف ومستوى الصوت مضبوط على " + a.lufs + " LUFS)")
    else:
        os.replace(tmp, a.out)
        print("تم التنضيف فقط. ffmpeg مش موجود فضبط المستوى متأجل: " + a.out)


if __name__ == "__main__":
    main()
