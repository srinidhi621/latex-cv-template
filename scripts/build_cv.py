#!/usr/bin/env python3
"""Generate LaTeX sources for human-friendly and ATS CVs from my_cv.md."""

from __future__ import annotations

import argparse
import re
import shutil
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE_MD = REPO_ROOT / "my_cv.md"
PHOTO_CANDIDATES = ("photo.png", "profile.png")


def find_photo() -> Optional[Path]:
    for candidate in PHOTO_CANDIDATES:
        candidate_path = REPO_ROOT / candidate
        if candidate_path.exists():
            return candidate_path
    return None

PHOTO_SRC = find_photo()
PHOTO_BASENAME = PHOTO_SRC.name if PHOTO_SRC else ""
BUILD_DIR = REPO_ROOT / "build"
OUTPUT_DIR = REPO_ROOT / "output"


@dataclass
class Experience:
    company: str
    role: str = ""
    location: str = ""
    dates: str = ""
    highlights: List[str] = field(default_factory=list)


@dataclass
class Education:
    institution: str
    program: str = ""
    dates: str = ""


@dataclass
class SectionBlock:
    title: str
    items: List[str] = field(default_factory=list)
    after_experience: bool = False
    emphasize_prefix: bool = False


def read_markdown(source_md: Path) -> List[str]:
    if not source_md.exists():
        raise FileNotFoundError(f"Missing CV source file: {source_md}")
    return source_md.read_text(encoding="utf-8").splitlines()


def normalize_whitespace(value: str) -> str:
    return " ".join(value.split())


UNICODE_REPLACEMENTS = {
    "—": "-",
    "–": "-",
    "−": "-",
    "‑": "-",
    "•": "-",
    "·": ".",
    "→": "->",
    "←": "<-",
    "↔": "<->",
    "⇒": "=>",
    "≥": ">=",
    "≤": "<=",
    "≈": "~",
    "≃": "~",
    "≅": "~",
    "≠": "!=",
    "≡": "==",
    "×": "x",
    "÷": "/",
    "’": "'",
    "‘": "'",
    "‚": ",",
    "“": "\"",
    "”": "\"",
    "„": "\"",
    "…": "...",
    "✓": "check",
    "®": "(R)",
    "™": "(TM)",
    "°": "deg",
    "↓": "down",
    "↑": "up",
}


def normalize_unicode_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value)
    return "".join(UNICODE_REPLACEMENTS.get(ch, ch) for ch in normalized)


BOLD_PATTERN = re.compile(r"\*\*(.+?)\*\*")
ITALIC_PATTERN = re.compile(r"\*(.+?)\*")


def strip_emphasis_markers(value: str) -> str:
    result = value
    while True:
        new_result = BOLD_PATTERN.sub(r"\1", result)
        if new_result == result:
            break
        result = new_result
    while True:
        new_result = ITALIC_PATTERN.sub(r"\1", result)
        if new_result == result:
            break
        result = new_result
    return result


def clean_canvas_text(value: str) -> str:
    cleaned = value.replace("\\~", "~")
    cleaned = strip_emphasis_markers(cleaned)
    cleaned = normalize_unicode_text(cleaned)
    cleaned = cleaned.replace("  ", " ")
    cleaned = cleaned.replace(":*", ":")
    cleaned = normalize_whitespace(cleaned)
    cleaned = re.sub(
        r"(?<![.;:])\s+(Role|Results|Architecture|Problem|Trade-offs|Tradeoffs):",
        r"; \1:",
        cleaned,
    )
    return cleaned


def parse_bullet_blocks(lines: List[str]) -> List[str]:
    items: List[str] = []
    current: List[str] = []

    def finalize_current() -> None:
        if current:
            text = clean_canvas_text(" ".join(current)).lstrip("- ").strip()
            if text:
                items.append(text)

    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.startswith("- ") or stripped.startswith("* "):
            finalize_current()
            current = [stripped[2:].strip()]
        elif stripped.startswith("*"):
            current.append(stripped.strip("* ").strip())
        else:
            if current:
                current.append(stripped)
            else:
                current = [stripped]
    finalize_current()
    return items


def extract_canvas_projects(lines: List[str]) -> List[str]:
    projects: List[str] = []
    title: Optional[str] = None
    details: List[str] = []

    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.startswith("### "):
            if title:
                projects.append(clean_canvas_text(" ".join([title] + details)))
            title = stripped[4:].strip()
            details = []
            continue
        if stripped == "---":
            continue
        details.append(stripped)

    if title:
        projects.append(clean_canvas_text(" ".join([title] + details)))

    return projects


