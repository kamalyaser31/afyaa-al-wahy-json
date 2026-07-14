import argparse
import difflib
import json
import re
import unicodedata
from collections import OrderedDict
from pathlib import Path

PAGE_MARKER = re.compile(r"^--- Page (\d+) ---$")
QURAN_BLOCK = re.compile(r"﴿(.*?)﴾", re.DOTALL)
LEADING_SEPARATOR = re.compile(r"^[\s،,.;؛:…ـ.\-–—]*")
SEGMENT_SEPARATOR = re.compile(r"\s*[۝*]\s*")
ARABIC_MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
NON_ARABIC = re.compile(r"[^\u0621-\u063a\u0641-\u064a]+")
LONGEST_VERSE_LIMIT = 20
SURAH_NAMES = [
    "الفاتحة",
    "البقرة",
    "آل عمران",
    "النساء",
    "المائدة",
    "الأنعام",
    "الأعراف",
    "الأنفال",
    "التوبة",
    "يونس",
    "هود",
    "يوسف",
    "الرعد",
    "إبراهيم",
    "الحجر",
    "النحل",
    "الإسراء",
    "الكهف",
    "مريم",
    "طه",
    "الأنبياء",
    "الحج",
    "المؤمنون",
    "النور",
    "الفرقان",
    "الشعراء",
    "النمل",
    "القصص",
    "العنكبوت",
    "الروم",
    "لقمان",
    "السجدة",
    "الأحزاب",
    "سبأ",
    "فاطر",
    "يس",
    "الصافات",
    "ص",
    "الزمر",
    "غافر",
    "فصلت",
    "الشورى",
    "الزخرف",
    "الدخان",
    "الجاثية",
    "الأحقاف",
    "محمد",
    "الفتح",
    "الحجرات",
    "ق",
    "الذاريات",
    "الطور",
    "النجم",
    "القمر",
    "الرحمن",
    "الواقعة",
    "الحديد",
    "المجادلة",
    "الحشر",
    "الممتحنة",
    "الصف",
    "الجمعة",
    "المنافقون",
    "التغابن",
    "الطلاق",
    "التحريم",
    "الملك",
    "القلم",
    "الحاقة",
    "المعارج",
    "نوح",
    "الجن",
    "المزمل",
    "المدثر",
    "القيامة",
    "الإنسان",
    "المرسلات",
    "النبأ",
    "النازعات",
    "عبس",
    "التكوير",
    "الانفطار",
    "المطففين",
    "الانشقاق",
    "البروج",
    "الطارق",
    "الأعلى",
    "الغاشية",
    "الفجر",
    "البلد",
    "الشمس",
    "الليل",
    "الضحى",
    "الشرح",
    "التين",
    "العلق",
    "القدر",
    "البينة",
    "الزلزلة",
    "العاديات",
    "القارعة",
    "التكاثر",
    "العصر",
    "الهمزة",
    "الفيل",
    "قريش",
    "الماعون",
    "الكوثر",
    "الكافرون",
    "النصر",
    "المسد",
    "الإخلاص",
    "الفلق",
    "الناس",
]
SURAH_BY_NAME = {name: number for number, name in enumerate(SURAH_NAMES, start=1)}
SURAH_HEADING = re.compile(r"^(?:#{1,3} )?تغريدات سورة (.+)$")
JUZ_HEADING = re.compile(r"^(?:#{1,3} )?تغريدات جزء (?:تبارك|عم)$")


def parse_pages(book_text: str) -> list[tuple[int, str]]:
    pages = []
    page_number = None
    page_lines = []
    for line in book_text.splitlines():
        marker = PAGE_MARKER.fullmatch(line.strip())
        if marker:
            if page_number is not None:
                pages.append((page_number, "\n".join(page_lines).strip()))
            page_number = int(marker.group(1))
            page_lines = []
        elif page_number is not None:
            page_lines.append(line)
    if page_number is not None:
        pages.append((page_number, "\n".join(page_lines).strip()))
    return pages


def load_corrections(corrections_path: Path) -> dict[str, object]:
    corrections = json.loads(corrections_path.read_text(encoding="utf-8-sig"))
    corrections["verse_references"] = {
        normalized_arabic(entry["original"]): entry["references"]
        for entry in corrections["verse_references"]
    }
    return corrections


