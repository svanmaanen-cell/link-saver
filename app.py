from flask import Flask, request, redirect, url_for, render_template_string
import json
from pathlib import Path
from datetime import datetime

app = Flask(__name__)
DATA_FILE = Path("links.json")


def load_links():
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_links(links):
    DATA_FILE.write_text(json.dumps(links, indent=2, ensure_ascii=False), encoding="utf-8")


HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Link Saver</title>
  <style>
    body { font-family: -apple-system, system-ui, sans-serif; max-width: 900px; margin: 40px auto; padding: 0 16px; }
    h1 { margin-bottom: 8px; }
    .sub { color: #555; margin-top: 0; }
    form { display: grid; gap: 10px; padding: 16px; border: 1px solid #ddd; border-radius: 12px; }
    input, textarea { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 10px; font-size: 14px; }
    button { padding: 10px 14px; border: 0; border-radius: 10px; font-size: 14px; cursor: pointer; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .links { margin-top: 20px; display: grid; gap: 12px; }
    .card { padding: 14px; border: 1px solid #eee; border-radius: 12px; }
    .meta { color: #666; font-size: 13px; margin-top: 6px; }
    a { text-decoration: none; }
    .topbar { display:flex; gap: 10px; align-items: center; margin: 18px 0; }
    .topbar form { padding: 0; border: 0; display:flex; gap:10px; align-items:center; }
    .topbar input { max-width: 320px; }
  </style>
</head>
<body>
  <h1>Link Saver</h1>
  <p class="sub">Runs locally on your Mac — data saved in <code>links.json</code>.</p>

  <h2>Add a link</h2>
  <form method="post" action="{{ url_for('add') }}">
    <input name="url" placeholder="URL (required)" required>
    <div class="row">
      <input name="title" placeholder="Title (optional)">
      <input name="tags" placeholder="Tags (comma separated)">
    </div>
    <textarea name="note" placeholder="Note (optional)" rows="3"></textarea>
    <button type="submit">Save</button>
  </form>

  <div class="topbar">
    <h2 style="margin:0;">Saved links ({{ links|length }})</h2>
    <form method="get" action="{{ url_for('index') }}">
      <input name="q" value="{{ q }}" placeholder="Search...">
      <button type="submit">Search</button>
      {% if q %}
        <a href="{{ url_for('index') }}">Clear</a>
      {% endif %}
    </form>
  </div>

  <div class="links">
    {% for link in links %}
      <div class="card">
        <div><strong>{{ link.title or "Untitled" }}</strong></div>
        <div><a href="{{ link.url }}" target="_blank">{{ link.url }}</a></div>
        <div class="meta">
          Tags: {{ (link.tags|join(", ")) if link.tags else "-" }} · Added: {{ link.added_at }}
        </div>
        {% if link.note %}
          <div class="meta">Note: {{ link.note }}</div>
        {% endif %}
      </div>
    {% else %}
      <div class="card">No links yet — add one above 👆</div>
    {% endfor %}
  </div>
</body>
</html>
"""


@app.get("/")
def index():
    q = (request.args.get("q") or "").strip()
    links = load_links()

    # newest first
    links = list(reversed(links))

    if q:
        ql = q.lower()
        filtered = []
        for link in links:
            haystack = " ".join([
                link.get("url", ""),
                link.get("title", ""),
                " ".join(link.get("tags", [])),
                link.get("note", ""),
            ]).lower()
            if ql in haystack:
                filtered.append(link)
        links = filtered

    return render_template_string(HTML, links=links, q=q)


@app.post("/add")
def add():
    url = (request.form.get("url") or "").strip()
    title = (request.form.get("title") or "").strip()
    tags_raw = (request.form.get("tags") or "").strip()
    note = (request.form.get("note") or "").strip()

    tags = [t.strip() for t in tags_raw.split(",") if t.strip()]

    links = load_links()
    links.append({
        "url": url,
        "title": title,
        "tags": tags,
        "note": note,
        "added_at": datetime.now().isoformat(timespec="seconds"),
    })
    save_links(links)
    return redirect(url_for("index"))


if __name__ == "__main__":
    # host=127.0.0.1 means: only your own computer can access it
    app.run(host="127.0.0.1", port=5000, debug=True)