def parse_canvas_contact(lines: List[str]) -> Tuple[Dict[str, str], List[Tuple[str, str]]]:
    contact: Dict[str, str] = {}
    link_items: List[Tuple[str, str]] = []

    title_set = False
    location_set = False

    for raw in lines:
        stripped = raw.strip()
        if not stripped:
            continue
        plain = strip_emphasis_markers(stripped)
        if ":" not in plain:
            cleaned = clean_canvas_text(stripped)
            if cleaned:
                if not title_set:
                    contact["title"] = cleaned
                    title_set = True
                elif not location_set:
                    contact["location"] = cleaned
                    location_set = True
            continue

        key_part = plain.split(":", 1)[0].strip().lower()
        if key_part == "links":
            matches = LINK_PATTERN.findall(stripped)
            if matches:
                for label, url in matches:
                    display = clean_canvas_text(label or url)
                    link_items.append((display, url.strip()))
            else:
                remainder = stripped.split(":", 1)[1].strip() if ":" in stripped else stripped
                remainder = clean_canvas_text(remainder)
                if remainder:
                    link_items.append((remainder, remainder))
            continue

        pieces = stripped.split("•")
        for piece in pieces:
            piece = piece.strip()
            if not piece:
                continue
            plain_piece = strip_emphasis_markers(piece)
            if ":" not in plain_piece:
                continue
            key, remainder = plain_piece.split(":", 1)
            key = key.strip().lower()
            raw_value = piece[piece.find(":") + 1 :].strip()

            if key == "email":
                match = LINK_PATTERN.search(piece)
                if match:
                    label, url = match.groups()
                    if url.lower().startswith("mailto:"):
                        contact["email"] = label.strip()
                    else:
                        contact["email"] = url.strip()
                else:
                    contact["email"] = clean_canvas_text(raw_value)
            elif key == "phone":
                contact["phone"] = clean_canvas_text(raw_value)
            elif key == "linkedin":
                match = LINK_PATTERN.search(piece)
                if match:
                    contact["linkedin"] = match.group(2).strip()
                else:
                    contact["linkedin"] = clean_canvas_text(raw_value)
            elif key == "location":
                contact["location"] = clean_canvas_text(raw_value)
                location_set = True
            elif key == "title":
                contact["title"] = clean_canvas_text(raw_value)
                title_set = True
            else:
                contact[key] = clean_canvas_text(raw_value)

    return contact, link_items


def parse_canvas_experience(lines: List[str]) -> List[Experience]:
    experiences: List[Experience] = []
    current: Optional[Experience] = None

    for raw in lines:
        stripped = raw.strip()
        if not stripped or stripped == "---":
            continue
        if stripped.startswith("**"):
            header = clean_canvas_text(stripped)
            company = header
            role = ""
            location = ""
            dates = ""

            if " - " in header:
                company_part, rest = header.split(" - ", 1)
                company = clean_canvas_text(company_part)
                rest = rest.strip()
            else:
                rest = ""

            if rest:
                if "(" in rest and ")" in rest:
                    before_paren, after_paren = rest.split("(", 1)
                    role = clean_canvas_text(before_paren.strip(" ,"))
                    dates_part, remainder = after_paren.split(")", 1)
                    dates = clean_canvas_text(dates_part)
                    remainder = remainder.strip().lstrip(",").strip()
                    if remainder:
                        location = clean_canvas_text(remainder)
                else:
                    role = clean_canvas_text(rest)

            current = Experience(
                company=company,
                role=role,
                location=location,
                dates=dates,
            )
            experiences.append(current)
            continue

        if stripped.startswith("- "):
            if current is not None:
                highlight = clean_canvas_text(stripped[2:])
                current.highlights.append(highlight)
            continue

        if current and current.highlights:
            current.highlights[-1] += " " + clean_canvas_text(stripped)

    return experiences


