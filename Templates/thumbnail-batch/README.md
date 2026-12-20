# قالب: دفعة صور مصغرة

بياخد فولدر صور وملف عناوين، ويطلعلك صورة مصغرة لكل صورة.

## الأمر

```
python Templates/thumbnail-batch/run.py --images 04-images --titles 06-thumbnails/titles.txt --out 06-thumbnails
```

للشورت:

```
python Templates/thumbnail-batch/run.py --images 04-images --titles titles.txt --out thumbs --vertical
```

## ملف العناوين

ملف نصي عادي، كل سطر عنوان:

```
The Bridge That Fell in the Storm
The Ship That Broke in Half
```

لو الصور أكتر من العناوين، العناوين بتتكرر بالترتيب.

## إيه اللي بيتعمل في الصورة

- تملية المقاس بالكامل من غير تشويه.
- زيادة تشبّع اللون والتباين شوية.
- تظليل تدريجي من تحت لفوق.
- العنوان بأكبر حجم يدخل في ٣ سطور، بحدود غامقة تبان على أي خلفية.

## قواعد العنوان

- كلمتين لتلاتة بالكتير.
- مش جملة كاملة.
- الكلمة الأهم في الأول.
