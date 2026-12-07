import html
import json
from pathlib import Path

nb_path = Path("outputs/html_export/backup_notebook.ipynb")
out_html = Path("outputs/html_export/notebook_outputs.html")

nb = json.loads(nb_path.read_text(encoding="utf-8"))

css = """
body{font-family:Segoe UI,Arial,sans-serif;max-width:1100px;margin:24px auto;padding:0 16px;background:#f8fafc;color:#0f172a}
.cell{background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:14px;margin-bottom:16px}
.md{background:#fffbeb;border-color:#fde68a}
pre{background:#0f172a;color:#e2e8f0;padding:12px;border-radius:6px;overflow-x:auto;font-size:13px;white-space:pre-wrap}
.out{background:#f1f5f9;color:#111827;border:1px solid #cbd5e1;margin-top:8px;border-radius:6px;padding:8px}
.out pre{background:transparent;color:#111827;padding:4px;margin:0}
img{max-width:100%;height:auto;border-radius:4px;margin-top:8px;display:block}
.tag{font-size:12px;color:#475569;margin-bottom:6px;font-weight:600}
"""

parts = [
    "<!doctype html><html><head><meta charset='utf-8'>",
    "<title>Notebook Outputs</title>",
    f"<style>{css}</style></head><body>",
]

for i, cell in enumerate(nb.get("cells", [])):
    ctype = cell.get("cell_type", "")
    src = html.escape("".join(cell.get("source", [])))
    if ctype == "markdown":
        parts.append(f"<div class='cell md'><div class='tag'>Markdown Cell {i}</div><pre>{src}</pre></div>")
    elif ctype == "code":
        out_blocks = []
        for o in cell.get("outputs", []):
            otype = o.get("output_type", "")
            txt = ""
            if otype == "stream":
                txt = "".join(o.get("text", []))
            elif isinstance(o.get("data"), dict) and "text/plain" in o["data"]:
                txt = "".join(o["data"]["text/plain"])
            img_html = ""
            if isinstance(o.get("data"), dict) and "image/png" in o["data"]:
                b64 = o["data"]["image/png"].replace("\n", "")
                img_html = f"<img src='data:image/png;base64,{b64}'/>"
            if txt or img_html:
                txt_part = f"<pre>{html.escape(txt)}</pre>" if txt else ""
                out_blocks.append(f"<div class='out'>{txt_part}{img_html}</div>")
        parts.append(
            f"<div class='cell'><div class='tag'>Code Cell {i}</div><pre>{src}</pre>{''.join(out_blocks)}</div>"
        )

parts.append("</body></html>")
out_html.write_text("".join(parts), encoding="utf-8")
print("HTML saved to:", out_html.resolve())
