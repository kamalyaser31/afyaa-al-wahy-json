"""يبني ملف JSON من نص الكتاب ونص المصحف. التشغيل: python scripts/build.py"""
import json
import re
from pathlib import Path

from quran import SEPARATOR, Quran, bones_of, dumps, pages_of, requote

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "book" / "أفياء الوحي.md"
QURAN = ROOT / "sources" / "hafs-v3.0.json"
CORRECTIONS = ROOT / "data" / "corrections.json"
OUT = ROOT / "json" / "afyaa-al-wahy.json"
REVIEW = ROOT / "data" / "quote-review.json"
LONGEST = ROOT / "longest verses.md"

FIRST_PAGE, LAST_PAGE = 8, 255  # متن التدبرات، دون المقدمة والفهرس
ABOUT = {
    "title": "أفياء الوحي",
    "subtitle": "تغريدات قرآنية",
    "author": "عبدالله بلقاسم البكري",
    "publisher": "جمعية الدعوة والإرشاد ببلسمر",
    "edition": "الطبعة الثالثة",
    "isbn": "978-603-02-0748-0",
    "pdf_page_offset": 0,
}
HEADING = re.compile(r"(?:#+ )?تغريدات (?:في )?(سورة|جزء) (.+)")
HEADINGS = re.compile(rf"^{HEADING.pattern}$", re.M)
LEAD = re.compile(r"((?:﴿[^﴾]*﴾[\s،,.;؛:…ـ.\-–—]*)+)(.*)", re.S)
SURAHS = """الفاتحة|البقرة|آل عمران|النساء|المائدة|الأنعام|الأعراف|الأنفال|التوبة|يونس|هود|يوسف|الرعد|إبراهيم|الحجر|النحل
الإسراء|الكهف|مريم|طه|الأنبياء|الحج|المؤمنون|النور|الفرقان|الشعراء|النمل|القصص|العنكبوت|الروم|لقمان|السجدة|الأحزاب|سبأ|فاطر|يس
الصافات|ص|الزمر|غافر|فصلت|الشورى|الزخرف|الدخان|الجاثية|الأحقاف|محمد|الفتح|الحجرات|ق|الذاريات|الطور|النجم|القمر|الرحمن|الواقعة
الحديد|المجادلة|الحشر|الممتحنة|الصف|الجمعة|المنافقون|التغابن|الطلاق|التحريم""".replace("\n", "|").split("|")


def body_pages(corrections):
    return range(FIRST_PAGE, LAST_PAGE + 1)


def parse(pages):
    """فقرات الكتاب: السورة، والصفحات، والآيات المقتبسة، ونص التدبر."""
    surah, items = None, []
    for page in range(FIRST_PAGE, LAST_PAGE + 1):
        for text in filter(None, (p.strip() for p in re.split(r"\n{2,}", pages[page]))):
            heading = HEADING.fullmatch(text)
            lead = LEAD.fullmatch(text)
            if heading:
                surah = SURAHS.index(heading[2]) + 1 if heading[1] == "سورة" else None
            elif lead or ("﴿" in text and items[-1]["text"]):
                quotes = re.findall("﴿([^﴾]*)﴾", lead[1] if lead else text)
                items.append({"surah": surah, "pages": [page], "quotes": quotes, "text": lead[2] if lead else text})
            else:  # بقية تدبر سابق، في الصفحة نفسها أو بعد انتقال الصفحة
                last = items[-1]
                gap = "" if not last["text"] else "\n\n" if re.search(r"[.!؟»):]$", last["text"]) else " "
                last["text"] += gap + text
                if page not in last["pages"]:
                    last["pages"].append(page)
    return items


def link(item, quran, overrides):
    """مفاتيح الآيات المقتبسة. ويُقدَّم عند التشابه ما يلي الجزء السابق، ثم ما كان في سورة الباب."""
    for quote in item["quotes"]:
        if (item["pages"][0], quote) in overrides:
            return overrides.pop((item["pages"][0], quote))
    keys = []
    for part in (s for q in item["quotes"] for s in SEPARATOR.split(q) if bones_of(s)):
        found = quran.find(part)
        if not found or found[0][0] < 0.9:
            raise ValueError(f"اقتباس لا يطابق المصحف في صفحة {item['pages'][0]}: {part}")
        top = [keys_ for score, keys_, _ in found if score > found[0][0] - 1e-9]
        after = [k for k in top if keys and quran.follows(keys[-1], k[0])]
        same = [k for k in top if int(k[0].split(":")[0]) == item["surah"]]
        near = [k for score, k, _ in found if score > 0.9 and int(k[0].split(":")[0]) == item["surah"]]
        keys += (after or same or near or top)[0]
    return list(dict.fromkeys(keys))


def build():
    quran = Quran(QURAN)
    corrections = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
    overrides = {(r["page"], r["quote"]): r["ayah_keys"] for r in corrections["references"]}
    review, records = [], {}
    for item in parse(pages_of(BOOK, corrections)):
        keys = link(item, quran, overrides)
        text = requote(item["text"], quran, keys, review, {"page": item["pages"][0], "ayah_keys": keys})
        for key in keys:
            record = records.setdefault(key, {
                "id": len(records) + 1, "reference": key, "ayahs": [quran.ayah(key)],
                "word_meanings": [], "reflections": [], "pages": []})
            if text not in record["reflections"]:  # تدبر مطبوع مرتين للآية نفسها
                record["reflections"].append(text)
            record["pages"] = sorted({*record["pages"], *item["pages"]})
    if overrides:
        raise ValueError(f"مراجع لم تُستعمل: {list(overrides)}")
    book = {"schema_version": "1.0.0", "book": ABOUT, "quran_text": quran.about(), "records": list(records.values())}
    return book, review


def longest(records, limit=20):
    size = lambda r: len(r["ayahs"][0]["text"].split())
    rows = ["| # | الآية | الكلمات | الصفحات |", "|---:|---:|---:|---:|"]
    for rank, r in enumerate(sorted(records, key=size, reverse=True)[:limit], 1):
        rows.append(f"| {rank} | {r['reference']} | {size(r)} | {'، '.join(map(str, r['pages']))} |")
    return "# أطول الآيات في الكتاب\n\n" + "\n".join(rows) + "\n"


def outputs():
    book, review = build()
    return {OUT: dumps(book), REVIEW: dumps(review), LONGEST: longest(book["records"])}


if __name__ == "__main__":
    for path, text in outputs().items():
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
    records = json.loads(OUT.read_text(encoding="utf-8"))["records"]
    print("الآيات:", len(records), "| التدبرات:", sum(len(r["reflections"]) for r in records))
