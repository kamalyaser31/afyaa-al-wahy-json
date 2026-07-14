import json
import re
import unicodedata
from hashlib import sha256
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE_MARKER = re.compile(r"^--- Page (\d+) ---$")
QURAN_BLOCK = re.compile(r"﴿(.*?)﴾", re.DOTALL)
LEADING_SEPARATOR = re.compile(r"^[\s،,.;؛:…ـ.\-–—]*")
ARABIC_MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
NON_ARABIC = re.compile(r"[^\u0621-\u063a\u0641-\u064a]+")


def load_json(relative_path: str):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8-sig"))


def normalized_arabic(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = ARABIC_MARKS.sub("", text).replace("ـ", "")
    return NON_ARABIC.sub("", text.translate(str.maketrans("ٱأإآىؤئ", "اااااوي")))


def book_paragraphs(book_text: str) -> list[dict[str, object]]:
    paragraphs = []
    page = None
    paragraph_lines = []
    start_line = None
    for line_number, line in enumerate(book_text.splitlines(), start=1):
        marker = PAGE_MARKER.fullmatch(line.strip())
        if marker:
            append_paragraph(paragraphs, page, start_line, paragraph_lines)
            page, paragraph_lines, start_line = int(marker.group(1)), [], None
        elif line.strip():
            start_line = start_line or line_number
            paragraph_lines.append(line)
        else:
            append_paragraph(paragraphs, page, start_line, paragraph_lines)
            paragraph_lines, start_line = [], None
    append_paragraph(paragraphs, page, start_line, paragraph_lines)
    return paragraphs


def append_paragraph(
    paragraphs: list[dict[str, object]],
    page: int | None,
    start_line: int | None,
    lines: list[str],
) -> None:
    if lines:
        paragraphs.append(
            {"page": page, "line": start_line, "text": "\n".join(lines).strip()}
        )


def reflection_after_leading_quotes(paragraph: str) -> str:
    cursor = 0
    while match := QURAN_BLOCK.match(paragraph, cursor):
        cursor = match.end()
        separator = LEADING_SEPARATOR.match(paragraph[cursor:]).group()
        next_cursor = cursor + len(separator)
        if not paragraph.startswith("﴿", next_cursor):
            break
        cursor = next_cursor
    return paragraph[cursor:].strip()


def source_reflections(paragraphs: list[dict[str, object]]) -> list[dict[str, object]]:
    reflections = []
    last_verse_page = max(
        paragraph["page"]
        for paragraph in paragraphs
        if paragraph["text"].startswith("﴿")
    )
    for paragraph in paragraphs:
        text = paragraph["text"]
        is_heading = re.fullmatch(
            r"(?:#{1,3} )?تغريدات (?:سورة .+|جزء (?:تبارك|عم))", text
        )
        if is_heading:
            continue
        if text.startswith("﴿"):
            reflections.append(
                {**paragraph, "reflection": reflection_after_leading_quotes(text)}
            )
        elif "﴿" in text and paragraph["page"] <= last_verse_page:
            reflections.append({**paragraph, "reflection": text})
        elif (
            reflections
            and paragraph["page"] <= last_verse_page
            and not text.startswith("#")
        ):
            separator = "\n\n" if reflections[-1]["reflection"] else ""
            reflections[-1]["reflection"] += separator + text
    return reflections


def apply_reflection_splits(
    reflections: list[dict[str, object]], splits: list[dict[str, object]]
) -> list[dict[str, object]]:
    splits_by_page = {split["page"]: split for split in splits}
    corrected_reflections = []
    for reflection in reflections:
        split = splits_by_page.get(reflection["page"])
        if split and reflection["reflection"] == split["combined"]:
            corrected_reflections.extend(
                {**reflection, "reflection": part} for part in split["parts"]
            )
        else:
            corrected_reflections.append(reflection)
    return corrected_reflections


def expected_assignments(
    sources: list[dict[str, object]], matches: list[dict[str, object]]
) -> tuple[Counter, list[dict[str, object]]]:
    expected = Counter()
    line_audit = []
    for source, match in zip(sources, matches, strict=True):
        verse_keys = list(dict.fromkeys(match["verse_key"].split(",")))
        page_matches = source["page"] == match["page"]
        for verse_key in verse_keys:
            expected[(verse_key, source["reflection"])] += 1
        line_audit.append(
            {
                "source": match["source"],
                "page": source["page"],
                "line": source["line"],
                "references": verse_keys,
                "reflection_characters": len(source["reflection"]),
                "reflection_sha256": sha256(
                    source["reflection"].encode("utf-8")
                ).hexdigest(),
                "page_matches_report": page_matches,
            }
        )
    return expected, line_audit


def json_assignments(entries: list[dict]) -> Counter:
    return Counter(
        (entry["reference"], reflection)
        for entry in entries
        for reflection in entry["reflections"]
    )


def reflection_shell(text: str) -> str:
    return QURAN_BLOCK.sub("﴿#﴾", text)


def transformed_reflection_errors(
    imlaei_entries: list[dict], uthmani_entries: list[dict]
) -> list[str]:
    errors = []
    uthmani_by_reference = {entry["reference"]: entry for entry in uthmani_entries}
    for imlaei_entry in imlaei_entries:
        uthmani_entry = uthmani_by_reference[imlaei_entry["reference"]]
        reflection_pairs = zip(
            imlaei_entry["reflections"], uthmani_entry["reflections"], strict=True
        )
        for index, (imlaei_reflection, uthmani_reflection) in enumerate(
            reflection_pairs, start=1
        ):
            if reflection_shell(imlaei_reflection) != reflection_shell(
                uthmani_reflection
            ):
                errors.append(f"{imlaei_entry['reference']}:{index}")
    return errors


def inline_quran_errors(
    entries: list[dict], uthmani_verses: dict[str, str]
) -> list[str]:
    normalized_verses = [normalized_arabic(verse) for verse in uthmani_verses.values()]
    errors = []
    for entry in entries:
        for index, reflection in enumerate(entry["reflections"], start=1):
            for block in QURAN_BLOCK.findall(reflection):
                for segment in re.split(r"\s*[۝*]\s*", block):
                    quote = normalized_arabic(segment)
                    if not any(quote in verse for verse in normalized_verses):
                        errors.append(f"{entry['reference']}:{index}")
    return errors


def structural_errors(
    entries: list[dict], uthmani_verses: dict[str, str]
) -> dict[str, object]:
    references = [entry["reference"] for entry in entries]
    identifiers = [entry["id"] for entry in entries]
    return {
        "duplicate_references": [
            key for key, count in Counter(references).items() if count > 1
        ],
        "invalid_references": [
            key for key in references if not re.fullmatch(r"\d+:\d+", key)
        ],
        "invalid_ids": [
            identifier
            for identifier in identifiers
            if not isinstance(identifier, int) or identifier <= 0
        ],
        "duplicate_ids": [
            identifier
            for identifier, count in Counter(identifiers).items()
            if count > 1
        ],
        "invalid_reflection_arrays": [
            entry["reference"]
            for entry in entries
            if not isinstance(entry.get("reflections"), list)
            or not entry["reflections"]
            or any(not isinstance(text, str) for text in entry["reflections"])
        ],
        "empty_reflections": [
            f"{entry['reference']}:{index}"
            for entry in entries
            for index, text in enumerate(entry["reflections"], start=1)
            if not text
        ],
        "verse_text_mismatches": [
            entry["reference"]
            for entry in entries
            if entry["verse"] != uthmani_verses[entry["reference"]]
        ],
    }


def build_audit_report() -> tuple[dict[str, object], list[dict[str, object]]]:
    book_text = (ROOT / "book/أفياء الوحي.md").read_text(encoding="utf-8-sig")
    sources = source_reflections(book_paragraphs(book_text))
    corrections = load_json("data/verse_corrections.json")
    sources = apply_reflection_splits(sources, corrections["reflection_splits"])
    match_report = load_json("output/verification.imlaei.json")
    imlaei_entries = load_json("output/أفياء الوحي.imlaei.json")
    uthmani_entries = load_json("output/أفياء الوحي.json")
    uthmani_payload = load_json("data/quran_uthmani.json")
    uthmani_verses = {
        verse["verse_key"]: verse["text_uthmani"] for verse in uthmani_payload["verses"]
    }
    expected, line_audit = expected_assignments(sources, match_report["matches"])
    actual = json_assignments(imlaei_entries)
    mark_verified_lines(line_audit, sources, expected, actual)
    structure = structural_errors(uthmani_entries, uthmani_verses)
    report = audit_summary(sources, match_report, expected, actual, structure)
    report["non_quran_text_changes"] = transformed_reflection_errors(
        imlaei_entries, uthmani_entries
    )
    report["invalid_inline_uthmani"] = inline_quran_errors(
        uthmani_entries, uthmani_verses
    )
    report["audit_passed"] = audit_passed(report)
    return report, line_audit


def mark_verified_lines(line_audit, sources, expected, actual) -> None:
    for audit_row, source in zip(line_audit, sources, strict=True):
        present = all(
            actual[(reference, source["reflection"])]
            >= expected[(reference, source["reflection"])]
            for reference in audit_row["references"]
        )
        audit_row["status"] = (
            "verified" if present and audit_row["page_matches_report"] else "failed"
        )


def audit_summary(
    sources, match_report, expected, actual, structure
) -> dict[str, object]:
    missing = expected - actual
    added = actual - expected
    return {
        "source_reflections": len(sources),
        "match_records": len(match_report["matches"]),
        "expected_assignments": expected.total(),
        "json_assignments": actual.total(),
        "missing_assignments": counter_rows(missing),
        "added_assignments": counter_rows(added),
        **structure,
    }


def counter_rows(differences: Counter) -> list[dict[str, object]]:
    return [
        {"reference": reference, "reflection": reflection, "count": count}
        for (reference, reflection), count in differences.items()
    ]


def audit_passed(report: dict[str, object]) -> bool:
    required_counts_match = report["source_reflections"] == report["match_records"]
    assignment_counts_match = (
        report["expected_assignments"] == report["json_assignments"]
    )
    error_fields = [
        key for key, value in report.items() if isinstance(value, list) and value
    ]
    return required_counts_match and assignment_counts_match and not error_fields


def main() -> None:
    report, line_audit = build_audit_report()
    (ROOT / "output/audit.line_by_line.json").write_text(
        json.dumps(line_audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / "output/audit.summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if not report["audit_passed"]:
        raise SystemExit(
            "Independent line-by-line audit failed; inspect output/audit.summary.json"
        )
    print(
        f"Audited {report['source_reflections']} source reflections and "
        f"{report['json_assignments']} assignments"
    )


if __name__ == "__main__":
    main()
