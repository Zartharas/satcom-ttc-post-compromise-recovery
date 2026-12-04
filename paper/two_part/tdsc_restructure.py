"""TDSC 12-page restructure (output-only). Reads the generated compact-trim manuscript and writes
  out/manuscript_two_part_tdsc.md        main text (selected sections and paragraphs)
  out/supplement_tdsc_moved_sections.md  everything moved out, under its original number and heading
Nothing under Part I, the frozen Part II files or the builder is edited. Moved text is not rewritten.
Run after build_two_part_manuscript.py --compact --trim:  python3 paper/two_part/tdsc_restructure.py
"""
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
SRC = OUT / "manuscript_two_part_compact_trim.md"

# action per heading prefix: "all" | "none" | ("k", n) keep first n paragraphs | ("idx", [i, ...]) keep those paragraphs
PLAN = {
    "## 1. Introduction": ("idx", [0, 3, 4, 5, 6, 7, 8, 9]),
    "### 2.1": "all", "### 2.2": "none", "### 2.3": "all", "### 2.4": "none", "### 2.5": "all",
    "### 3.1": "all", "### 3.2": "none", "### 3.3": "all", "### 3.4": "all", "### 3.5": "all",
    "### 3.6": "none", "### 3.7": "none",
    "### 4.1": ("k", 1), "### 4.2": ("k", 1), "### 4.3": ("k", 1), "### 4.4": "all", "### 4.5": "none",
    "### 5.1": "all", "### 5.2": "none", "### 5.3": "none", "### 5.4": "none",
    "### 5.5": ("k", 1), "### 5.6": ("k", 1), "### 5.7": ("k", 1), "### 5.8": ("k", 1),
    "### 5.9": "none", "### 5.10": "all", "### 5.11": ("k", 1), "### 5.12": ("k", 1), "### 5.13": "all",
    "### 6.1": ("idx", [0, 5, 6, 7]), "### 6.2": ("idx", [0, 1, 5, 10, 12, 13, 17]),
    "### 6.3": "all", "### 6.4": ("k", 1), "### 6.5": "none", "### 6.6": "all",
    "### 7.1": "all", "### 7.2": ("k", 1), "### 7.3": "none", "### 7.4": "all", "### 7.5": "none",
    "### 7.6": "none", "### 7.7": "none", "### 7.8": "all", "### 7.9": "none", "### 7.10": "none",
    "## 8. Threats": ("k", 2), "### 8.10": "all",
    "### 9.1": "none", "### 9.2": "none", "### 9.3": "none", "### 9.4": "all", "### 9.5": "none",
    "### II.1": "all", "### II.2": ("k", 1), "### II.3": "all", "### II.4": "all", "### II.5": "all",
}
NOTE = ("Sections, subsections and paragraphs omitted here for length keep their numbers and headings in "
        "the supplementary file of moved sections; no moved text was rewritten.")


def blocks(text):
    parts = re.split(r"(?m)^(#{2,3} .*)$", text)
    pre = parts[0]
    out = []
    for i in range(1, len(parts), 2):
        out.append((parts[i], parts[i + 1]))
    return pre, out


def action_for(head):
    for pref, act in PLAN.items():
        if head == pref or head.startswith(pref + " ") or head.startswith(pref + "."):
            return act
    return "all"


def paras(body):
    return [p for p in re.split(r"\n\s*\n", body.strip("\n")) if p.strip()]


def main():
    text = SRC.read_text(encoding="utf-8")
    pre, bl = blocks(text)
    main_parts, supp_parts = [pre], [
        "# Supplementary file: sections and paragraphs moved from the main text (TDSC length)\n\n"
        "Text below is moved verbatim from the full manuscript and keeps its original section number and heading. "
        "Paragraph moves are marked with the section they were taken from. Figures and tables referenced here "
        "appear in the full manuscript or in the Supplementary Tables S1-S9.\n"]
    kept_words = moved_words = 0
    for head, body in bl:
        act = action_for(head)
        ps = paras(body)
        if act == "all":
            main_parts.append(f"{head}\n\n" + "\n\n".join(ps) + "\n\n" if ps else f"{head}\n\n")
            kept_words += sum(len(p.split()) for p in ps)
        elif act == "none":
            supp_parts.append(f"{head}\n\n" + "\n\n".join(ps) + "\n")
            moved_words += sum(len(p.split()) for p in ps)
        else:
            if act[0] == "k":
                keep = list(range(min(act[1], len(ps))))
            else:
                keep = [i for i in act[1] if i < len(ps)]
            km = [ps[i] for i in keep]
            mv = [p for i, p in enumerate(ps) if i not in keep]
            main_parts.append(f"{head}\n\n" + "\n\n".join(km) + "\n\n")
            if mv:
                supp_parts.append(f"{head} (continued from main text)\n\n" + "\n\n".join(mv) + "\n")
            kept_words += sum(len(p.split()) for p in km)
            moved_words += sum(len(p.split()) for p in mv)
    main_text = "".join(main_parts)
    # one scope sentence at the end of the Introduction's bounded-claims paragraph
    anchor = "its exchange has not been independently reviewed."
    if main_text.count(anchor) >= 1:
        i = main_text.index(anchor) + len(anchor)
        main_text = main_text[:i] + " " + NOTE + main_text[i:]
    (OUT / "manuscript_two_part_tdsc.md").write_text(main_text, encoding="utf-8")
    (OUT / "supplement_tdsc_moved_sections.md").write_text("\n".join(supp_parts), encoding="utf-8")
    print(f"tdsc_main_words={kept_words} moved_words={moved_words}")


if __name__ == "__main__":
    sys.exit(main())
