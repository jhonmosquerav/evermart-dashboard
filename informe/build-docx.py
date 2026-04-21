"""Genera informe-final.docx usando la plantilla de membrete oficial Jhon Mosquera.

Patrón: desempaquetar plantilla, reemplazar sólo word/document.xml con un body
construido desde informe-final.md, reempaquetar con separadores forward-slash.
Preserva headers, styles, theme y media de la plantilla intactos.
"""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

HERE = Path(__file__).resolve().parent
TEMPLATE = Path(r"C:\dragon\00_meta\templates\papeleria\hoja-membrete-jhon-mosquera.docx")
SRC_MD = HERE / "informe-final.md"
OUT_DOCX = HERE / "informe-final.docx"

NS_W = "xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\""

# ---------------------------------------------------------------------------
# Helpers para emitir XML de Word
# ---------------------------------------------------------------------------


def _esc(text: str) -> str:
    return xml_escape(text, {'"': "&quot;"})


def _runs_from_inline(text: str) -> str:
    """Convierte inline markdown (**bold**, *italic*, `code`) a runs w:r."""
    parts: list[tuple[str, str]] = []  # (kind, content) where kind in plain/bold/italic/code
    i = 0
    n = len(text)
    while i < n:
        if text.startswith("**", i):
            j = text.find("**", i + 2)
            if j == -1:
                parts.append(("plain", text[i:]))
                break
            parts.append(("bold", text[i + 2 : j]))
            i = j + 2
        elif text.startswith("`", i):
            j = text.find("`", i + 1)
            if j == -1:
                parts.append(("plain", text[i:]))
                break
            parts.append(("code", text[i + 1 : j]))
            i = j + 1
        elif text.startswith("*", i) and i + 1 < n and text[i + 1] != " ":
            j = text.find("*", i + 1)
            if j == -1:
                parts.append(("plain", text[i:]))
                break
            parts.append(("italic", text[i + 1 : j]))
            i = j + 1
        else:
            j = i
            while j < n and text[j] not in "*`":
                j += 1
            parts.append(("plain", text[i:j]))
            i = j

    runs_xml: list[str] = []
    for kind, content in parts:
        if not content:
            continue
        if kind == "bold":
            rpr = "<w:rPr><w:b/><w:lang w:val=\"es-CO\"/></w:rPr>"
        elif kind == "italic":
            rpr = "<w:rPr><w:i/><w:lang w:val=\"es-CO\"/></w:rPr>"
        elif kind == "code":
            rpr = "<w:rPr><w:rFonts w:ascii=\"Consolas\" w:hAnsi=\"Consolas\"/><w:lang w:val=\"es-CO\"/></w:rPr>"
        else:
            rpr = "<w:rPr><w:lang w:val=\"es-CO\"/></w:rPr>"
        runs_xml.append(
            f"<w:r>{rpr}<w:t xml:space=\"preserve\">{_esc(content)}</w:t></w:r>"
        )
    return "".join(runs_xml)


def p_paragraph(text: str, *, justify: bool = True) -> str:
    jc = "<w:jc w:val=\"both\"/>" if justify else ""
    return (
        f"<w:p><w:pPr>{jc}<w:rPr><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        f"{_runs_from_inline(text)}</w:p>"
    )


def p_heading(text: str, level: int, *, center: bool = False) -> str:
    style = {1: "Ttulo1", 2: "Ttulo2", 3: "Ttulo3"}[level]
    jc = "<w:jc w:val=\"center\"/>" if center else ""
    return (
        f"<w:p><w:pPr><w:pStyle w:val=\"{style}\"/>{jc}"
        f"<w:rPr><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        f"<w:r><w:rPr><w:lang w:val=\"es-CO\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{_esc(text)}</w:t></w:r></w:p>"
    )


def p_center_bold(text: str) -> str:
    return (
        "<w:p><w:pPr><w:jc w:val=\"center\"/>"
        "<w:rPr><w:b/><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        f"<w:r><w:rPr><w:b/><w:lang w:val=\"es-CO\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{_esc(text)}</w:t></w:r></w:p>"
    )


def p_center(text: str) -> str:
    return (
        "<w:p><w:pPr><w:jc w:val=\"center\"/>"
        "<w:rPr><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        f"<w:r><w:rPr><w:lang w:val=\"es-CO\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{_esc(text)}</w:t></w:r></w:p>"
    )


def p_blockquote(text: str) -> str:
    return (
        "<w:p><w:pPr><w:ind w:left=\"567\" w:right=\"567\"/>"
        "<w:jc w:val=\"both\"/>"
        "<w:rPr><w:i/><w:color w:val=\"555555\"/><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        f"<w:r><w:rPr><w:i/><w:color w:val=\"555555\"/><w:lang w:val=\"es-CO\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{_esc(text)}</w:t></w:r></w:p>"
    )


