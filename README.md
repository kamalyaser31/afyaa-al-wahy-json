# Afyaa Al-Wahy — Book Processing and JSON Conversion

A project for extracting and organizing reflections from the Arabic book **Afyaa Al-Wahy** (أفياء الوحي) into structured JSON. It matches Quran quotations to verified verse references, groups all reflections associated with the same verse, and converts Quran text to Uthmani script while preserving the author's prose.

## Project Structure

```text
book/
  أفياء الوحي.pdf
  أفياء الوحي.md
  أفياء الوحي.docx

data/
  أفياء الوحي.json
  أفياء الوحي.imlaei.json
  quran_imlaei.json
  quran_uthmani.json

reports/
  FINAL_REPORT.md
  MANUAL_BOOK_JSON_AUDIT.md
  QURAN_ORDER_TRANSITIONS_REPORT.md
  longest verses.md

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
  audit_book_json.py
```

## Data Files

- `data/أفياء الوحي.json`: The final book data with Quran verses in Uthmani script.
- `data/أفياء الوحي.imlaei.json`: The intermediate Imlaei-script version used during matching and verification.
- `data/quran_imlaei.json`: A complete Imlaei Quran dataset used to match quotations and identify references.
- `data/quran_uthmani.json`: A complete Uthmani Quran dataset used for verified text replacement.
- `data/verse_corrections.json`: Reviewed reference, reflection-split, ordering, and stable-ID corrections required for reproducible builds.

Each record in the final JSON has this structure:

```json
{
  "id": 1,
  "verse": "Quran verse in Uthmani script",
  "reflections": [
    "First reflection associated with the verse",
    "Another reflection associated with the same verse"
  ],
  "reference": "1:1"
}
```

The `reference` value uses the `surah:ayah` format. A verse appears only once at the top level; all reflections associated with it are stored in order inside the `reflections` array.

## Reports

- `reports/FINAL_REPORT.md`: Consolidated description of the conversion process and its final verification results.
- `reports/MANUAL_BOOK_JSON_AUDIT.md`: Notes and results from the manual audit of exceptional cases.
- `reports/QURAN_ORDER_TRANSITIONS_REPORT.md`: Analysis of verse-order transitions in the generated data.
- `reports/longest verses.md`: A table of the longest verses found in the processed book data.

## Scripts

- `convert_book_to_json.py`: Parses the OCR Markdown, matches Quran quotations, groups reflections by verse reference, and produces verification data.
- `convert_quran_to_uthmani.py`: Replaces main verses and Quran quotations inside reflections with verified Uthmani text.
- `audit_book_json.py`: Independently compares the source text, intermediate JSON, and final JSON to detect missing, added, or altered content.

The scripts require Python 3.10 or later and use only the Python standard library.

To view the command-line arguments for the conversion scripts:

```powershell
python scripts/convert_book_to_json.py --help
python scripts/convert_quran_to_uthmani.py --help
```

The independent audit is designed for a full rebuild workspace containing the generated intermediate files under `output/`. When those files are available, run:

```powershell
python scripts/audit_book_json.py
```

The audit exits with an error if it detects missing reflections, unexpected additions, invalid or duplicate identifiers, invalid reflection arrays, changes to non-Quran prose, or Quran text that does not match the Uthmani dataset.

Run `python run_tests.py` to rebuild both book files in a temporary directory and verify that they match the canonical files byte for byte.

## Developer

**Kamal Yaser**

