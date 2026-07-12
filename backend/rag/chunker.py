"""
Splits ExtractedUnit sections into overlapping word-window chunks suitable
for embedding + FAISS retrieval. Each chunk carries full metadata back to
its source Act/section/page so every RAG answer can be cited precisely.
"""
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import CHUNK_SIZE_WORDS, CHUNK_OVERLAP_WORDS
from rag.pdf_extract import ExtractedUnit, extract_all_acts


@dataclass
class Chunk:
    chunk_id: str
    act_code: str
    act_name: str
    part: str
    chapter: str
    section_number: str
    page_number: int
    text: str

    def to_dict(self) -> dict:
        return asdict(self)


def chunk_unit(unit: ExtractedUnit, chunk_index_offset: int = 0) -> list[Chunk]:
    """
    Split one section's text into overlapping windows of CHUNK_SIZE_WORDS
    words. Short sections (the common case — most statutory sections are
    under 220 words) become a single chunk.
    """
    words = unit.text.split()
    if not words:
        return []

    chunks: list[Chunk] = []
    step = max(CHUNK_SIZE_WORDS - CHUNK_OVERLAP_WORDS, 1)
    start = 0
    idx = chunk_index_offset
    while start < len(words):
        window = words[start:start + CHUNK_SIZE_WORDS]
        text = " ".join(window)
        chunk_id = f"{unit.act_code}_S{unit.section_number}_{idx}"
        chunks.append(Chunk(
            chunk_id=chunk_id,
            act_code=unit.act_code,
            act_name=unit.act_name,
            part=unit.part,
            chapter=unit.chapter,
            section_number=unit.section_number,
            page_number=unit.page_number,
            text=text,
        ))
        idx += 1
        if start + CHUNK_SIZE_WORDS >= len(words):
            break
        start += step

    return chunks


def build_all_chunks() -> list[Chunk]:
    """Extract every Act and chunk every section into RAG-ready chunks."""
    units = extract_all_acts()
    # Skip pure preamble/gazette-boilerplate units — they add noise without
    # legal substance and are not addressable by section number.
    units = [u for u in units if u.section_number != "Preamble"]

    # Skip the blank bond/form templates in the BNSS Schedule (e.g. "FORM
    # No. 46 BOND FOR APPEARANCE..."). These are administrative annexure
    # templates, not substantive statutory text, and their repetitive
    # boilerplate wording otherwise dominates keyword-based retrieval for
    # unrelated queries.
    def _is_form_boilerplate(unit: ExtractedUnit) -> bool:
        text_upper = unit.text.upper()
        return "FORM NO" in text_upper and ("BOND" in text_upper or "WARRANT" in text_upper)

    units = [u for u in units if not _is_form_boilerplate(u)]

    all_chunks: list[Chunk] = []
    counter = 0
    for unit in units:
        unit_chunks = chunk_unit(unit, chunk_index_offset=counter)
        all_chunks.extend(unit_chunks)
        counter += len(unit_chunks)
    return all_chunks


if __name__ == "__main__":
    chunks = build_all_chunks()
    print(f"Built {len(chunks)} chunks from {len(set(c.section_number + c.act_code for c in chunks))} sections.")
    print(chunks[100].to_dict())
