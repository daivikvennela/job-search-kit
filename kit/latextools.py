"""Compile a one-page resume in a temp directory and measure the result."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

PAGE_W = 612
PAGE_H = 792
SIDE_MARGIN = 0.45 * 72
BOTTOM_MARGIN = 0.35 * 72


class LatexError(RuntimeError):
    pass


def missing_tools() -> list[str]:
    return [tool for tool in ("pdflatex", "pdfinfo", "pdftotext") if shutil.which(tool) is None]


def _defs(font: float, line_spread: float, itemsep: float, before: float, after: float, bfill: str) -> str:
    return (
        f"\\def\\FS{{{font}pt}}\\def\\FSL{{{font * 1.18:.2f}pt}}\\def\\LINESPREAD{{{line_spread}}}"
        f"\\def\\SECBEFORE{{{before}pt}}\\def\\SECAFTER{{{after}pt}}\\def\\ITEMSEP{{{itemsep}pt}}"
        f"\\def\\BFILL{{{bfill}}}"
    )


def compile_tex(tex: Path, workdir: Path, job: str, preamble: str) -> tuple[Path, Path]:
    missing = missing_tools()
    if missing:
        raise LatexError(
            "Missing "
            + ", ".join(missing)
            + ". Install TeX Live (MacTeX on macOS) and poppler (pdfinfo, pdftotext)."
        )
    result = subprocess.run(
        [
            "pdflatex",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-output-directory",
            str(workdir),
            "-jobname",
            job,
            preamble + f"\\input{{{tex.name}}}",
        ],
        cwd=tex.parent,
        capture_output=True,
        text=True,
        timeout=90,
    )
    pdf = workdir / f"{job}.pdf"
    log = workdir / f"{job}.log"
    if result.returncode != 0 or not pdf.exists():
        detail = ""
        if log.exists():
            errors = [
                line
                for line in log.read_text(encoding="utf-8", errors="replace").splitlines()
                if line.startswith("!")
            ]
            detail = "\n".join(errors[:8])
        raise LatexError(detail or "pdflatex failed")
    return pdf, log


def pdf_pages_and_bottom(pdf: Path) -> tuple[int, float]:
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, timeout=30)
    pages_match = re.search(r"Pages:\s+(\d+)", info.stdout)
    if not pages_match:
        raise LatexError("pdfinfo could not read the PDF")
    bbox = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True, timeout=30)
    bottoms = [float(value) for value in re.findall(r'yMax="([\d.]+)"', bbox.stdout)]
    if not bottoms:
        raise LatexError("pdftotext found no text; the PDF is not ATS-readable")
    return int(pages_match.group(1)), max(bottoms)


def pdf_text(pdf: Path) -> str:
    result = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, timeout=30)
    return result.stdout


def overfull_lines(log: Path) -> list[str]:
    if not log.exists():
        return []
    return [line for line in log.read_text(encoding="utf-8", errors="replace").splitlines() if "Overfull" in line]


def bullet_fills(pdf: Path) -> tuple[int, list[tuple[int, float, str]]]:
    pages, _ = pdf_pages_and_bottom(pdf)
    bbox = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True, timeout=30).stdout
    words = [
        (float(x0), float(x1), float(y), word)
        for x0, x1, y, word in re.findall(
            r'xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<',
            bbox,
        )
    ]
    lines: dict[int, list[tuple[float, float, str]]] = {}
    for x0, x1, y, word in words:
        lines.setdefault(round(y), []).append((x0, x1, word))
    right = PAGE_W - SIDE_MARGIN
    groups: list[list] = []
    current = None
    for key in sorted(lines):
        line = sorted(lines[key])
        if line[0][2] in {"•", "●"}:
            current = [line]
            groups.append(current)
        elif current is not None and line[0][0] > SIDE_MARGIN + 3:
            current.append(line)
        else:
            current = None
    report = []
    for group in groups:
        last = group[-1]
        start = last[1][0] if last[0][2] in {"•", "●"} else last[0][0]
        width = right - start
        fill = (last[-1][1] - start) / width if width else 0
        tail = " ".join(word for _, _, word in last)[-55:]
        report.append((len(group), fill, tail))
    return pages, report


def _measure(tex: Path, workdir: Path, font: float, line_spread: float, itemsep: float, before: float, after: float):
    pdf, _ = compile_tex(tex, workdir, "measure", _defs(font, line_spread, itemsep, before, after, "0pt"))
    return pdf_pages_and_bottom(pdf)


def fit_page(tex: Path, output: Path, font: float, expect: str = "") -> str:
    limit = PAGE_H - BOTTOM_MARGIN + 2
    workdir = Path(tempfile.mkdtemp(prefix="resume-fit-"))
    try:
        pages, _ = _measure(tex, workdir, font, 1.0, 0.5, 4, 0)
        if pages > 1:
            raise LatexError("Does not fit on one page even at the tightest spacing. Cut a bullet or lower the font.")
        best = None
        for line_spread in (1.0, 1.02, 1.04, 1.06):
            for itemsep in (0.5, 1.0, 1.5):
                for before, after in ((4, 0), (6, 2), (8, 3), (9, 4)):
                    page_count, bottom = _measure(tex, workdir, font, line_spread, itemsep, before, after)
                    if page_count == 1 and bottom <= limit and (best is None or bottom > best[0]):
                        best = (bottom, line_spread, itemsep, before, after)
        if best is None:
            raise LatexError("No one-page spacing stayed inside the bottom margin.")
        bottom, line_spread, itemsep, before, after = best
        for trial_spread in sorted({max(1.0, line_spread - 0.01), line_spread, min(1.08, line_spread + 0.01)}):
            page_count, trial_bottom = _measure(tex, workdir, font, trial_spread, itemsep, before, after)
            if page_count == 1 and trial_bottom <= limit and trial_bottom >= bottom:
                best = (trial_bottom, trial_spread, itemsep, before, after)
                bottom = trial_bottom
        _, line_spread, itemsep, before, after = best
        pdf, log = compile_tex(tex, workdir, "resume", _defs(font, line_spread, itemsep, before, after, "0pt"))
        problems = overfull_lines(log)
        text = pdf_text(pdf)
        if len(text.split()) < 40:
            raise LatexError("PDF has too little extractable text for an ATS parser.")
        if expect and expect.lower() not in text.lower():
            raise LatexError(f"PDF text does not contain '{expect}'.")
        if problems:
            raise LatexError("Overfull boxes:\n" + "\n".join(problems[:12]))
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf, output)
        return (
            f"{output}  bottom={bottom:.1f}pt  font={font} linespread={line_spread} "
            f"itemsep={itemsep} sec=({before},{after})"
        )
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def check_bullets(tex: Path, font: float) -> tuple[int, list[str]]:
    workdir = Path(tempfile.mkdtemp(prefix="resume-check-"))
    try:
        pdf, _ = compile_tex(tex, workdir, "check", _defs(font, 1.0, 0.5, 6, 2, "0pt plus 1fil"))
        pages, fills = bullet_fills(pdf)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    lines = [f"pages={pages}"]
    short = False
    for index, (count, fill, tail) in enumerate(fills):
        flag = "  <- lengthen or shorten" if fill < 0.90 else ""
        short = short or fill < 0.90
        lines.append(f"{index:2d} lines={count} fill={fill:.2f}{flag}  ...{tail}")
    if not fills:
        lines.append("no bullets found; the template's itemize bullet should be a dot")
        short = True
    return (1 if short else 0), lines