- Email: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [@kamalyaser31](https://t.me/kamalyaser31)

---

# أفياء الوحي — معالجة الكتاب وتحويله إلى JSON

مشروع لاستخراج تدبرات كتاب **أفياء الوحي** وتنظيمها في ملف JSON منسق. يطابق المشروع الاقتباسات القرآنية بمراجع الآيات الموثقة، ويجمع جميع التدبرات المرتبطة بالآية نفسها، ويحوّل النصوص القرآنية إلى الرسم العثماني مع الحفاظ على كلام المؤلف دون تغيير.

## هيكل المشروع

```text
book/
  أفياء الوحي.pdf
  أفياء الوحي.md
  أفياء الوحي.docx

data/
  أفياء الوحي.json
  أفياء الوحي.imlaei.json
  quran_imlaei.json
  quran_uthmani.json

reports/
  FINAL_REPORT.md
  MANUAL_BOOK_JSON_AUDIT.md
  QURAN_ORDER_TRANSITIONS_REPORT.md
  longest verses.md

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
  audit_book_json.py
```

## ملفات البيانات

- `data/أفياء الوحي.json`: بيانات الكتاب النهائية، وفيها النصوص القرآنية بالرسم العثماني.
- `data/أفياء الوحي.imlaei.json`: النسخة الوسيطة بالرسم الإملائي، والمستخدمة أثناء المطابقة والتحقق.
- `data/quran_imlaei.json`: قاعدة كاملة للنص القرآني الإملائي، تُستخدم لمطابقة الاقتباسات وتحديد مراجعها.
- `data/quran_uthmani.json`: قاعدة كاملة للنص القرآني العثماني، تُستخدم للاستبدال الموثق.
- `data/verse_corrections.json`: التصحيحات المراجعة للمراجع وفصل التدبرات وترتيبها وحفظ المعرّفات، وهي لازمة لإعادة بناء مطابقة.

يتبع كل سجل في ملف JSON النهائي البنية الآتية:

```json
{
  "id": 1,
  "verse": "نص الآية بالرسم العثماني",
  "reflections": [
    "التدبر الأول المرتبط بالآية",
    "تدبر آخر مرتبط بالآية نفسها"
  ],
  "reference": "1:1"
}
```

يُكتب حقل `reference` بصيغة `السورة:الآية`. لا تظهر الآية الواحدة إلا مرة واحدة في المستوى الأعلى، وتُحفظ تدبراتها مرتبة داخل مصفوفة `reflections`.

## التقارير

- `reports/FINAL_REPORT.md`: وصف موحّد لعملية التحويل ونتائج التحقق النهائية.
- `reports/MANUAL_BOOK_JSON_AUDIT.md`: ملاحظات ونتائج المراجعة اليدوية للحالات الاستثنائية.
- `reports/QURAN_ORDER_TRANSITIONS_REPORT.md`: تحليل انتقالات ترتيب الآيات في البيانات الناتجة.
- `reports/longest verses.md`: جدول بأطول الآيات الموجودة في بيانات الكتاب المعالجة.

## السكربتات

- `convert_book_to_json.py`: يحلل ملف Markdown الناتج من OCR، ويطابق الاقتباسات القرآنية، ويجمع التدبرات بحسب مرجع الآية، وينشئ بيانات التحقق.
- `convert_quran_to_uthmani.py`: يستبدل الآيات الرئيسية والاقتباسات القرآنية داخل التدبرات بالنص العثماني الموثق.
- `audit_book_json.py`: يقارن بصورة مستقلة بين النص المصدر وملف JSON الوسيط والملف النهائي لاكتشاف أي محتوى ناقص أو زائد أو متغير.

تتطلب السكربتات Python 3.10 أو أحدث، ولا تعتمد إلا على مكتبات Python القياسية.

لعرض معاملات سطر الأوامر الخاصة بسكربتي التحويل:

```powershell
python scripts/convert_book_to_json.py --help
python scripts/convert_quran_to_uthmani.py --help
```

صُمم سكربت التدقيق المستقل للعمل داخل بيئة إعادة بناء كاملة تحتوي على الملفات الوسيطة المولدة داخل `output/`. عند توفر هذه الملفات شغّله بالأمر:

```powershell
python scripts/audit_book_json.py
```

يشغّل الأمر `python run_tests.py` إعادة بناء كاملة داخل مجلد مؤقت، ثم يتحقق من مطابقة الملفين المرجعيين بايتًا بايتًا.

يتوقف التدقيق بخطأ إذا اكتشف تدبرات ناقصة، أو إضافات غير متوقعة، أو مراجع غير صالحة، أو معرّفات غير متسلسلة، أو تدبرات فارغة، أو تغييرات في كلام المؤلف، أو نصوصًا قرآنية لا تطابق قاعدة الرسم العثماني.

## المطور

**كمال ياسر**

- البريد الإلكتروني: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [@kamalyaser31](https://t.me/kamalyaser31)
