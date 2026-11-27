"""Extract text, tables and numbering from a Word CRF in document order.

Reads .docx directly (no third-party dependencies). Legacy formats (.doc, .rtf, .odt)
are first converted to a temporary .docx copy (the original is never modified) using
LibreOffice if installed, otherwise Microsoft Word on Windows.

Usage:
    python extract_docx.py <crf.docx|.doc|.rtf|.odt> [output.txt] [--keep-docx <path.docx>]

    --keep-docx  also save the converted .docx copy at the given path

Output conventions:
    {Style}         paragraph style name (e.g. {ListParagraph})
    <numN.L>        Word auto-numbered paragraph (numbering id N, level L)
    <TABLE> ... </TABLE>, rows as "R<i>: cell || cell", paragraphs in a cell joined by " // "
    [F0FE]          Wingdings/Symbol glyph (often a checkbox), shown as its char code
    ☐               Word form checkbox
"""
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
CONVERT_EXT = {".doc", ".rtf", ".odt", ".dot", ".wpd"}

WORD_PS1 = r"""
$ErrorActionPreference = 'Stop'
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    $d = $w.Documents.Open([string]$args[0])
    $d.SaveAs2([string]$args[1], 16)
    $d.Close(0)
} finally {
    $w.Quit()
}
"""


def find_soffice():
    for name in ("soffice", "soffice.exe", "libreoffice"):
        p = shutil.which(name)
        if p:
            return p
    for p in (r"C:\Program Files\LibreOffice\program\soffice.exe",
              r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
              "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        if os.path.exists(p):
            return p
    return None


def convert_to_docx(src, tmpdir):
    """Convert a legacy document to .docx inside tmpdir; return the new path."""
    src = os.path.abspath(src)
    out = os.path.join(tmpdir, os.path.splitext(os.path.basename(src))[0] + ".docx")
    errors = []
    soffice = find_soffice()
    if soffice:
        r = subprocess.run([soffice, "--headless", "--convert-to", "docx", "--outdir", tmpdir, src],
                           capture_output=True, text=True, timeout=300)
        if os.path.exists(out):
            return out
        errors.append("LibreOffice: " + (r.stderr or r.stdout).strip())
    if os.name == "nt":
        ps1 = os.path.join(tmpdir, "convert_word.ps1")
        with open(ps1, "w", encoding="utf-8-sig") as f:
            f.write(WORD_PS1)
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                            "-File", ps1, src, out], capture_output=True, text=True, timeout=300)
        if os.path.exists(out):
            return out
        errors.append("Microsoft Word: " + (r.stderr or r.stdout).strip())
    sys.exit("Cannot convert %s to .docx. Install LibreOffice or Microsoft Word, or save it as .docx "
             "manually.\n%s" % (src, "\n".join(errors) or "No converter found."))


def para_text(p):
    out = []
    for el in p.iter():
        if el.tag == W + "t":
            out.append(el.text or "")
        elif el.tag == W + "tab":
            out.append("\t")
        elif el.tag == W + "br":
            out.append(" / ")
        elif el.tag == W + "sym":
            out.append("[" + el.get(W + "char", "") + "]")
        elif el.tag == W + "checkBox":
            out.append("☐")
    text = "".join(out)
    prefix = ""
    ppr = p.find(W + "pPr")
    if ppr is not None:
        style = ppr.find(W + "pStyle")
        if style is not None:
            prefix += "{" + style.get(W + "val") + "}"
        num = ppr.find(W + "numPr")
        if num is not None:
            ilvl = num.find(W + "ilvl")
            nid = num.find(W + "numId")
            prefix += "<num%s.%s>" % (
                nid.get(W + "val") if nid is not None else "",
                ilvl.get(W + "val") if ilvl is not None else "",
            )
    return prefix + text


def walk(el, out, indent=""):
    for child in el:
        if child.tag == W + "p":
            t = para_text(child)
            if t.strip():
                out.append(indent + t)
        elif child.tag == W + "tbl":
            out.append(indent + "<TABLE>")
            for i, tr in enumerate(child.findall(W + "tr")):
                cells = []
                for tc in tr.findall(W + "tc"):
                    parts = [para_text(p) for p in tc.iter(W + "p")]
                    cells.append(" // ".join(x for x in parts if x.strip()))
                out.append(indent + "  R%d: " % i + " || ".join(cells))
            out.append(indent + "</TABLE>")
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            walk(content if content is not None else child, out, indent)


def main():
    args = sys.argv[1:]
    keep = None
    if "--keep-docx" in args:
        i = args.index("--keep-docx")
        keep = args[i + 1]
        del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    src = args[0]
    with tempfile.TemporaryDirectory() as tmpdir:
        if os.path.splitext(src)[1].lower() in CONVERT_EXT:
            src = convert_to_docx(src, tmpdir)
            print("Converted to .docx for reading (original unchanged).", file=sys.stderr)
            if keep:
                shutil.copyfile(src, keep)
        with zipfile.ZipFile(src) as z:
            root = ET.fromstring(z.read("word/document.xml"))
    lines = []
    walk(root.find(W + "body"), lines)
    text = "\n".join(lines) + "\n"
    if len(args) > 1:
        with open(args[1], "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