def _parse_canvas_markdown(lines: List[str]) -> Dict[str, object]:
    contact: Dict[str, str] = {}
    summary: List[str] = []
    experiences: List[Experience] = []
    awards: List[str] = []
    patents: List[str] = []
    education: List[Education] = []
    other_sections: List[SectionBlock] = []
    patent_section_title = "Patents & Publications"
    seen_experience = False

    idx = 0
    total = len(lines)

    while idx < total and not lines[idx].strip():
        idx += 1

    if idx < total and lines[idx].startswith("# "):
        contact["name"] = clean_canvas_text(lines[idx][2:])
        idx += 1

    contact_lines: List[str] = []
    while idx < total and lines[idx].strip() == "":
        idx += 1
    while idx < total:
        current = lines[idx]
        stripped = current.strip()
        if not stripped:
            idx += 1
            continue
        if stripped.startswith("---") or stripped.startswith("## "):
            break
        contact_lines.append(current)
        idx += 1

    contact_fields, link_items = parse_canvas_contact(contact_lines)
    contact.update(contact_fields)

    while idx < total and (lines[idx].strip() == "" or lines[idx].strip().startswith("---")):
        idx += 1

    while idx < total:
        raw_line = lines[idx]
        stripped = raw_line.strip()
        if not stripped:
            idx += 1
            continue
        if stripped == "---":
            idx += 1
            continue
        if not stripped.startswith("## "):
            idx += 1
            continue

        title = clean_canvas_text(stripped[3:].strip())
        section_key = title.lower()
        idx += 1

        section_lines: List[str] = []
        while idx < total:
            candidate = lines[idx]
            candidate_stripped = candidate.strip()
            if candidate_stripped.startswith("## "):
                break
            if candidate_stripped == "---":
                idx += 1
                break
            section_lines.append(candidate)
            idx += 1

        if not any(line.strip() for line in section_lines):
            continue

        if section_key == "summary":
            paragraph = clean_canvas_text(" ".join(line.strip() for line in section_lines if line.strip()))
            if paragraph:
                summary.append(paragraph)
            continue

        if section_key.startswith("what i bring"):
            items = parse_bullet_blocks(section_lines)
            if items:
                other_sections.append(
                    SectionBlock(
                        title=title,
                        items=items,
                        after_experience=seen_experience,
                        emphasize_prefix=True,
                    )
                )
            continue

        if section_key.startswith("programs and systems"):
            items = parse_bullet_blocks(section_lines)
            if items:
                other_sections.append(
                    SectionBlock(
                        title="Programs & Systems Delivered",
                        items=items,
                        after_experience=seen_experience,
                        emphasize_prefix=True,
                    )
                )
            continue

        if section_key.startswith("skills snapshot"):
            items = parse_bullet_blocks(section_lines)
            if items:
                other_sections.append(
                    SectionBlock(title="Skills Snapshot", items=items, after_experience=seen_experience)
                )
            continue

        if section_key == "experience":
            experiences = parse_canvas_experience(section_lines)
            seen_experience = True
            continue

        if section_key.startswith("project deep"):
            projects = extract_canvas_projects(section_lines)
            if projects:
                other_sections.append(
                    SectionBlock(title="Project Deep-Dives", items=projects, after_experience=seen_experience)
                )
            continue

        if section_key.startswith("patents"):
            items = parse_bullet_blocks(section_lines)
            if items:
                patents = items
                patent_section_title = title
            continue

        if section_key == "education":
            for item in parse_bullet_blocks(section_lines):
                program = item
                institution = ""
                dates = ""
                if " - " in item:
                    program_part, institution_part = item.split(" - ", 1)
                    program = program_part.strip()
                    institution = institution_part.strip()
                education.append(Education(institution=institution, program=program, dates=dates))
            continue

        if section_key.startswith("awards"):
            awards = parse_bullet_blocks(section_lines)
            continue

        # Fallback: treat as generic bullet section
        items = parse_bullet_blocks(section_lines)
        if items:
            other_sections.append(SectionBlock(title=title, items=items, after_experience=seen_experience))

    if not summary:
        fallback_items = [
            item
            for section in other_sections
            if section.title.lower().startswith("what i bring")
            for item in section.items
        ]
        if fallback_items:
            summary.extend(fallback_items[:3])

    return {
        "contact": contact,
        "summary": summary,
        "experiences": experiences,
        "awards": awards,
        "patents": patents,
        "education": education,
        "other_sections": other_sections,
        "patent_section_title": patent_section_title,
        "links": link_items,
    }


def parse_markdown(lines: List[str]) -> Dict[str, object]:
    has_contact_section = any(line.strip().lower() == "# contact" for line in lines)
    if has_contact_section:
        return _parse_structured_markdown(lines)
    return _parse_canvas_markdown(lines)


