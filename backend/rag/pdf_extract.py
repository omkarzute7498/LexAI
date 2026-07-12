"""
Extracts text from the official legal PDFs (BNS, BNSS, BSA) and tags each
page with the section/chapter it belongs to, using pattern matching on the
numbering conventions used in these Gazette-published Acts.

This module NEVER invents legal text — it only extracts what is present in
the source PDFs placed in backend/knowledge_base/source_pdfs/.
"""
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import SOURCE_PDFS_DIR, ACT_FILENAME_MAP, KNOWN_ACTS

# Matches a new numbered section at the start of a line, e.g. "12." or "12. (1)"
SECTION_START_RE = re.compile(r"^\s*(\d{1,3})\.\s*(?:\(\d+\))?\s*[A-Z(\"]")
# Matches "CHAPTER IV" / "CHAPTER  IV" headings
CHAPTER_RE = re.compile(r"^\s*CHAPTER\s+([IVXLCDM]+)\b", re.IGNORECASE)
# Matches "PART II" headings
PART_RE = re.compile(r"^\s*PART\s+([IVXLCDM]+)\b", re.IGNORECASE)

# Gazette boilerplate lines to strip out (headers/footers repeated per page)
NOISE_PATTERNS = [
    re.compile(r"^\s*THE GAZETTE OF INDIA", re.IGNORECASE),
    re.compile(r"^\s*Sec\.\s*\d+\]", re.IGNORECASE),
    re.compile(r"^\s*\[Part\s+II", re.IGNORECASE),
    re.compile(r"^\s*_{5,}\s*$"),
    re.compile(r"^\s*—{2,}\s*$"),
    re.compile(r"^\s*xxx", re.IGNORECASE),
    re.compile(r"^\s*REGISTERED NO", re.IGNORECASE),
    re.compile(r"^\s*रजिस्ट्री", re.IGNORECASE),
    re.compile(r"^\s*असाधारण"),
    re.compile(r"^\s*vlk"),
]


@dataclass
class ExtractedUnit:
    """One logical unit of extracted text — usually one statutory section."""
    act_code: str
    act_name: str
    part: str = ""
    chapter: str = ""
    section_number: str = ""
    section_title: str = ""
    page_number: int = 0
    text: str = ""


def _is_noise(line: str) -> bool:
    if not line.strip():
        return False
    return any(p.search(line) for p in NOISE_PATTERNS)


def _clean_line(line: str) -> str:
    # Collapse repeated whitespace introduced by PDF column artifacts
    return re.sub(r"\s+", " ", line).strip()


def extract_act(pdf_path: Path, act_code: str) -> list[ExtractedUnit]:
    """
    Walk every page of one Act's PDF, split it into per-section units using
    the numbering pattern of Indian Gazette-published Acts, and return a
    flat list of ExtractedUnit objects (one per detected section, or one
    per page if no section boundary is found on it).
    """
    act_name = KNOWN_ACTS[act_code]
    units: list[ExtractedUnit] = []

    current_part = ""
    current_chapter = ""
    current_section = None  # ExtractedUnit being accumulated

    with pdfplumber.open(pdf_path) as pdf:
        for page_index, page in enumerate(pdf.pages, start=1):
            # x_tolerance=1 prevents pdfplumber from merging adjacent words
            # without a space, which this Gazette PDF's font spacing triggers
            # at the default tolerance.
            raw_text = page.extract_text(x_tolerance=1) or ""
            lines = raw_text.split("\n")

            for line in lines:
                if _is_noise(line):
                    continue
                clean = _clean_line(line)
                if not clean:
                    continue

                part_match = PART_RE.match(clean)
                if part_match:
                    current_part = f"Part {part_match.group(1)}"
                    continue

                chapter_match = CHAPTER_RE.match(clean)
                if chapter_match:
                    current_chapter = f"Chapter {chapter_match.group(1)}"
                    continue

                section_match = SECTION_START_RE.match(clean)
                if section_match:
                    # Flush the previous section unit before starting a new one
                    if current_section is not None and current_section.text.strip():
                        units.append(current_section)
                    current_section = ExtractedUnit(
                        act_code=act_code,
                        act_name=act_name,
                        part=current_part,
                        chapter=current_chapter,
                        section_number=section_match.group(1),
                        page_number=page_index,
                        text=clean,
                    )
                    continue

                # Continuation of the current section's text
                if current_section is not None:
                    current_section.text += " " + clean
                else:
                    # Preliminary text before section 1 (title, preamble) —
                    # keep as its own unit so nothing is silently dropped.
                    units.append(ExtractedUnit(
                        act_code=act_code,
                        act_name=act_name,
                        part=current_part,
                        chapter=current_chapter,
                        section_number="Preamble",
                        page_number=page_index,
                        text=clean,
                    ))

    if current_section is not None and current_section.text.strip():
        units.append(current_section)

    return units


def extract_all_acts() -> list[ExtractedUnit]:
    """Extract every known Act found in SOURCE_PDFS_DIR."""
    all_units: list[ExtractedUnit] = []
    for filename, act_code in ACT_FILENAME_MAP.items():
        pdf_path = SOURCE_PDFS_DIR / filename
        if not pdf_path.exists():
            continue
        all_units.extend(extract_act(pdf_path, act_code))
    return all_units


if __name__ == "__main__":
    units = extract_all_acts()
    print(f"Extracted {len(units)} section-units across all Acts.")
    for u in units[:5]:
        print(f"[{u.act_code}] Sec {u.section_number} (p.{u.page_number}): {u.text[:120]}...")
