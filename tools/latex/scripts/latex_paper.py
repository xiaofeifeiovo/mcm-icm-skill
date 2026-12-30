#!/usr/bin/env python3
"""MCM/ICM LaTeX paper helper: doctor, init, build, audit, and render."""

from __future__ import annotations

import argparse
import getpass
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_DIR = Path(__file__).resolve().parents[1] / "assets" / "templates" / "mcm-icm"
ENGINES = ("pdflatex", "xelatex", "lualatex")
MAX_SOLUTION_PAGES = 25
MAX_PDF_MB = 20.0
MIN_IMAGE_DPI = 300

DANGEROUS_TEX_RE = re.compile(
    r"\\(?:immediate\s*)?write18\b|\\(?:openin|openout)\b|\\usepackage\s*\{(?:minted|shellesc)\}",
    re.IGNORECASE,
)
LITERAL_ENV_RE = re.compile(
    r"\\begin\s*\{(?P<env>verbatim\*?|lstlisting|comment)\}.*?\\end\s*\{(?P=env)\}",
    re.DOTALL,
)
INPUT_RE = re.compile(r"\\(?:input|include)(?![A-Za-z@])\s*\{([^}]+)\}")
CJK_FULLWIDTH_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff01-\uff5e]")
UNRESOLVED_REF_RE = re.compile(r"\?\?|\[?\?\]")
PLACEHOLDER_RE = re.compile(r"\[TODO\b|LATEX_TEMPLATE|\[待补充", re.IGNORECASE)
MARKDOWN_RESIDUE_RE = re.compile(r"\*\*[^*\n]+\*\*|```")
INTERNAL_TERM_RE = re.compile(
    r"\b(?:SKILL_ROOT|PROJECT_ROOT|Subagent)\b|阶段门禁|质检回执|复现清单",
    re.IGNORECASE,
)
AI_REPORT_HEADING_RE = re.compile(r"Report\s+on\s+Use\s+of\s+AI(?:\s+Tools)?", re.IGNORECASE)
HEADER_PAGE_RE = re.compile(r"Page\s+(\d+)\s+of\s+(\d+|\?\?)", re.IGNORECASE)


def _check_writable(path: Path) -> Path:
    resolved = path.resolve()
    if resolved == SKILL_ROOT or SKILL_ROOT in resolved.parents:
        raise ValueError(f"Refusing to write inside SKILL_ROOT: {resolved}")
    return resolved


def _strip_comments_and_literals(tex: str) -> str:
    cleaned = LITERAL_ENV_RE.sub("", tex)
    lines = []
    for line in cleaned.splitlines():
        out = []
        escaped = False
        for ch in line:
            if ch == "%" and not escaped:
                break
            out.append(ch)
            escaped = (ch == "\\") and not escaped
        lines.append("".join(out))
    return "\n".join(lines)


def _read_full_tex(main_tex: Path, seen: set[Path] | None = None) -> str:
    seen = seen or set()
    resolved = main_tex.resolve()
    if resolved in seen:
        return ""
    seen.add(resolved)
    text = resolved.read_text(encoding="utf-8", errors="replace")
    stripped = _strip_comments_and_literals(text)

    def _expand(match: re.Match[str]) -> str:
        target = match.group(1).strip()
        candidate = (resolved.parent / target)
        if not candidate.suffix:
            candidate = candidate.with_suffix(".tex")
        if candidate.is_file():
            return _read_full_tex(candidate, seen)
        return match.group(0)

    return INPUT_RE.sub(_expand, stripped)


def _run_capture(cmd: list[str], cwd: Path | None = None, timeout: int = 180) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )


def cmd_doctor(_args: argparse.Namespace) -> int:
    required = ["latexmk", "pdflatex", "bibtex", "pdfinfo", "pdftotext", "pdfimages", "pdffonts", "pdftoppm"]
    optional = ["xelatex", "lualatex", "biber"]
    tools = {name: shutil.which(name) for name in required + optional}
    missing = [name for name in required if not tools[name]]
    report = {
        "ok": not missing,
        "required": {k: tools[k] for k in required},
        "optional": {k: tools[k] for k in optional},
        "missing_required": missing,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


def cmd_init(args: argparse.Namespace) -> int:
    out_dir = _check_writable(args.output_dir)
    if out_dir.exists() and not args.overwrite:
        raise FileExistsError(f"Output directory already exists (use --overwrite): {out_dir}")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    shutil.copytree(TEMPLATE_DIR, out_dir)
    (out_dir / "figures").mkdir(exist_ok=True)
    print(json.dumps({"ok": True, "created": str(out_dir), "main_tex": str(out_dir / "main.tex")}, indent=2))
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    main_tex = args.main_tex.resolve()
    if not main_tex.is_file():
        raise FileNotFoundError(f"TeX file not found: {main_tex}")
    project_dir = _check_writable(main_tex.parent)
    full_tex = _read_full_tex(main_tex)
    if DANGEROUS_TEX_RE.search(full_tex):
        raise ValueError("Forbidden TeX command detected (write18/shellesc/minted/openout).")

    engine_flag = {"pdflatex": "-pdf", "xelatex": "-xelatex", "lualatex": "-lualatex"}[args.engine]
    cmd = ["latexmk", engine_flag, "-interaction=nonstopmode", "-halt-on-error", main_tex.name]
    proc = _run_capture(cmd, cwd=project_dir, timeout=args.timeout)

    log_path = main_tex.with_suffix(".log")
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else ""
    undefined_refs = re.findall(r"LaTeX Warning: Reference `[^']+' on page \d+ undefined.*", log_text)
    undefined_cites = re.findall(r"LaTeX Warning: Citation `[^']+' on page \d+ undefined.*", log_text)
    severe_overfull = [
        m.group(0)
        for m in re.finditer(r"Overfull \\hbox \((\d+(?:\.\d+)?)pt too wide\).*", log_text)
        if float(m.group(1)) > 5.0
    ]

    built_pdf = main_tex.with_suffix(".pdf")
    published = None
    if proc.returncode == 0 and built_pdf.is_file() and args.publish:
        pub_path = _check_writable(args.publish)
        pub_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(built_pdf, pub_path)
        published = str(pub_path)

    report = {
        "ok": proc.returncode == 0 and built_pdf.is_file() and not undefined_refs and not undefined_cites,
        "returncode": proc.returncode,
        "pdf": str(built_pdf) if built_pdf.is_file() else None,
        "published": published,
        "undefined_references": undefined_refs[:20],
        "undefined_citations": undefined_cites[:20],
        "severe_overfull_hbox_gt_5pt": severe_overfull[:20],
    }
    if proc.returncode != 0:
        report["stderr_tail"] = proc.stderr.splitlines()[-25:]
        report["stdout_tail"] = proc.stdout.splitlines()[-25:]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


def _audit_tex_source(main_tex: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    tex = _read_full_tex(main_tex)

    if DANGEROUS_TEX_RE.search(tex):
        errors.append("Forbidden shell-escape or I/O command found in TeX source.")

    docclass = re.search(r"\\documentclass\s*(?:\[([^\]]*)\])?\s*\{([^}]+)\}", tex)
    font_pt = None
    if docclass:
        opts = docclass.group(1) or ""
        pt_match = re.search(r"\b(\d+)pt\b", opts)
        font_pt = int(pt_match.group(1)) if pt_match else 10
        if font_pt < 12:
            errors.append(f"Font size is {font_pt}pt; COMAP MCM/ICM requires at least 12pt readable font.")
    else:
        errors.append("Missing \\documentclass declaration.")

    if r"\setcounter{page}{2}" in tex:
        warnings.append("Manual \\setcounter{page}{2} found; remove it so Summary Sheet overflow is never hidden.")

    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    dup_labels = sorted({l for l in labels if labels.count(l) > 1})
    if dup_labels:
        errors.append(f"Duplicate LaTeX labels: {dup_labels}")

    refs = set()
    for m in re.finditer(r"\\(?:eq|page|auto|c|C)?ref\{([^}]+)\}", tex):
        for item in m.group(1).split(","):
            refs.add(item.strip())

    fig_blocks = re.findall(r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", tex, re.DOTALL)
    tbl_blocks = re.findall(r"\\begin\{table\*?\}(.*?)\\end\{table\*?\}", tex, re.DOTALL)
    for kind, blocks in (("Figure", fig_blocks), ("Table", tbl_blocks)):
        for idx, block in enumerate(blocks, 1):
            if r"\caption" not in block:
                errors.append(f"{kind} #{idx} is missing \\caption.")
            blk_labels = re.findall(r"\\label\{([^}]+)\}", block)
            if not blk_labels:
                errors.append(f"{kind} #{idx} is missing \\label.")
            elif not any(lbl in refs for lbl in blk_labels):
                errors.append(f"{kind} #{idx} label(s) {blk_labels} never referenced via \\ref in text.")

    # Check \includegraphics extensions (no .svg/.eps without shell-escape)
    for img_match in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex):
        img_ref = img_match.group(1).strip()
        if img_ref.lower().endswith((".svg", ".eps")):
            errors.append(f"Unsupported figure format for safe LaTeX compile: {img_ref} (use PDF/PNG).")

    # Check citations against .bib files
    cited_keys: set[str] = set()
    for m in re.finditer(r"\\cite[a-zA-Z*]*(?:\[[^\]]*\])*\{([^}]+)\}", tex):
        for key in m.group(1).split(","):
            if key.strip():
                cited_keys.add(key.strip())

    bib_keys: set[str] = set()
    for bib_file in main_tex.parent.glob("*.bib"):
        bib_txt = bib_file.read_text(encoding="utf-8", errors="replace")
        bib_keys.update(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bib_txt))
    bib_keys.update(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", tex))

    missing_cites = sorted(cited_keys - bib_keys)
    uncited_bib = sorted(bib_keys - cited_keys)
    if missing_cites:
        errors.append(f"Cited keys missing from bibliography: {missing_cites}")
    if uncited_bib:
        warnings.append(f"Bibliography entries never cited in text: {uncited_bib}")

    metrics = {
        "font_pt": font_pt,
        "figures": len(fig_blocks),
        "tables": len(tbl_blocks),
        "cited_keys": len(cited_keys),
        "bib_entries": len(bib_keys),
    }
    return errors, warnings, metrics


def _audit_pdf(pdf_path: Path, max_pages: int, min_dpi: int, allow_placeholders: bool) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    size_mb = pdf_path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_PDF_MB:
        errors.append(f"PDF file size {size_mb:.2f} MB exceeds COMAP {MAX_PDF_MB:.0f} MB limit.")

    info_proc = _run_capture(["pdfinfo", str(pdf_path)])
    info_txt = info_proc.stdout
    pages_m = re.search(r"^Pages:\s+(\d+)", info_txt, re.MULTILINE)
    size_m = re.search(r"^Page size:\s+(.+)", info_txt, re.MULTILINE)
    author_m = re.search(r"^Author:\s*(.*)$", info_txt, re.MULTILINE)
    total_pages = int(pages_m.group(1)) if pages_m else 0
    page_size = size_m.group(1).strip() if size_m else "unknown"
    pdf_author = author_m.group(1).strip() if author_m else ""

    local_user = getpass.getuser()
    if pdf_author and local_user and local_user.lower() in pdf_author.lower():
        errors.append(f"PDF Author metadata leaks local username '{local_user}': {pdf_author}")

    txt_proc = _run_capture(["pdftotext", str(pdf_path), "-"])
    raw_pages = txt_proc.stdout.split("\x0c")
    if raw_pages and not raw_pages[-1].strip():
        raw_pages = raw_pages[:-1]

    ai_start_page = None
    for idx, page_txt in enumerate(raw_pages, start=1):
        lines = [ln.strip() for ln in page_txt.splitlines() if ln.strip()]
        # Detect AI report heading (ignore TOC entry on page 2 which has dotted leaders/page numbers)
        if idx >= 3 and any(AI_REPORT_HEADING_RE.fullmatch(ln) for ln in lines[:5]):
            ai_start_page = idx
            break

    solution_pages = (ai_start_page - 1) if ai_start_page else total_pages
    if solution_pages > max_pages:
        errors.append(
            f"Main solution is {solution_pages} pages (total PDF {total_pages} pages), exceeding MCM/ICM {max_pages}-page hard limit."
        )

    # Check Summary Sheet fits on Page 1
    if raw_pages:
        p1 = raw_pages[0]
        if "Summary" not in p1 and "Abstract" not in p1:
            errors.append("Page 1 does not appear to contain the Summary Sheet.")
        if len(raw_pages) >= 2:
            p2 = raw_pages[1]
            if "Contents" not in p2 and not re.search(r"^\s*1\s+Introduction", p2, re.MULTILINE):
                warnings.append("Page 2 does not start with Contents or Section 1; verify Summary Sheet did not overflow Page 1.")

    # Check running header pagination on Pages 2..solution_pages and AI Report pages
    for idx, page_txt in enumerate(raw_pages, start=1):
        header_match = HEADER_PAGE_RE.search(page_txt)
        if idx == 1 and header_match:
            warnings.append("Page 1 (Summary Sheet) displays a running Page X of Y header.")
        elif 2 <= idx <= solution_pages:
            if not header_match:
                warnings.append(f"Solution page {idx} is missing running header 'Page X of Y'.")
            else:
                cur_s, tot_s = header_match.group(1), header_match.group(2)
                if tot_s == "??":
                    errors.append(f"Page {idx} has unresolved header 'Page {cur_s} of ??'.")
                elif int(tot_s) > max_pages:
                    errors.append(f"Page {idx} header reports '{header_match.group(0)}' (> {max_pages} pages).")
        elif ai_start_page and idx >= ai_start_page and header_match:
            errors.append(
                f"AI Report page {idx} displays running header '{header_match.group(0)}'; use \\pagestyle{{empty}} so AI pages are not numbered against the 25-page limit."
            )

    full_txt = "\n".join(raw_pages)
    cjk_hits = CJK_FULLWIDTH_RE.findall(full_txt)
    if cjk_hits:
        errors.append(f"Found {len(cjk_hits)} CJK/full-width character(s) in PDF text: {''.join(cjk_hits[:10])}")
    unresolved_hits = UNRESOLVED_REF_RE.findall(full_txt)
    if unresolved_hits:
        errors.append(f"Found {len(unresolved_hits)} unresolved reference marker(s) (?? / [?]) in PDF.")
    if not allow_placeholders:
        ph_hits = PLACEHOLDER_RE.findall(full_txt)
        if ph_hits:
            errors.append(f"Found {len(ph_hits)} unfilled placeholder(s) in PDF: {ph_hits[:5]}")
    md_hits = MARKDOWN_RESIDUE_RE.findall(full_txt)
    if md_hits:
        errors.append(f"Found Markdown syntax residue in PDF: {md_hits[:5]}")
    internal_hits = INTERNAL_TERM_RE.findall(full_txt)
    if internal_hits:
        errors.append(f"Found internal skill workflow terms in PDF: {internal_hits[:5]}")

    # Check fonts embedded via pdffonts
    fonts_proc = _run_capture(["pdffonts", str(pdf_path)])
    unembedded_fonts = []
    for line in fonts_proc.stdout.splitlines()[2:]:
        parts = line.split()
        if len(parts) >= 5 and parts[-4] == "no":
            unembedded_fonts.append(parts[0])
    if unembedded_fonts:
        errors.append(f"Unembedded PDF fonts found: {unembedded_fonts}")

    # Check raster image DPI via pdfimages -list
    low_dpi_images = []
    img_proc = _run_capture(["pdfimages", "-list", str(pdf_path)])
    for line in img_proc.stdout.splitlines()[2:]:
        parts = line.split()
        if len(parts) >= 14 and parts[2] == "image":
            try:
                page_no = int(parts[0])
                x_ppi = int(parts[12])
                y_ppi = int(parts[13])
                if min(x_ppi, y_ppi) < min_dpi:
                    low_dpi_images.append({"page": page_no, "x_ppi": x_ppi, "y_ppi": y_ppi})
            except ValueError:
                pass
    if low_dpi_images:
        warnings.append(f"Embedded raster image(s) below {min_dpi} DPI: {low_dpi_images[:10]}")

    metrics = {
        "total_pages": total_pages,
        "solution_pages": solution_pages,
        "ai_report_start_page": ai_start_page,
        "page_size": page_size,
        "file_size_mb": round(size_mb, 3),
        "pdf_author": pdf_author,
        "low_dpi_images": len(low_dpi_images),
    }
    return errors, warnings, metrics


def cmd_audit(args: argparse.Namespace) -> int:
    main_tex = args.main_tex.resolve()
    pdf_path = args.pdf.resolve() if args.pdf else main_tex.with_suffix(".pdf")
    if not main_tex.is_file():
        raise FileNotFoundError(f"TeX file not found: {main_tex}")
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    tex_err, tex_warn, tex_metrics = _audit_tex_source(main_tex)
    pdf_err, pdf_warn, pdf_metrics = _audit_pdf(
        pdf_path,
        max_pages=args.max_pages,
        min_dpi=args.min_image_dpi,
        allow_placeholders=args.allow_placeholders,
    )
    errors = tex_err + pdf_err
    warnings = tex_warn + pdf_warn
    report = {
        "passed": not errors,
        "main_tex": str(main_tex),
        "pdf": str(pdf_path),
        "metrics": {**tex_metrics, **pdf_metrics},
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


def cmd_render(args: argparse.Namespace) -> int:
    pdf_path = args.pdf.resolve()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    out_dir = _check_writable(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["pdftoppm", "-png", "-r", str(args.dpi)]
    if args.first_page:
        cmd += ["-f", str(args.first_page)]
    if args.last_page:
        cmd += ["-l", str(args.last_page)]
    cmd += [str(pdf_path), str(out_dir / "page")]
    proc = _run_capture(cmd)
    images = sorted(str(p) for p in out_dir.glob("page-*.png"))
    print(json.dumps({"ok": proc.returncode == 0, "count": len(images), "images": images}, indent=2))
    return 0 if proc.returncode == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="MCM/ICM LaTeX build and COMAP compliance audit tool")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check installed TeX and Poppler PDF audit tools")

    p_init = sub.add_parser("init", help="Copy the MCM/ICM 12pt LaTeX template into PROJECT_ROOT")
    p_init.add_argument("output_dir", type=Path)
    p_init.add_argument("--overwrite", action="store_true")

    p_build = sub.add_parser("build", help="Compile LaTeX safely with latexmk (no shell-escape)")
    p_build.add_argument("main_tex", type=Path)
    p_build.add_argument("--engine", choices=ENGINES, default="pdflatex")
    p_build.add_argument("--publish", type=Path, help="Copy built PDF to this destination")
    p_build.add_argument("--timeout", type=int, default=180)

    p_audit = sub.add_parser("audit", help="Run COMAP MCM/ICM compliance checks on TeX + PDF")
    p_audit.add_argument("main_tex", type=Path)
    p_audit.add_argument("--pdf", type=Path)
    p_audit.add_argument("--max-pages", type=int, default=MAX_SOLUTION_PAGES)
    p_audit.add_argument("--min-image-dpi", type=int, default=MIN_IMAGE_DPI)
    p_audit.add_argument("--allow-placeholders", action="store_true")

    p_render = sub.add_parser("render", help="Render PDF pages to PNG for visual inspection")
    p_render.add_argument("pdf", type=Path)
    p_render.add_argument("out_dir", type=Path)
    p_render.add_argument("--dpi", type=int, default=150)
    p_render.add_argument("-f", "--first-page", type=int)
    p_render.add_argument("-l", "--last-page", type=int)

    args = parser.parse_args()
    handlers = {
        "doctor": cmd_doctor,
        "init": cmd_init,
        "build": cmd_build,
        "audit": cmd_audit,
        "render": cmd_render,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