def p_bullet(text: str) -> str:
    """Bullet simple usando indent + bullet char (evita depender de numbering.xml)."""
    return (
        "<w:p><w:pPr><w:ind w:left=\"567\" w:hanging=\"283\"/>"
        "<w:jc w:val=\"both\"/>"
        "<w:rPr><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        "<w:r><w:rPr><w:lang w:val=\"es-CO\"/></w:rPr><w:t xml:space=\"preserve\">• </w:t></w:r>"
        f"{_runs_from_inline(text)}</w:p>"
    )


def p_numbered(text: str, n: int) -> str:
    return (
        "<w:p><w:pPr><w:ind w:left=\"567\" w:hanging=\"283\"/>"
        "<w:jc w:val=\"both\"/>"
        "<w:rPr><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        f"<w:r><w:rPr><w:b/><w:lang w:val=\"es-CO\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{n}. </w:t></w:r>"
        f"{_runs_from_inline(text)}</w:p>"
    )


def p_spacer() -> str:
    return "<w:p><w:pPr><w:rPr><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr></w:p>"


def _table_cell(text: str, *, header: bool = False, width: int = 2000) -> str:
    rpr = "<w:b/>" if header else ""
    shading = "<w:shd w:val=\"clear\" w:color=\"auto\" w:fill=\"D9E2F3\"/>" if header else ""
    return (
        f"<w:tc><w:tcPr><w:tcW w:w=\"{width}\" w:type=\"dxa\"/>{shading}</w:tcPr>"
        f"<w:p><w:pPr><w:rPr><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
        f"<w:r><w:rPr>{rpr}<w:lang w:val=\"es-CO\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{_esc(text)}</w:t></w:r></w:p></w:tc>"
    )


def p_table(headers: list[str], rows: list[list[str]]) -> str:
    total_width = 9000  # dxa
    col_width = total_width // len(headers)
    header_cells = "".join(_table_cell(h, header=True, width=col_width) for h in headers)
    body_rows = []
    for row in rows:
        cells = "".join(_table_cell(c, width=col_width) for c in row)
        body_rows.append(f"<w:tr>{cells}</w:tr>")
    return (
        "<w:tbl>"
        "<w:tblPr><w:tblStyle w:val=\"TableGrid\"/>"
        f"<w:tblW w:w=\"{total_width}\" w:type=\"dxa\"/>"
        "<w:tblBorders>"
        "<w:top w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"auto\"/>"
        "<w:left w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"auto\"/>"
        "<w:bottom w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"auto\"/>"
        "<w:right w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"auto\"/>"
        "<w:insideH w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"auto\"/>"
        "<w:insideV w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"auto\"/>"
        "</w:tblBorders>"
        "<w:tblLook w:val=\"04A0\"/></w:tblPr>"
        "<w:tblGrid>" + "".join(f"<w:gridCol w:w=\"{col_width}\"/>" for _ in headers) + "</w:tblGrid>"
        f"<w:tr>{header_cells}</w:tr>"
        + "".join(body_rows)
        + "</w:tbl>"
        + p_spacer()
    )


# ---------------------------------------------------------------------------
# Parser del markdown a elementos docx
# ---------------------------------------------------------------------------


