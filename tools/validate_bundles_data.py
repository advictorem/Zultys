#!/usr/bin/env python3
"""Check tools/bundles-data.json against the two proposal PDFs.

Usage: python3 tools/validate_bundles_data.py <classic.pdf> <enhanced.pdf>

Reads every table row from each PDF by position (feature name on the left,
three package columns on the right) and compares it, in order, with the
JSON: feature names, the marker in each package column ('•', '$', blank,
with any footnote asterisks), package names and footnote text. Exits 1 on
any difference. The PDFs are not kept in the repository.
"""
import json, os, re, sys
import pdfplumber

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {"UserOptions", "FEATURES", "CLASSIC"}


def pdf_rows(path):
    out, text = [], []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text.append(page.extract_text() or "")
            words = page.extract_words(x_tolerance=1.5, y_tolerance=2)
            width, rows = page.width, []
            for w in sorted(words, key=lambda w: ((w["top"] + w["bottom"]) / 2, w["x0"])):
                yc = (w["top"] + w["bottom"]) / 2
                for r in rows:
                    if abs(r["y"] - yc) < 5:
                        r["w"].append(w)
                        break
                else:
                    rows.append({"y": yc, "w": [w]})
            for r in rows:
                ws = sorted(r["w"], key=lambda w: w["x0"])
                name = "".join(w["text"] for w in ws if w["x0"] < width * 0.44)
                cells = ["", "", ""]
                for w in ws:
                    xc = (w["x0"] + w["x1"]) / 2
                    if xc >= width * 0.44:
                        cells[0 if xc < width * 0.56 else (1 if xc < width * 0.70 else 2)] += w["text"]
                out.append((name, cells))
    return out, re.sub(r"\s+", "", " ".join(text))


def main():
    data = json.load(open(os.path.join(HERE, "bundles-data.json"), encoding="utf-8"))
    problems = []
    for family, pdf in zip(data["families"], sys.argv[1:3]):
        rows, flat = pdf_rows(pdf)
        marker = re.compile(r"^(•\**|\$)?$")
        source = [(n, c) for n, c in rows
                  if n and n not in SKIP and not n.startswith("*") and all(marker.match(x) for x in c)]
        ours = [(re.sub(r"\s+", "", f["name"] + f["note"]), f["cells"])
                for cat in family["categories"] for f in cat["features"]]
        if len(source) != len(ours):
            problems.append(f"{family['id']}: {len(source)} rows in PDF, {len(ours)} in JSON")
        for i, (s, o) in enumerate(zip(source, ours)):
            if s[0] != o[0] or s[1] != o[1]:
                problems.append(f"{family['id']} row {i + 1}: PDF {s} vs JSON {o}")
        # Package names: the FEATURES header row plus the line under it, per column.
        i = next(k for k, (n, _) in enumerate(rows) if n == "FEATURES")
        heads = ["".join(col) for col in zip(rows[i][1], rows[i + 1][1])]
        want_heads = [re.sub(r"\s+", "", p).upper() for p in family["packages"]]
        if heads != want_heads:
            problems.append(f"{family['id']}: package names {heads} vs JSON {want_heads}")
        for cat in family["categories"]:
            if re.sub(r"\s+", "", cat["name"]) not in flat:
                problems.append(f"{family['id']}: category '{cat['name']}' not found in PDF")
        # Footnotes: the PDF's "ff" ligature does not extract, so compare without "ff".
        squash = lambda t: re.sub(r"[^\x21-\x7e]", "", t).replace("ff", "")
        for note in family["footnotes"]:
            if squash(note["mark"] + note["text"]) not in squash(flat):
                problems.append(f"{family['id']}: footnote {note['mark']} text differs from PDF")
        print(f"{family['id']}: {len(ours)} features, {len(family['footnotes'])} footnotes checked")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("OK: JSON matches both PDFs")


if __name__ == "__main__":
    main()
