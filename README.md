# Afyaa Al-Wahy — Book Reflections in JSON

The reflections of the Arabic book **Afyaa Al-Wahy** (أفياء الوحي) by Abdullah Belqasim Al-Bakri: 1,481 reflections in 899 records, grouped by verse. The file is built from the book text by a script, and every verse is checked against the Madinah Mushaf.

**Browse it before you download:** <https://kamalyaser31.github.io/afyaa-al-wahy-json/>

## Files

| Path | Content |
| --- | --- |
| `json/afyaa-al-wahy.json` | The book data |
| `schema.json` | JSON Schema, identical in the three book repositories |
| `book/` | The book: PDF, Markdown and Word |
| `sources/` | The mushaf text and the King Fahd Complex package, including its font |
| `data/corrections.json` | Corrections and references the script applies |
| `data/quote-review.json` | Quran quotes that do not match the mushaf letter for letter |
| `index.html`, `site/` | The browsing page; `app.js` and `style.css` are identical in the three repositories |
| `scripts/` | `build.py` builds the data, `check.py` checks it |
| `longest verses.md` | Table of the longest records, also built by the script |

## Record

```json
{
  "id": 3,
  "reference": "1:5",
  "ayahs": [
    {
      "ayah_key": "1:5",
      "surah_number": 1,
      "ayah_number": 5,
      "text": "إِيَّاكَ نَعۡبُدُ وَإِيَّاكَ نَسۡتَعِينُ",
      "is_complete": true
    }
  ],
  "word_meanings": [],
  "reflections": [
    "…"
  ],
  "pages": [
    8
  ]
}
```

- `reference`: `"2:255"`, a range `"75:22-23"`, separate verses `"12:18;12:83"`, or `null`.
- `is_complete`: `false` when the book quotes only part of the verse. `text` is then that part.
- `word_meanings`: always empty here. It is kept so the three repositories share one schema.
- `pages`: printed page numbers. They equal the PDF page numbers.
- `id`: a serial number inside this file only. Use `ayah_key` to link with other data.
- A reflection the book gives on several verses appears under each of them, so the 1,481 count includes these repeats.

## Quran text

Hafs from Asim, Kufi verse numbering: King Fahd Complex text, version 3.0, obtained from [quran-text](https://github.com/quran-ws/quran-text). The version and SHA-256 fingerprints are in the `quran_text` object of the JSON. Display it with the font in `sources/UthmanicHafs-v-3.0.zip`; some marks may look wrong in other fonts.

### Comparing with another text

A letter-by-letter comparison with a Tanzil text reports differences that are only encoding. This text writes the tanween as `U+08F0`–`U+08F2` where Tanzil often has `U+064B`–`U+064D`, and the sukun as `U+06E1` where Tanzil has `U+0652`. Other marks, and some letters and spaces, differ too. Before comparing, remove the marks, the tatweel, the separate hamza and the spaces, and unify the forms of alef, yeh and waw. Tested against the Tanzil text from alquran.cloud, this leaves 18 of 899 verses: 17 where that text puts the basmala inside the first verse, and 12:39, where it writes one more letter.

## Build and check

```bash
pip install jsonschema
python scripts/build.py
python scripts/check.py
```

Do not edit the JSON by hand: correct the book text or `data/corrections.json`, then rebuild. The check fails if the JSON differs from the build output, if a verse differs from the mushaf, or if a letter of the book is missing or added.

## Changed from the old format

`أفياء الوحي.json` was replaced by `json/afyaa-al-wahy.json`, with new field names and serial numbers. The old file remains in the Git history.

## Developer

**Kamal Yaser**

- Email: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)

---

# أفياء الوحي — تدبرات الكتاب في ملف JSON

تدبرات كتاب **أفياء الوحي** لعبدالله بلقاسم البكري: 1481 تدبرًا في 899 سجلًا، مجمّعة بحسب الآية. يبني السكربت الملف من نص الكتاب، وتُفحص كل آية على نص مصحف المدينة.

**تصفح البيانات قبل تنزيلها:** <https://kamalyaser31.github.io/afyaa-al-wahy-json/>

## الملفات

