"""Renderiza informe-final.md a HTML imprimible (A4) para convertir a PDF."""

from __future__ import annotations

from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SRC = HERE / "informe-final.md"
OUT = HERE / "informe-final.html"


CSS = """
@page { size: A4; margin: 1.8cm 2cm; @bottom-center { content: counter(page); font-family: Georgia, serif; font-size: 9pt; color: #666; } }
html { font-size: 10.5pt; }
body { font-family: Georgia, serif; color: #1a1a1a; line-height: 1.45; max-width: 17cm; margin: 0 auto; }
h1 { font-family: Inter, system-ui, sans-serif; color: #1f4e79; font-size: 18pt; border-bottom: 2px solid #1f4e79; padding-bottom: 6px; margin-top: 28px; page-break-after: avoid; }
h2 { font-family: Inter, system-ui, sans-serif; color: #1f4e79; font-size: 13pt; margin-top: 20px; page-break-after: avoid; }
h3 { font-family: Inter, system-ui, sans-serif; color: #2e75b6; font-size: 11pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; margin: 10px 0; page-break-inside: avoid; }
th, td { border: 1px solid #ccc; padding: 6px 8px; text-align: left; }
th { background: #f2f6fb; color: #1f4e79; font-family: Inter, sans-serif; }
code { background: #f4f4f4; padding: 1px 4px; border-radius: 3px; font-size: 9pt; }
p { text-align: justify; }
blockquote { border-left: 3px solid #f5b041; padding-left: 12px; color: #555; font-style: italic; margin: 12px 0; }
ul, ol { padding-left: 22px; }
li { margin: 3px 0; }
hr { border: none; border-top: 1px solid #ccc; margin: 18px 0; }
.portada { text-align: center; padding: 80px 0 30px; page-break-after: always; }
.portada h1 { border: none; font-size: 22pt; margin-top: 40px; }
.portada .sub { color: #666; font-size: 12pt; font-style: italic; }
"""

PORTADA = """
<div class="portada">
<div style="color:#1f4e79;letter-spacing:0.14em;font-weight:700;font-family:Inter,sans-serif;font-size:10pt;">GLOBAL INSIGHTS ANALYTICS · UNIDAD RETAIL</div>
<h1>EverMart Online · Informe Ejecutivo 2024</h1>
<div class="sub">Trabajo Final · Visualización Avanzada de Datos C2</div>
<p style="margin-top:80px;font-size:12pt;"><b>Jhon Alexander Mosquera Vanegas</b><br><b>Jhon Alexis Santa Barrero</b><br><b>Jorge Andres Gualdron Garcia</b><br><b>Maria Alejandra Salazar Henao</b></p>
<p style="font-size:11pt;">Universidad de Cataluña</p>
<p style="color:#666;font-size:10pt;">20 de abril de 2026</p>
</div>
"""


def build() -> Path:
    md_text = SRC.read_text(encoding="utf-8")
    if md_text.startswith("---"):
        _, _, md_text = md_text.split("---", 2)

    html_body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
    )

    html = (
        "<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>"
        "<title>Informe · EverMart Online</title>"
        f"<style>{CSS}</style></head><body>{PORTADA}{html_body}</body></html>"
    )
    OUT.write_text(html, encoding="utf-8")
    return OUT


if __name__ == "__main__":
    out = build()
    print(f"HTML escrito: {out} ({out.stat().st_size:,} bytes)")
    print("Abrir en navegador y usar Ctrl+P → 'Guardar como PDF'.")
