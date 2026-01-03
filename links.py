import json
import sys
from pathlib import Path
from datetime import datetime

DATA_FILE = Path("links.json")


def load_links():
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print("⚠️ links.json is corrupted. Fix or delete it and try again.")
        sys.exit(1)


def save_links(links):
    DATA_FILE.write_text(json.dumps(links, indent=2, ensure_ascii=False), encoding="utf-8")


def prompt(text):
    return input(text).strip()


def cmd_add():
    url = prompt("URL: ")
    title = prompt("Title (optional): ")
    tags = prompt("Tags (comma separated, optional): ")
    note = prompt("Note (optional): ")

    link = {
        "url": url,
        "title": title,
        "tags": [t.strip() for t in tags.split(",") if t.strip()],
        "note": note,
        "added_at": datetime.now().isoformat(timespec="seconds"),
    }

    links = load_links()
    links.append(link)
    save_links(links)
    print("✅ Saved.")


def cmd_list():
    links = load_links()
    if not links:
        print("No links saved yet. Try: python links.py add")
        return

    for i, link in enumerate(links, start=1):
        tags = ", ".join(link["tags"]) if link["tags"] else "-"
        title = link["title"] or "-"
        note = link["note"] or "-"
        print(f"\n{i}. {title}")
        print(f"   URL:  {link['url']}")
        print(f"   Tags: {tags}")
        print(f"   Note: {note}")
        print(f"   Added: {link['added_at']}")


def cmd_search(keyword):
    links = load_links()
    keyword_lower = keyword.lower()

    results = []
    for link in links:
        haystack = " ".join([
            link.get("url", ""),
            link.get("title", ""),
            " ".join(link.get("tags", [])),
            link.get("note", ""),
        ]).lower()

        if keyword_lower in haystack:
            results.append(link)

    if not results:
        print(f'No results for "{keyword}".')
        return

    print(f'Found {len(results)} result(s) for "{keyword}":')
    for i, link in enumerate(results, start=1):
        tags = ", ".join(link["tags"]) if link["tags"] else "-"
        title = link["title"] or "-"
        print(f"\n{i}. {title} ({tags})")
        print(f"   {link['url']}")


def print_help():
    print(
        "\nLink Saver (local)\n"
        "Usage:\n"
        "  python links.py add\n"
        "  python links.py list\n"
        "  python links.py search <keyword>\n"
    )


def main():
    if len(sys.argv) < 2:
        print_help()
        return

    cmd = sys.argv[1].lower()

    if cmd == "add":
        cmd_add()
    elif cmd == "list":
        cmd_list()
    elif cmd == "search":
        if len(sys.argv) < 3:
            print("Please provide a keyword. Example: python links.py search bali")
            return
        cmd_search(" ".join(sys.argv[2:]))
    else:
        print_help()


if __name__ == "__main__":
    main()

