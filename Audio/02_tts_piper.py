#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تحويل نص لصوت باستخدام Piper محلياً.
نزّل ملف الصوت (.onnx) وملف (.onnx.json) مرة واحدة من صفحة Piper، وحطهم في مجلد models/.

تشغيل:
    python Audio/02_tts_piper.py --text-file output/script.txt --model models/ar_JO-kareem-medium.onnx --out output/voice.wav
"""
import argparse
import os
import shutil
import subprocess
import sys


def main() -> None:
    p = argparse.ArgumentParser(description="تحويل نص لصوت (Piper)")
    p.add_argument("--text-file", required=True)
    p.add_argument("--model", required=True, help="مسار ملف .onnx")
    p.add_argument("--out", default="output/voice.wav")
    p.add_argument("--speaker", default=None, help="رقم المتحدث لو الموديل فيه أكتر من صوت")
    p.add_argument("--length-scale", default="1.0", help="أكبر من 1 = كلام أبطأ")
    a = p.parse_args()

    exe = shutil.which("piper") or shutil.which("piper.exe")
    if not exe:
        sys.exit("مش لاقي piper في الجهاز. نزّله من github.com/OHF-Voice/piper1-gpl (مجاني) وضيفه للـ PATH")
    if not os.path.exists(a.model):
        sys.exit("ملف الموديل مش موجود: " + a.model)

    with open(a.text_file, encoding="utf-8") as f:
        text = f.read().strip()
    if not text:
        sys.exit("الملف فاضي: " + a.text_file)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    cmd = [exe, "--model", a.model, "--output_file", a.out,
           "--length_scale", str(a.length_scale)]
    if a.speaker is not None:
        cmd += ["--speaker", str(a.speaker)]

    subprocess.run(cmd, input=text.encode("utf-8"), check=True)
    print("تم: " + a.out)


if __name__ == "__main__":
    main()