def _parse_structured_markdown(lines: List[str]) -> Dict[str, object]:
    contact: Dict[str, str] = {}
    summary: List[str] = []
    experiences: List[Experience] = []
    experience_entry: Optional[Experience] = None
    awards: List[str] = []
    patents: List[str] = []
    education: List[Education] = []
    education_entry: Optional[Education] = None

    section: Optional[str] = None

    for raw_line in lines:
        line = raw_line.rstrip()
        if not line:
            continue
        if line.startswith("# "):
            section = line[2:].strip().lower()
            experience_entry = None
            education_entry = None
            continue
        if line.startswith("## "):
            if section == "experience":
                experience_entry = Experience(company=line[3:].strip())
                experiences.append(experience_entry)
            elif section == "education":
                education_entry = Education(institution=line[3:].strip())
                education.append(education_entry)
            continue

        if section == "contact":
            if ":" in line:
                key, value = line.split(":", 1)
                contact[key.strip().lower()] = normalize_whitespace(value.strip())
            continue

        if section == "executive summary":
            if line.lstrip().startswith("- "):
                summary.append(normalize_whitespace(line.lstrip()[2:]))
            else:
                if summary:
                    summary[-1] += " " + normalize_whitespace(line)
            continue

        if section == "experience" and experience_entry:
            stripped = line.lstrip()
            if stripped.startswith("- "):
                experience_entry.highlights.append(normalize_whitespace(stripped[2:]))
            elif ":" in line and not line.strip().startswith("- "):
                key, value = line.split(":", 1)
                key = key.strip().lower()
                value = normalize_whitespace(value.strip())
                if key.startswith("role"):
                    experience_entry.role = value
                elif key.startswith("location"):
                    experience_entry.location = value
                elif key == "dates":
                    experience_entry.dates = value
                else:
                    # Unrecognized metadata becomes part of highlights for visibility
                    experience_entry.highlights.append(f"{key.title()}: {value}")
            else:
                if experience_entry.highlights:
                    experience_entry.highlights[-1] += " " + normalize_whitespace(line)
            continue

        if section == "awards & recognition":
            if line.lstrip().startswith("- "):
                awards.append(normalize_whitespace(line.lstrip()[2:]))
            else:
                if awards:
                    awards[-1] += " " + normalize_whitespace(line)
            continue

        if section == "patents & disclosures":
            if line.lstrip().startswith("- "):
                patents.append(normalize_whitespace(line.lstrip()[2:]))
            else:
                if patents:
                    patents[-1] += " " + normalize_whitespace(line)
            continue

        if section == "education" and education_entry:
            if ":" in line and not line.lstrip().startswith("- "):
                key, value = line.split(":", 1)
                key = key.strip().lower()
                value = normalize_whitespace(value.strip())
                if key == "program":
                    education_entry.program = value
                elif key == "dates":
                    education_entry.dates = value
            else:
                # Treat stray lines as additional context appended to program
                if education_entry.program:
                    education_entry.program += " " + normalize_whitespace(line)
                else:
                    education_entry.program = normalize_whitespace(line)
            continue

    return {
        "contact": contact,
        "summary": summary,
        "experiences": experiences,
        "awards": awards,
        "patents": patents,
        "education": education,
        "other_sections": [],
        "patent_section_title": "Patents & Disclosures",
        "links": [],
    }


LATEX_SPECIAL_CHARS = {
    '\\': r'\textbackslash{}',

    '&': r'\&',
    '%': r'\%',
    '$': r'\$',
    '#': r'\#',
    '_': r'\_',
    '{': r'\{',
    '}': r'\}',
    '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}',
}

LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

def escape_href_url(url: str) -> str:
    return rf"\detokenize{{{url}}}"


def format_inline_tex(
    value: str,
    link_formatter: Optional[Callable[[str, str], str]] = None,
) -> str:
    result: List[str] = []
    last = 0
    for match in LINK_PATTERN.finditer(value):
        start, end = match.span()
        if start > last:
            result.append(escape_tex(value[last:start]))
        label = escape_tex(match.group(1))
        url = match.group(2).strip()
        if link_formatter:
            result.append(link_formatter(label, url))
        else:
            result.append(rf"\href{{{escape_href_url(url)}}}{{{label}}}")
        last = end
    if last < len(value):
        result.append(escape_tex(value[last:]))
    return "".join(result)