def md_to_docx_body(md: str) -> str:
    # Strip frontmatter
    if md.startswith("---"):
        end = md.find("---", 3)
        md = md[end + 3 :].lstrip()

    out: list[str] = []
    lines = md.split("\n")
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i].rstrip()

        # Skip empty
        if not line.strip():
            i += 1
            continue

        # Horizontal rule
        if line.strip() == "---":
            out.append(p_spacer())
            i += 1
            continue

        # Headings
        m = re.match(r"^(#{1,3})\s+(.+)$", line)
        if m:
            level = len(m.group(1))
            out.append(p_heading(m.group(2).strip(), level))
            i += 1
            continue

        # Blockquote (single or multi-line)
        if line.startswith(">"):
            buf = [line.lstrip("> ").rstrip()]
            i += 1
            while i < n and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip())
                i += 1
            out.append(p_blockquote(" ".join(buf)))
            continue

        # Table (markdown pipe table)
        if line.startswith("|"):
            headers = [c.strip() for c in line.strip("|").split("|")]
            i += 1
            # Separator row
            if i < n and re.match(r"^\|[\s\-:|]+\|\s*$", lines[i]):
                i += 1
            rows: list[list[str]] = []
            while i < n and lines[i].startswith("|"):
                row = [c.strip() for c in lines[i].strip("|").split("|")]
                # Strip markdown emphasis from cells for docx simplicity
                row = [re.sub(r"\*\*|_|\*", "", c) for c in row]
                rows.append(row)
                i += 1
            out.append(p_table(headers, rows))
            continue

        # Bullet list
        m = re.match(r"^[-*]\s+(.+)$", line)
        if m:
            while i < n:
                m2 = re.match(r"^[-*]\s+(.+)$", lines[i].rstrip())
                if not m2:
                    break
                out.append(p_bullet(m2.group(1).strip()))
                i += 1
            continue

        # Numbered list
        m = re.match(r"^(\d+)\.\s+(.+)$", line)
        if m:
            while i < n:
                m2 = re.match(r"^(\d+)\.\s+(.+)$", lines[i].rstrip())
                if not m2:
                    break
                out.append(p_numbered(m2.group(2).strip(), int(m2.group(1))))
                i += 1
            continue

        # Italic standalone line (cierre del informe)
        if line.startswith("*") and line.endswith("*") and line.count("*") == 2:
            out.append(
                "<w:p><w:pPr><w:jc w:val=\"center\"/>"
                "<w:rPr><w:i/><w:color w:val=\"666666\"/><w:sz w:val=\"18\"/><w:lang w:val=\"es-CO\"/></w:rPr></w:pPr>"
                f"<w:r><w:rPr><w:i/><w:color w:val=\"666666\"/><w:sz w:val=\"18\"/><w:lang w:val=\"es-CO\"/></w:rPr>"
                f"<w:t xml:space=\"preserve\">{_esc(line.strip('*'))}</w:t></w:r></w:p>"
            )
            i += 1
            continue

        # Default: paragraph (maybe multi-line)
        buf = [line]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#{1,3}\s|>|\||[-*]\s|\d+\.\s|---$)", lines[i].lstrip()):
            buf.append(lines[i].rstrip())
            i += 1
        out.append(p_paragraph(" ".join(buf)))

    return "".join(out)


# ---------------------------------------------------------------------------
# Portada personalizada (reemplaza al primer bloque del md)
# ---------------------------------------------------------------------------


def portada_xml() -> str:
    return "".join([
        p_heading("EverMart Online", 1, center=True),
        p_heading(
            "Global Insights Analytics · Unidad Retail · Informe Ejecutivo 2024",
            2,
            center=True,
        ),
        p_center_bold("Trabajo Final · Visualización Avanzada de Datos C2"),
        p_center("Universidad de Cataluña · 2026"),
        p_spacer(),
        p_center_bold("Autores"),
        p_center("Jhon Alexander Mosquera Vanegas"),
        p_center("Jhon Alexis Santa Barrero"),
        p_center("Jorge Andres Gualdron Garcia"),
        p_center("Maria Alejandra Salazar Henao"),
        p_spacer(),
        p_center("20 de abril de 2026"),
        p_spacer(),
        p_spacer(),
    ])


# ---------------------------------------------------------------------------
# Pipeline principal
# ---------------------------------------------------------------------------


def build() -> Path:
    md_text = SRC_MD.read_text(encoding="utf-8")
    body_xml = portada_xml() + md_to_docx_body(md_text)

    # Leer document.xml de la plantilla para capturar el header XML (namespaces) y sectPr
    with zipfile.ZipFile(TEMPLATE, "r") as tpl:
        tpl_doc = tpl.read("word/document.xml").decode("utf-8")

    # Header: todo hasta <w:body>  (incluye <w:document ...>)
    body_start = tpl_doc.find("<w:body>") + len("<w:body>")
    header = tpl_doc[:body_start]

    # sectPr: desde <w:sectPr hasta </w:sectPr>
    sec_start = tpl_doc.rfind("<w:sectPr")
    sec_end = tpl_doc.find("</w:sectPr>") + len("</w:sectPr>")
    sect_pr = tpl_doc[sec_start:sec_end]

    new_doc = f"{header}{body_xml}{sect_pr}</w:body></w:document>"

    # Construir docx: copiar plantilla y reemplazar document.xml
    OUT_DOCX.unlink(missing_ok=True)
    with zipfile.ZipFile(TEMPLATE, "r") as tpl, zipfile.ZipFile(
        OUT_DOCX, "w", zipfile.ZIP_DEFLATED
    ) as out:
        for item in tpl.infolist():
            arcname = item.filename.replace("\\", "/")
            if arcname == "word/document.xml":
                out.writestr(arcname, new_doc)
            else:
                out.writestr(arcname, tpl.read(item.filename))

    return OUT_DOCX


if __name__ == "__main__":
    out = build()
    size_kb = out.stat().st_size / 1024
    print(f"Generado: {out}")
    print(f"Tamaño: {size_kb:.1f} KB")