def source_reflections(
    pages: list[tuple[int, str]], corrections: dict[str, list[str]]
) -> list[dict[str, object]]:
    reflections = []
    current_chapter = None
    last_verse_page = max(page for page, text in pages if "﴿" in text)
    for page_number, page_text in pages:
        for paragraph in re.split(r"(?:\r?\n){2,}", page_text):
            paragraph = paragraph.strip()
            heading = SURAH_HEADING.fullmatch(paragraph)
            if heading and heading.group(1) in SURAH_BY_NAME:
                current_chapter = SURAH_BY_NAME[heading.group(1)]
                continue
            if JUZ_HEADING.fullmatch(paragraph):
                current_chapter = None
                continue
            if paragraph.startswith("﴿"):
                verse, reflection = leading_verse(paragraph)
                reflections.append(
                    {
                        "page": page_number,
                        "verse": verse,
                        "reflection": reflection,
                        "forced_references": corrections.get(
                            normalized_arabic(verse), []
                        ),
                        "chapter": current_chapter,
                    }
                )
            elif "﴿" in paragraph and page_number <= last_verse_page:
                verse = embedded_verse(paragraph)
                reflections.append(
                    {
                        "page": page_number,
                        "verse": verse,
                        "reflection": paragraph,
                        "forced_references": corrections.get(
                            normalized_arabic(verse), []
                        ),
                        "chapter": current_chapter,
                    }
                )
            elif (
                reflections
                and page_number <= last_verse_page
                and paragraph
                and not paragraph.startswith("#")
            ):
                separator = "\n\n" if reflections[-1]["reflection"] else ""
                reflections[-1]["reflection"] += separator + paragraph
    return reflections


def apply_reflection_splits(
    reflections: list[dict[str, object]], splits: list[dict[str, object]]
) -> list[dict[str, object]]:
    splits_by_page = {split["page"]: split for split in splits}
    pending_pages = set(splits_by_page)
    corrected_reflections = []
    for reflection in reflections:
        split = splits_by_page.get(reflection["page"])
        if split and reflection["reflection"] == split["combined"]:
            corrected_reflections.extend(
                {**reflection, "reflection": part} for part in split["parts"]
            )
            pending_pages.remove(reflection["page"])
        else:
            corrected_reflections.append(reflection)
    if pending_pages:
        raise ValueError(f"Unapplied reflection splits on pages: {pending_pages}")
    return corrected_reflections


def assign_stable_ids(entries: list[dict], reserved_ids: list[int]) -> None:
    available_ids = (
        identifier
        for identifier in range(1, len(entries) + len(reserved_ids) + 1)
        if identifier not in reserved_ids
    )
    for entry, identifier in zip(entries, available_ids, strict=True):
        entry["id"] = identifier


def apply_reflection_reorders(
    entries: list[dict], reorders: list[dict[str, str]]
) -> None:
    entries_by_reference = {entry["reference"]: entry for entry in entries}
    for reorder in reorders:
        reflections = entries_by_reference[reorder["reference"]]["reflections"]
        reflections.remove(reorder["move_to_end"])
        reflections.append(reorder["move_to_end"])


def leading_verse(paragraph: str) -> tuple[str, str]:
    verse_parts = []
    cursor = 0
    while match := QURAN_BLOCK.match(paragraph, cursor):
        verse_parts.append(" ".join(match.group(1).split()))
        cursor = match.end()
        separator = LEADING_SEPARATOR.match(paragraph[cursor:]).group()
        next_cursor = cursor + len(separator)
        if not paragraph.startswith("﴿", next_cursor):
            break
        cursor = next_cursor
    if not verse_parts:
        raise ValueError("Paragraph does not begin with a closed Quranic quotation")
    return " ۝ ".join(verse_parts), paragraph[cursor:].strip()


def embedded_verse(paragraph: str) -> str:
    return " ۝ ".join(
        " ".join(block.split()) for block in QURAN_BLOCK.findall(paragraph)
    )