def escape_tex(value: str) -> str:
    def replace_char(match: re.Match[str]) -> str:
        char = match.group(0)
        return LATEX_SPECIAL_CHARS.get(char, char)

    pattern = re.compile(r"[\\&%$#_{}~^]")
    return pattern.sub(replace_char, value)


def split_name(full_name: str) -> (str, str):
    parts = full_name.strip().split()
    if not parts:
        return "", ""
    if len(parts) == 1:
        return parts[0], ""
    return parts[0], " ".join(parts[1:])


def linkedin_handle(url: str) -> str:
    cleaned = url.strip().rstrip("/")
    if not cleaned:
        return ""
    if "linkedin.com" not in cleaned:
        return cleaned
    segments = cleaned.split("/")
    for segment in reversed(segments):
        if segment and segment not in {"in", "www.linkedin.com", "linkedin.com"}:
            return segment
    return cleaned


def _format_item_text(
    item: str,
    link_formatter: Optional[Callable[[str, str], str]] = None,
    bold_prefix: bool = False,
) -> str:
    if bold_prefix:
        separator_options = {
            " - ": " - ",
            ": ": ": ",
            ":": ": ",
        }
        best_separator: Optional[str] = None
        best_index: Optional[int] = None
        for separator in separator_options:
            idx = item.find(separator)
            if idx == -1:
                continue
            if best_index is None or idx < best_index:
                best_index = idx
                best_separator = separator
        if best_separator is not None:
            head, tail = item.split(best_separator, 1)
            head = head.strip()
            tail = tail.strip()
            if head and tail:
                head_tex = format_inline_tex(head, link_formatter=link_formatter)
                tail_tex = format_inline_tex(tail, link_formatter=link_formatter)
                rendered = separator_options[best_separator]
                if best_separator.strip() == "-":
                    return rf"\textbf{{{head_tex}}}{rendered}{tail_tex}"
                return rf"\textbf{{{head_tex}}}{rendered}{tail_tex}"
    return format_inline_tex(item, link_formatter=link_formatter)


def format_itemize(
    items: List[str],
    indent: int = 0,
    link_formatter: Optional[Callable[[str, str], str]] = None,
    bold_prefix: bool = False,
) -> List[str]:
    if not items:
        return []
    pad = " " * indent
    lines = [f"{pad}\\begin{{itemize}}[leftmargin=*, itemsep=0.4em, parsep=0.2em]"]
    for item in items:
        formatted = _format_item_text(item, link_formatter=link_formatter, bold_prefix=bold_prefix)
        lines.append(f"{pad}  \\item {formatted}")
    lines.append(f"{pad}\\end{{itemize}}")
    return lines