| المسار | المحتوى |
| --- | --- |
| `json/afyaa-al-wahy.json` | بيانات الكتاب |
| `schema.json` | مخطط JSON Schema، وهو واحد في مستودعات الكتب الثلاثة |
| `book/` | الكتاب: PDF وMarkdown وWord |
| `sources/` | نص المصحف وحزمة مجمع الملك فهد، وفيها الخط |
| `data/corrections.json` | التصحيحات والمراجع التي يطبقها السكربت |
| `data/quote-review.json` | اقتباسات قرآنية لا تطابق المصحف حرفيًّا |
| `index.html` و`site/` | صفحة التصفح، وملفا `app.js` و`style.css` واحد في المستودعات الثلاثة |
| `scripts/` | `build.py` للبناء، و`check.py` للفحص |
| `longest verses.md` | جدول بأطول السجلات، يبنيه السكربت أيضًا |

## شكل السجل

```json
{
  "id": 3,
  "reference": "1:5",
  "ayahs": [
    {
      "ayah_key": "1:5",
      "surah_number": 1,
      "ayah_number": 5,
      "text": "إِيَّاكَ نَعۡبُدُ وَإِيَّاكَ نَسۡتَعِينُ",
      "is_complete": true
    }
  ],
  "word_meanings": [],
  "reflections": [
    "…"
  ],
  "pages": [
    8
  ]
}
```

- **`reference`**: آية `"2:255"`، أو مدى `"75:22-23"`، أو آيات متفرقة `"12:18;12:83"`، أو `null`.
- **`is_complete`**: تكون `false` إذا اقتبس الكتاب جزءًا من الآية، ويكون `text` هو هذا الجزء.
- **`word_meanings`**: فارغة دائمًا هنا، وبقيت لتوحيد المخطط بين المستودعات الثلاثة.
- **`pages`**: أرقام الصفحات المطبوعة. وهي نفسها أرقام صفحات ملف PDF.
- **`id`**: رقم تسلسلي داخل هذا الملف فقط. استخدم `ayah_key` للربط ببيانات أخرى.
- **التدبر المشترك بين آيات** يظهر تحت كل آية منها، والعدد 1481 يشمل هذا التكرار.

## نص القرآن

رواية حفص عن عاصم، بالعدّ الكوفي: نص مجمع الملك فهد، الإصدار 3.0، عن طريق [quran-text](https://github.com/quran-ws/quran-text). والإصدار وبصمات SHA-256 في `quran_text` داخل ملف JSON. ويُعرض النص بالخط المرفق في `sources/UthmanicHafs-v-3.0.zip`، فقد لا تظهر بعض علاماته صحيحة في الخطوط الأخرى.

### المقارنة بنص آخر

من قارن هذا النص بنص تنزيل حرفًا بحرف وجد فروقًا سببها الترميز وحده. فالتنوين هنا `U+08F0` إلى `U+08F2`، وكثيرًا ما يكون في تنزيل `U+064B` إلى `U+064D`، والسكون هنا `U+06E1` وهناك `U+0652`. وتختلف كذلك علامات أخرى وبعض الحروف والمسافات. فقبل المقارنة احذف العلامات والتطويل والهمزة المفردة والمسافات، ووحّد صور الألف والياء والواو. وقد جُرّب ذلك على نص تنزيل من alquran.cloud، فبقيت 18 آية من 899: 17 آية أُدرجت فيها البسملة أول السورة، والآية 12:39 وفيها هناك حرف زائد.

## البناء والفحص

```bash
pip install jsonschema
python scripts/build.py
python scripts/check.py
```

لا يُعدَّل JSON باليد: يُصحَّح نص الكتاب أو `data/corrections.json`، ثم يُعاد البناء. ويفشل الفحص إذا اختلف JSON عن ناتج البناء، أو اختلفت آية عن المصحف، أو زاد حرف من الكتاب أو نقص.

## ما تغيّر عن الشكل القديم

حلّ `json/afyaa-al-wahy.json` محل `أفياء الوحي.json`، بأسماء حقول وأرقام تسلسلية جديدة. والملف القديم باقٍ في تاريخ Git.

## المطور

**كمال ياسر**

- البريد الإلكتروني: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)
