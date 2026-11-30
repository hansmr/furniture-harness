"""Convierte ../salidas/guia-montaje.md en ../salidas/guia-montaje.pdf (A4, config formato_hoja.guias).

Uso: python guia_pdf.py
Markdown simple (títulos, párrafos, listas, tablas, imágenes, **negrita**, `código`, enlaces) -> HTML -> PDF con
Chrome/Edge sin interfaz (--headless --print-to-pdf). No requiere paquetes extra.
"""
import html
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.normpath(os.path.join(AQUI, "..", "salidas"))
MD = os.path.join(SAL, "guia-montaje.md")
HTML = os.path.join(SAL, "guia-montaje.html")
PDF = os.path.join(SAL, "guia-montaje.pdf")
NAVEGADORES = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
               r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]

CSS = """
@page { size: A4; margin: 16mm 14mm 16mm 14mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; line-height: 1.4; color: #222; }
h1 { font-size: 20pt; border-bottom: 2px solid #8d6e4c; padding-bottom: 4px; }
h2 { font-size: 15pt; color: #5d4037; margin-top: 18px; page-break-after: avoid; border-bottom: 1px solid #ccc; }
h3 { font-size: 12pt; color: #5d4037; page-break-after: avoid; }
h4 { font-size: 11pt; page-break-after: avoid; }
table { border-collapse: collapse; margin: 6px 0; font-size: 9pt; page-break-inside: avoid; }
th, td { border: 1px solid #999; padding: 3px 6px; vertical-align: top; }
th { background: #f0ebe4; }
img { max-width: 100%; max-height: 165mm; display: block; margin: 6px auto; page-break-inside: avoid; }
code { font-family: Consolas, monospace; font-size: 9.5pt; background: #f4f4f4; padding: 0 2px; }
blockquote { border-left: 4px solid #e65100; margin: 6px 0; padding: 4px 10px; background: #fff3e0; }
li { margin: 2px 0; }
hr { border: none; border-top: 1px solid #ccc; }
"""


def en_linea(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img alt="\1" src="\2">', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\w)", r"<i>\1</i>", t)
    return t


def convertir(md):
    out, lineas, i = [], md.splitlines(), 0
    pila = []   # listas abiertas: (tipo, sangría)

    def cerrar_listas(hasta=-1):
        while pila and pila[-1][1] > hasta:
            out.append(f"</{pila.pop()[0]}>")

    while i < len(lineas):
        l = lineas[i]
        if not l.strip():
            cerrar_listas(); i += 1; continue
        m = re.match(r"^(#{1,6})\s+(.*)", l)
        if m:
            cerrar_listas()
            n = len(m.group(1))
            out.append(f"<h{n}>{en_linea(m.group(2))}</h{n}>"); i += 1; continue
        if l.strip().startswith("|") and i + 1 < len(lineas) and re.match(r"^\s*\|?\s*:?-{2,}", lineas[i + 1]):
            cerrar_listas()
            cab = [c.strip() for c in l.strip().strip("|").split("|")]
            out.append("<table><tr>" + "".join(f"<th>{en_linea(c)}</th>" for c in cab) + "</tr>")
            i += 2
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                cel = [c.strip() for c in lineas[i].strip().strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{en_linea(c)}</td>" for c in cel) + "</tr>")
                i += 1
            out.append("</table>"); continue
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", l):
            cerrar_listas(); out.append("<hr>"); i += 1; continue
        if l.startswith(">"):
            cerrar_listas()
            bloque = []
            while i < len(lineas) and lineas[i].startswith(">"):
                bloque.append(lineas[i][1:].strip()); i += 1
            out.append("<blockquote>" + "<br>".join(en_linea(b) for b in bloque) + "</blockquote>"); continue
        m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)", l)
        if m:
            sang = len(m.group(1).replace("\t", "    "))
            tipo = "ol" if m.group(2)[0].isdigit() else "ul"
            if not pila or sang > pila[-1][1]:
                out.append(f"<{tipo}>"); pila.append((tipo, sang))
            else:
                cerrar_listas(sang)
                if not pila or pila[-1][1] < sang or pila[-1][0] != tipo:
                    if pila and pila[-1][1] == sang:
                        out.append(f"</{pila.pop()[0]}>")
                    out.append(f"<{tipo}>"); pila.append((tipo, sang))
            out.append(f"<li>{en_linea(m.group(3))}</li>"); i += 1; continue
        cerrar_listas()
        par = [l.strip()]
        i += 1
        while i < len(lineas) and lineas[i].strip() and not re.match(r"^(#|\||>|\s*([-*+]|\d+[.)])\s)", lineas[i]):
            par.append(lineas[i].strip()); i += 1
        out.append("<p>" + " ".join(en_linea(p) for p in par) + "</p>")
    cerrar_listas()
    return "\n".join(out)


def main():
    md = open(MD, encoding="utf-8").read()
    doc = (f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Guía de montaje</title>"
           f"<style>{CSS}</style></head><body>{convertir(md)}</body></html>")
    with open(HTML, "w", encoding="utf-8") as f:
        f.write(doc)
    nav = next((n for n in NAVEGADORES if os.path.exists(n)), None)
    if not nav:
        sys.exit("No hay Chrome ni Edge para imprimir el PDF; queda el HTML en " + HTML)
    url = "file:///" + HTML.replace("\\", "/")
    subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", url], check=True, capture_output=True, timeout=180)
    print("ok:", PDF, os.path.getsize(PDF), "bytes")


main()