def render_human_tex(data: Dict[str, object], photo_target: Optional[Path]) -> str:
    contact: Dict[str, str] = data["contact"]  # type: ignore[assignment]
    summary: List[str] = data["summary"]  # type: ignore[assignment]
    experiences: List[Experience] = data["experiences"]  # type: ignore[assignment]
    awards: List[str] = data["awards"]  # type: ignore[assignment]
    patents: List[str] = data["patents"]  # type: ignore[assignment]
    education: List[Education] = data["education"]  # type: ignore[assignment]
    other_sections: List[SectionBlock] = data.get("other_sections", [])  # type: ignore[assignment]
    patent_section_title: str = data.get("patent_section_title", "Patents & Disclosures")  # type: ignore[assignment]
    links: List[Tuple[str, str]] = data.get("links", [])  # type: ignore[assignment]

    name = contact.get("name", "")
    first_name, last_name = split_name(name)

    def human_link_formatter(label: str, url: str) -> str:
        if not url:
            return label
        return rf"\cvhighlightlink{{{escape_href_url(url)}}}{{{label}}}"

    lines: List[str] = [
        r"\documentclass[11pt, a4paper]{awesome-cv}",
        r"\geometry{left=1.4cm, top=.8cm, right=1.4cm, bottom=1.8cm, footskip=.5cm}",
        r"\fontdir[fonts/]",
        r"\colorlet{awesome}{awesome-emerald}",
        r"\hypersetup{colorlinks=true, urlcolor=awesome, linkcolor=awesome}",
        r"\setlength{\parskip}{0.3em}",
        r"\linespread{1.15}",
        r"\AtBeginDocument{\fontsize{10.8pt}{12.4pt}\selectfont}",
        "",
        rf"\name{{{escape_tex(first_name)}}}{{{escape_tex(last_name)}}}",
    ]

    if contact.get("title"):
        lines.append(rf"\position{{{escape_tex(contact['title'])}}}")
    if contact.get("location"):
        lines.append(rf"\address{{{escape_tex(contact['location'])}}}")
    if contact.get("phone"):
        lines.append(rf"\mobile{{{escape_tex(contact['phone'])}}}")
    if contact.get("email"):
        lines.append(rf"\email{{{contact['email']}}}")
    if contact.get("linkedin"):
        handle = linkedin_handle(contact["linkedin"])
        lines.append(rf"\linkedin{{{escape_tex(handle)}}}")

    if photo_target and photo_target.exists():
        lines.append(rf"\photo[rectangle,edge,left]{{{photo_target.name}}}")

    if links:
        link_parts = [
            human_link_formatter(escape_tex(label), url) if url else escape_tex(label)
            for label, url in links
        ]
        separator = r" \quad "
        links_str = separator.join(link_parts)
        lines.append(rf"\extrainfo{{{links_str}}}")

    footer_name = escape_tex(name) if name else ""
    footer_center = r"\textsc{Curriculum Vitae}"
    lines.extend(
        [
            "",
            r"\begin{document}",
            r"\makecvheader",
            rf"\makecvfooter{{{footer_name}}}{{{footer_center}}}{{\thepage}}",
            "",
            r"\cvsection{Summary}",
        ]
    )
    lines.extend(format_itemize(summary, link_formatter=human_link_formatter))

    pre_experience_sections = [section for section in other_sections if not section.after_experience]
    post_experience_sections = [section for section in other_sections if section.after_experience]

    for section in pre_experience_sections:
        if section.items:
            if section.title.lower().startswith("skills"):
                lines.append(r"\newpage")
            lines.append("")
            lines.append(rf"\cvsection{{{escape_tex(section.title)}}}")
            lines.extend(
                format_itemize(
                    section.items,
                    link_formatter=human_link_formatter,
                    bold_prefix=section.emphasize_prefix,
                )
            )

    if experiences:
        lines.append("")
        lines.append(r"\cvsection{Experience}")
        lines.append(r"\begin{cventries}")
        for exp in experiences:
            highlights = exp.highlights or []
            lines.append(r"  \cventry")
            lines.append(rf"    {{{escape_tex(exp.role)}}}")
            lines.append(rf"    {{{escape_tex(exp.company)}}}")
            lines.append(rf"    {{{escape_tex(exp.location)}}}")
            lines.append(rf"    {{{escape_tex(exp.dates)}}}")
            if highlights:
                lines.append(r"    {\begin{cvitems}")
                for highlight in highlights:
                    formatted_highlight = _format_item_text(
                        highlight,
                        link_formatter=human_link_formatter,
                    )
                    lines.append(
                        r"      \item {" + formatted_highlight + "}"
                    )
                lines.append(r"    \end{cvitems}}")
            else:
                lines.append(r"    {}")
        lines.append(r"\end{cventries}")

    for section in post_experience_sections:
        if section.items:
            if section.title.lower().startswith("skills"):
                lines.append(r"\newpage")
            lines.append("")
            lines.append(rf"\cvsection{{{escape_tex(section.title)}}}")
            lines.extend(
                format_itemize(
                    section.items,
                    link_formatter=human_link_formatter,
                    bold_prefix=section.emphasize_prefix,
                )
            )

    if awards:
        lines.append("")
        lines.append(rf"\cvsection{{{escape_tex('Awards & Recognition')}}}")
        lines.extend(format_itemize(awards, link_formatter=human_link_formatter))

    if patents:
        lines.append("")
        lines.append(rf"\cvsection{{{escape_tex(patent_section_title)}}}")
        lines.extend(format_itemize(patents, link_formatter=human_link_formatter))

    if education:
        lines.append("")
        lines.append(r"\cvsection{Education}")
        lines.append(r"\begin{cventries}")
        for edu in education:
            lines.append(r"  \cventry")
            lines.append(rf"    {{{escape_tex(edu.program)}}}")
            lines.append(rf"    {{{escape_tex(edu.institution)}}}")
            lines.append(r"    {}")
            lines.append(rf"    {{{escape_tex(edu.dates)}}}")
            lines.append(r"    {}")
        lines.append(r"\end{cventries}")

    lines.append("")
    lines.append(r"\end{document}")

    return "\n".join(lines) + "\n"


