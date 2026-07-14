# Afyaa Al-Wahy — Book Reflections in JSON

A project containing the extracted and organized reflections from the Arabic book **Afyaa Al-Wahy** (أفياء الوحي) into structured JSON. It matches Quran reflections to verified verse references and groups all reflections associated with the same verse.

> [!IMPORTANT]
> The scripts included in this repository are for **reference and guidance only**. They do not reproduce the final files exactly, as the final data has been manually reviewed and corrected after the initial conversion.

## Project Structure

```text
book/
  أفياء الوحي.pdf
  أفياء الوحي.md
  أفياء الوحي.docx

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
  audit_book_json.py
  run_tests.py

longest verses.md
أفياء الوحي.json
```

## Main Files

- `أفياء الوحي.json`: The final, verified book data containing the reflections grouped by verse reference with Quran text.
- `longest verses.md`: A summary table of the longest verses and reflections processed in the book.

## Reference Scripts

The scripts in the `scripts/` directory were used during the initial processing pipeline. They are kept for archival and reference purposes and should not be relied upon to rebuild the final production JSON:
- `convert_book_to_json.py`: Initial parser for OCR markdown.
- `convert_quran_to_uthmani.py`: Script for converting Quran blocks to Uthmani script.
- `audit_book_json.py`: Quality checks used during early development.
- `run_tests.py`: Unit tests for initial verification pipeline.

## Developer

**Kamal Yaser**

- Email: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)

---

# أفياء الوحي — تدبرات الكتاب في ملف JSON

مشروع يحتوي على تدبرات كتاب **أفياء الوحي** مستخرجة ومنظمة في ملف JSON منسق. يربط المشروع التدبرات بمراجع الآيات الموثقة ويجمع كل التدبرات المرتبطة بالآية نفسها.

> [!IMPORTANT]
> السكربتات المرفقة في هذا المشروع هي **للاستدلال والدراسة فقط**، ولا تؤدي إلى إعادة إنتاج الملفات النهائية الصحيحة؛ إذ خضعت البيانات النهائية للمراجعة والتصحيح اليدوي اللاحق.

## هيكل المشروع

```text
book/
  أفياء الوحي.pdf
  أفياء الوحي.md
  أفياء الوحي.docx

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
  audit_book_json.py
  run_tests.py

longest verses.md
أفياء الوحي.json
```

## الملفات الرئيسية

- `أفياء الوحي.json`: بيانات الكتاب النهائية المعتمدة والمدققة، وتحتوي على التدبرات مرتبة ومجمعة بحسب مرجع الآية.
- `longest verses.md`: جدول يلخص أطول الآيات والتدبرات المعالجة من الكتاب.

## السكربتات الاسترشادية

السكربتات الموجودة في مجلد `scripts/` استُخدمت في مراحل المعالجة الأولية، وهي محفوظة هنا للاستدلال البرمجي بها فقط ولا يُعتمد عليها لإعادة بناء البيانات المعتمدة:
- `convert_book_to_json.py`: المحلل الأولي لملفات OCR Markdown.
- `convert_quran_to_uthmani.py`: سكربت تحويل النصوص القرآنية إلى الرسم العثماني.
- `audit_book_json.py`: سكربت فحص ومطابقة جودة البيانات في المراحل الأولى.
- `run_tests.py`: اختبارات برمجية للتحقق من سلامة البناء الأولي.

## المطور

**كمال ياسر**

- البريد الإلكتروني: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)
