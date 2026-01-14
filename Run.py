from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Iterable, List, Union, Dict, Tuple
import csv
_WORD_RE = re.compile(r"[A-Za-z0-9']+", flags=re.UNICODE)

def paragraphs_with_keywords(
    txt_path: Union[str, Path],
    keywords: Iterable[str],
    *,
    delimiter_line: str = "---",
    paragraph_split_regex: str = r"\n\s*\n+",  # blank-line separated paragraphs
    match: str = "word",                       # "word" or "substring"
    case_insensitive: bool = True,
) -> List[str]:
    """
    Returns a list of all paragraphs that contain at least one keyword.

    Assumptions (customizable):
      - Articles are separated by a line that equals `---` (whitespace ignored).
      - Paragraphs are separated by one or more blank lines (regex configurable).

    Keyword matching:
      - match="word": whole-word match for simple keywords; phrase-safe fallback for others.
      - match="substring": case-insensitive substring match.

    Notes:
      - Returned paragraphs are stripped (no leading/trailing whitespace).
      - If you want to keep the '---' structure, you can post-process the results accordingly.
    """
    txt_path = Path(txt_path)
    text = txt_path.read_text(encoding="utf-8", errors="replace")

    # Split into article blocks on delimiter lines
    blocks: List[str] = []
    current: List[str] = []
    for line in text.splitlines(keepends=True):
        if line.strip() == delimiter_line:
            block = "".join(current).strip()
            if block:
                blocks.append(block)
            current = []
        else:
            current.append(line)
    block = "".join(current).strip()
    if block:
        blocks.append(block)

    # Build keyword regex
    kws = [k.strip() for k in keywords if k and k.strip()]
    if not kws:
        return []

    parts = []
    for kw in kws:
        esc = re.escape(kw)
        if match == "substring":
            parts.append(esc)
        else:
            # whole-word if keyword is a single token; else fallback to substring
            if re.fullmatch(r"[\w]+", kw, flags=re.UNICODE):
                parts.append(rf"\b{esc}\b")
            else:
                parts.append(esc)

    flags = re.UNICODE | (re.IGNORECASE if case_insensitive else 0)
    kw_re = re.compile("|".join(parts), flags=flags)

    # Split into paragraphs and keep those that match
    para_splitter = re.compile(paragraph_split_regex, flags=re.UNICODE)
    hits: List[str] = []

    for b in blocks:
        paragraphs = [p.strip() for p in para_splitter.split(b) if p.strip()]
        for p in paragraphs:
            if kw_re.search(p):
                hits.append(p)

    return hits


def flatten_strings(parts: Iterable[Any], sep: str = " ") -> str:
    """
    Flattens an iterable into a single string by joining elements with `sep`.
    Non-string elements are converted with str().
    """
    return sep.join(map(str, parts))


def parse_word_scores(txt_path: str | Path) -> Dict[str, int]:

    txt_path = Path(txt_path)
    scores: Dict[str, int] = {}

    with txt_path.open("r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            parts = line.split()
            word = parts[0]

            # Handle both "+ + -" and "++-" forms
            marks = "".join(parts[1:])
            marks = "".join(ch for ch in marks if ch in {"+", "-"})

            score = marks.count("+") - marks.count("-")
            scores[word] = score

    return scores



def total_score_ci(text: str, scores: dict[str, int]) -> int:
    scores_ci = {k.lower(): v for k, v in scores.items()}
    return sum(scores_ci.get(word.lower(), 0) for word in text.split())


def score_txt_against_lexicon(
    txt_path: str | Path,
    lexicon: Dict[str, int],
    *,
    lowercase: bool = True,
) -> Tuple[int, int]:
    """
    Reads a .txt file, tokenizes it into words, and compares each word to `lexicon` (word -> number).
    Returns:
        (total_score, word_count)

    Words not in the lexicon contribute 0.
    """
    txt_path = Path(txt_path)
    text = txt_path.read_text(encoding="utf-8", errors="replace")

    words = _WORD_RE.findall(text)
    if lowercase:
        words = [w.lower() for w in words]
        lexicon = {k.lower(): v for k, v in lexicon.items()}

    total_score = sum(lexicon.get(w, 0) for w in words)
    word_count = len(words)
    return total_score, word_count




if __name__ == "__main__":
    while(True):
        lexiconLib = parse_word_scores("subj_assessments.txt")
        appendi = open("appendage.txt", "a")
        #directory = (r'C:\Users\stijn\OneDrive\Bureaublad\MipsProject')
        directory = (input())
        for filename in os.listdir(directory):
            if filename.endswith('.txt') and filename != 'subj_assessments.txt':
                location = directory + "\\" + filename
                score,nwords = score_txt_against_lexicon(location, lexiconLib)
                temp = str(score/nwords)
                appendi.write(temp +'\n')
        appendi.write('\n')
        appendi.close