def make_mailto(email: str) -> str:
    clean = email.strip()
    if not clean:
        return ""
    return rf"\href{{{escape_href_url(f'mailto:{clean}')}}}{{\textbf{{{escape_tex(clean)}}}}}"


def make_link(url: str, label: Optional[str] = None) -> str:
    clean = url.strip()
    if not clean:
        return ""
    display = label or clean
    return rf"\href{{{escape_href_url(clean)}}}{{\textbf{{{escape_tex(display)}}}}}"


def render_ats_tex(data: Dict[str, object]) -> str:
    contact: Dict[str, str] = data["contact"]  # type: ignore[assignment]
    summary: List[str] = data["summary"]  # type: ignore[assignment]
    experiences: List[Experience] = data["experiences"]  # type: ignore[assignment]
    awards: List[str] = data["awards"]  # type: ignore[assignment]
    patents: List[str] = data["patents"]  # type: ignore[assignment]
    education: List[Education] = data["education"]  # type: ignore[assignment]
    other_sections: List[SectionBlock] = data.get("other_sections", [])  # type: ignore[assignment]
    patent_section_title: str = data.get("patent_section_title", "Patents and Disclosures")  # type: ignore[assignment]
    links: List[Tuple[str, str]] = data.get("links", [])  # type: ignore[assignment]

    name = escape_tex(contact.get("name", ""))
    title = escape_tex(contact.get("title", ""))
    email = contact.get("email", "")
    phone = escape_tex(contact.get("phone", ""))
    location = escape_tex(contact.get("location", ""))
    linkedin_url = contact.get("linkedin", "")

    def ats_link_formatter(label: str, url: str) -> str:
        if not url:
            return label
        return rf"\href{{{escape_href_url(url)}}}{{\textbf{{{label}}}}}"

    contact_bits: List[str] = []
    if email:
        contact_bits.append(make_mailto(email))
    if phone:
        contact_bits.append(phone)
    if linkedin_url:
        contact_bits.append(make_link(linkedin_url, label="LinkedIn"))
    if location:
        contact_bits.append(location)
    for label, url in links:
        contact_bits.append(make_link(url, label=label) if url else escape_tex(label))

    lines: List[str] = [
        r"\documentclass[11pt]{article}",
        r"\usepackage[margin=1in]{geometry}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage{enumitem}",
        r"\usepackage{hyperref}",
        r"\hypersetup{colorlinks=true, urlcolor=blue, linkcolor=blue}",
        r"\setlist[itemize]{leftmargin=*, itemsep=0.4em, parsep=0.2em}",
        r"\linespread{1.15}",
        r"\setlength{\parindent}{0pt}",
        r"\setlength{\parskip}{3pt}",
        "",
        r"\begin{document}",
        rf"{{\LARGE\textbf{{{name}}}}}\\",
    ]

    if title:
        lines.append(rf"\textit{{{title}}}\\")

    if contact_bits:
        lines.append(r" \textbullet{} ".join(contact_bits) + r"\\")

    lines.append("")
    lines.append(r"\section*{Summary}")
    lines.extend(format_itemize(summary, link_formatter=ats_link_formatter))

    pre_experience_sections = [section for section in other_sections if not section.after_experience]
    post_experience_sections = [section for section in other_sections if section.after_experience]

    for section in pre_experience_sections:
        if section.items:
            if section.title.lower().startswith("skills"):
                lines.append(r"\newpage")
            lines.append("")
            lines.append(rf"\section*{{{escape_tex(section.title)}}}")
            lines.extend(
                format_itemize(
                    section.items,
                    link_formatter=ats_link_formatter,
                    bold_prefix=section.emphasize_prefix,
                )
            )

    if experiences:
        lines.append("")
        lines.append(r"\section*{Professional Experience}")
        for exp in experiences:
            role_line = escape_tex(exp.role)
            dates = escape_tex(exp.dates)
            company = escape_tex(exp.company)
            location_line = escape_tex(exp.location)
            header = role_line
            if dates:
                header += rf" \hfill {dates}"
            lines.append(rf"\textbf{{{header}}}\\")
            org_line = company
            if location_line:
                org_line += rf" ({location_line})"
            lines.append(rf"{org_line}\\")
            lines.extend(format_itemize(exp.highlights, link_formatter=ats_link_formatter))
            lines.append("")

    for section in post_experience_sections:
        if section.items:
            if section.title.lower().startswith("skills"):
                lines.append(r"\newpage")
            lines.append("")
            lines.append(rf"\section*{{{escape_tex(section.title)}}}")
            lines.extend(
                format_itemize(
                    section.items,
                    link_formatter=ats_link_formatter,
                    bold_prefix=section.emphasize_prefix,
                )
            )

    if awards:
        lines.append(r"\section*{Awards and Recognition}")
        lines.extend(format_itemize(awards, link_formatter=ats_link_formatter))

    if patents:
        lines.append("")
        lines.append(rf"\section*{{{escape_tex(patent_section_title)}}}")
        lines.extend(format_itemize(patents, link_formatter=ats_link_formatter))

    if education:
        lines.append("")
        lines.append(r"\section*{Education}")
        for edu in education:
            header = escape_tex(edu.program)
            dates = escape_tex(edu.dates)
            if dates:
                header += rf" \hfill {dates}"
            lines.append(rf"\textbf{{{header}}}\\")
            lines.append(rf"{escape_tex(edu.institution)}\\")
            lines.append("")

    lines.append(r"\end{document}")
    return "\n".join(lines) + "\n"