def normalized_arabic(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = ARABIC_MARKS.sub("", text).replace("ـ", "")
    return NON_ARABIC.sub("", text.translate(str.maketrans("ٱأإآىؤئ", "اااااوي")))


def load_quran(quran_path: Path) -> list[dict[str, str]]:
    payload = json.loads(quran_path.read_text(encoding="utf-8-sig"))
    text_field = next(key for key in payload["verses"][0] if key.startswith("text_"))
    return [
        {**verse, "normalized": normalized_arabic(verse[text_field])}
        for verse in payload["verses"]
    ]


def partial_match_score(quote: str, verse: str) -> float:
    anchor_length = min(10, len(quote))
    anchor_position = verse.find(quote[:anchor_length])
    if anchor_position >= 0:
        window = verse[anchor_position : anchor_position + len(quote) + 4]
        return difflib.SequenceMatcher(None, quote, window, autojunk=False).ratio()
    match = difflib.SequenceMatcher(
        None, quote, verse, autojunk=False
    ).find_longest_match()
    return match.size / len(quote)


def best_single_reference(
    quote: str, quran: list[dict[str, str]], preferred_chapter: int | None
) -> tuple[str, float]:
    normalized_quote = normalized_arabic(quote)
    exact = [verse for verse in quran if normalized_quote in verse["normalized"]]
    if exact:
        preferred = [
            verse
            for verse in exact
            if int(verse["verse_key"].split(":")[0]) == preferred_chapter
        ]
        return (preferred or exact)[0]["verse_key"], 1.0
    anchor = normalized_quote[:10]
    candidates = [verse for verse in quran if anchor in verse["normalized"]]
    if not candidates:
        quote_length = len(normalized_quote)
        candidates = [
            verse
            for verse in quran
            if abs(len(verse["normalized"]) - quote_length)
            <= max(12, quote_length // 3)
            and verse["normalized"][:3] == normalized_quote[:3]
        ]
    if not candidates:
        candidates = quran
    scored = [
        (partial_match_score(normalized_quote, verse["normalized"]), verse)
        for verse in candidates
    ]
    score, verse = max(scored, key=lambda candidate: candidate[0])
    if score < 0.80 and len(candidates) != len(quran):
        scored = [
            (partial_match_score(normalized_quote, candidate["normalized"]), candidate)
            for candidate in quran
        ]
        score, verse = max(scored, key=lambda candidate: candidate[0])
    return verse["verse_key"], score


def best_reference(
    quoted_verse: str, quran: list[dict[str, str]], preferred_chapter: int | None
) -> tuple[list[str], float]:
    matched_segments = [
        best_single_reference(segment, quran, preferred_chapter)
        for segment in SEGMENT_SEPARATOR.split(quoted_verse)
        if normalized_arabic(segment)
    ]
    return [verse_key for verse_key, _ in matched_segments], min(
        score for _, score in matched_segments
    )


def grouped_entries(
    reflections: list[dict[str, object]], quran: list[dict[str, str]]
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    grouped = OrderedDict()
    matches = []
    quran_by_key = {verse["verse_key"]: verse for verse in quran}
    for source_index, source in enumerate(reflections, start=1):
        if source["forced_references"]:
            verse_keys, score = source["forced_references"], 1.0
        else:
            verse_keys, score = best_reference(
                source["verse"], quran, source["chapter"]
            )
        unique_keys = list(dict.fromkeys(verse_keys))
        for verse_key in unique_keys:
            if verse_key not in grouped:
                text_field = next(
                    key for key in quran_by_key[verse_key] if key.startswith("text_")
                )
                grouped[verse_key] = {
                    "verse": quran_by_key[verse_key][text_field],
                    "reflections": [],
                }
            grouped[verse_key]["reflections"].append(source["reflection"])
        matches.append(
            {
                "source": source_index,
                "page": source["page"],
                "verse_key": ",".join(verse_keys),
                "score": score,
            }
        )
    entries = []
    for entry_id, (reference, group) in enumerate(grouped.items(), start=1):
        entries.append(
            {
                "id": entry_id,
                "verse": group["verse"],
                "reflections": list(group["reflections"]),
                "reference": reference,
            }
        )
    return entries, matches


def longest_verses_markdown(
    entries: list[dict[str, object]], matches: list[dict[str, object]]
) -> str:
    pages_by_reference = {}
    for match in matches:
        for verse_key in dict.fromkeys(match["verse_key"].split(",")):
            pages_by_reference.setdefault(verse_key, set()).add(match["page"])
    ranked = sorted(
        entries, key=lambda entry: len(entry["verse"].split()), reverse=True
    )[:LONGEST_VERSE_LIMIT]
    lines = ["| Rank | Pages | Words | Opening verse |", "|---:|---:|---:|---|"]
    for rank, entry in enumerate(ranked, start=1):
        pages = ", ".join(map(str, sorted(pages_by_reference[entry["reference"]])))
        opening = " ".join(entry["verse"].split()[:12]).replace("|", "\\|")
        lines.append(
            f"| {rank} | {pages} | {len(entry['verse'].split())} | {opening} |"
        )
    return "\n".join(lines) + "\n"


def verification_report(
    pages: list[tuple[int, str]],
    reflections: list[dict[str, object]],
    entries: list[dict[str, object]],
    matches: list[dict[str, object]],
) -> dict[str, object]:
    reflection_count = sum(len(entry["reflections"]) for entry in entries)
    expected_assignments = sum(
        len(set(match["verse_key"].split(","))) for match in matches
    )
    empty_reflections = [
        f"{entry['id']}:{index}"
        for entry in entries
        for index, text in enumerate(entry["reflections"], start=1)
        if not text
    ]
    weak_matches = [match for match in matches if match["score"] < 0.80]
    expected_keys = {"id", "verse", "reflections", "reference"}
    schema_valid = all(
        set(entry) == expected_keys
        and isinstance(entry["reflections"], list)
        and entry["reflections"]
        and all(isinstance(text, str) for text in entry["reflections"])
        for entry in entries
    )
    unique_positive_ids = len({entry["id"] for entry in entries}) == len(
        entries
    ) and all(entry["id"] > 0 for entry in entries)
    return {
        "source_pages": len(pages),
        "source_reflections": len(reflections),
        "json_unique_verses": len(entries),
        "json_reflection_assignments": reflection_count,
        "expected_reflection_assignments": expected_assignments,
        "grouped_duplicate_reflections": reflection_count - len(entries),
        "manually_corrected_quotations": sum(
            bool(source["forced_references"]) for source in reflections
        ),
        "unique_positive_ids": unique_positive_ids,
        "schema_valid": schema_valid,
        "empty_reflections": empty_reflections,
        "weak_reference_matches": weak_matches,
        "all_source_reflections_included": len(matches) == len(reflections),
        "all_assignments_included": reflection_count == expected_assignments,
        "verification_passed": reflection_count == expected_assignments
        and len(matches) == len(reflections)
        and not empty_reflections
        and not weak_matches
        and unique_positive_ids
        and schema_valid,
        "matches": matches,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert the OCR Markdown book to verified JSON."
    )
    parser.add_argument("book", type=Path)
    parser.add_argument("quran", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("longest_verses", type=Path)
    parser.add_argument("corrections", type=Path)
    args = parser.parse_args()

    corrections = load_corrections(args.corrections)
    pages = parse_pages(args.book.read_text(encoding="utf-8-sig"))
    reflections = source_reflections(pages, corrections["verse_references"])
    reflections = apply_reflection_splits(reflections, corrections["reflection_splits"])
    entries, matches = grouped_entries(reflections, load_quran(args.quran))
    apply_reflection_reorders(entries, corrections["reflection_reorders"])
    assign_stable_ids(entries, corrections["reserved_ids"])
    report = verification_report(pages, reflections, entries, matches)
    args.output.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    args.report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    args.longest_verses.write_text(
        longest_verses_markdown(entries, matches), encoding="utf-8"
    )
    if not report["verification_passed"]:
        raise SystemExit(
            "Verification failed; inspect the report before using the JSON."
        )
    print(
        f"Verified {len(reflections)} reflections in {len(entries)} grouped "
        f"entries: {args.output}"
    )


if __name__ == "__main__":
    main()
