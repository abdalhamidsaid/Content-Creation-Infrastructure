#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
توليد دفعة صور من ComfyUI محلياً.
بياخد workflow مصدّر من ComfyUI فيه العلامات {{PROMPT}} و {{NEGATIVE}} و {{SEED}}،
وبيبدلها لكل وصف في الملف، وبيحفظ الصور.

تشغيل:
    python Visuals/03_comfyui_batch.py --workflow workflows/comfyui_txt2img.json         --prompts prompts.txt --out-dir output/generated/
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import uuid

HOST = os.environ.get("COMFYUI_HOST", "http://127.0.0.1:8188")


def post(path: str, body: dict) -> dict:
    req = urllib.request.Request(HOST + path, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def get(path: str):
    with urllib.request.urlopen(HOST + path, timeout=60) as r:
        raw = r.read()
    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError:
        return raw


def main() -> None:
    p = argparse.ArgumentParser(description="توليد صور من ComfyUI")
    p.add_argument("--workflow", required=True, help="workflow مصدّر من ComfyUI بصيغة API")
    p.add_argument("--prompts", required=True, help="ملف فيه وصف في كل سطر")
    p.add_argument("--negative", default="")
    p.add_argument("--out-dir", default="output/generated")
    a = p.parse_args()

    with open(a.workflow, encoding="utf-8") as f:
        template = f.read()
    with open(a.prompts, encoding="utf-8") as f:
        prompts = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    if not prompts:
        sys.exit("ملف الأوصاف فاضي")

    os.makedirs(a.out_dir, exist_ok=True)
    client = str(uuid.uuid4())

    for i, prompt in enumerate(prompts, 1):
        seed = int(time.time() * 1000) % 1000000 + i
        wf = (template.replace("{{PROMPT}}", prompt.replace('"', "'"))
                      .replace("{{NEGATIVE}}", a.negative.replace('"', "'"))
                      .replace("{{SEED}}", str(seed)))
        job = post("/prompt", {"prompt": json.loads(wf), "client_id": client})
        pid = job["prompt_id"]

        for _ in range(600):
            hist = get("/history/" + pid)
            if pid in hist:
                break
            time.sleep(1)
        else:
            print("انتهى الوقت من غير نتيجة: " + prompt[:40])
            continue

        for node in hist[pid].get("outputs", {}).values():
            for img in node.get("images", []):
                q = "/view?filename=%s&subfolder=%s&type=%s" % (
                    img["filename"], img.get("subfolder", ""), img.get("type", "output"))
                data = get(q)
                dst = os.path.join(a.out_dir, "%02d-%s" % (i, img["filename"]))
                with open(dst, "wb") as f:
                    f.write(data)
                print("[%d/%d] %s" % (i, len(prompts), dst))


if __name__ == "__main__":
    main()