def ensure_build_dirs() -> Optional[Path]:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if PHOTO_SRC:
        target = BUILD_DIR / PHOTO_SRC.name
        shutil.copy2(PHOTO_SRC, target)
        return target
    return None


def export_overleaf_bundle(
    human_tex_path: Path, ats_tex_path: Path, photo_target: Optional[Path]
) -> Path:
    bundle_dir = BUILD_DIR / "overleaf_bundle"
    if bundle_dir.exists():
        shutil.rmtree(bundle_dir)
    bundle_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(human_tex_path, bundle_dir / "main.tex")
    shutil.copy2(ats_tex_path, bundle_dir / ats_tex_path.name)

    class_file = REPO_ROOT / "awesome-cv.cls"
    if not class_file.exists():
        raise FileNotFoundError(f"Missing class file: {class_file}")
    shutil.copy2(class_file, bundle_dir / class_file.name)

    if photo_target and photo_target.exists():
        shutil.copy2(photo_target, bundle_dir / photo_target.name)

    fonts_dir = REPO_ROOT / "fonts"
    if fonts_dir.exists():
        bundle_fonts = bundle_dir / "fonts"
        if bundle_fonts.exists():
            shutil.rmtree(bundle_fonts)
        shutil.copytree(fonts_dir, bundle_fonts)

    bundle_zip_base = OUTPUT_DIR / "overleaf_bundle"
    bundle_zip_path = bundle_zip_base.with_suffix(".zip")
    if bundle_zip_path.exists():
        bundle_zip_path.unlink()
    archive_path = shutil.make_archive(
        str(bundle_zip_base), "zip", root_dir=bundle_dir, base_dir="."
    )
    return Path(archive_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate LaTeX CV sources from markdown")
    parser.add_argument(
        "source",
        nargs="?",
        default=str(DEFAULT_SOURCE_MD),
        help="Path to the markdown CV file (defaults to my_cv.md in the repo root)",
    )
    parser.add_argument(
        "--export-overleaf",
        action="store_true",
        help="Create an Overleaf-ready bundle alongside the generated LaTeX sources",
    )
    return parser.parse_args()


def resolve_source(path_str: str) -> Path:
    candidate = Path(path_str).expanduser()
    if candidate.is_absolute():
        return candidate
    return (REPO_ROOT / candidate).resolve()


def main() -> None:
    args = parse_args()
    source_md = resolve_source(args.source)

    photo_target = ensure_build_dirs()
    data = parse_markdown(read_markdown(source_md))

    human_tex = render_human_tex(data, photo_target)
    human_tex_path = BUILD_DIR / "human_cv.tex"
    human_tex_path.write_text(human_tex, encoding="utf-8")

    ats_tex = render_ats_tex(data)
    ats_tex_path = BUILD_DIR / "ats_cv.tex"
    ats_tex_path.write_text(ats_tex, encoding="utf-8")

    print("Generated LaTeX sources in", BUILD_DIR)

    if args.export_overleaf:
        bundle_zip = export_overleaf_bundle(human_tex_path, ats_tex_path, photo_target)
        print("Prepared Overleaf bundle at", bundle_zip)


if __name__ == "__main__":
    main()
