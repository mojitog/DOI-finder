import bibtexparser
import requests
import time

INPUT_FILE = "refs.bib"
OUTPUT_FILE = "refs_with_doi.bib"

def find_doi(title):
    url = "https://api.crossref.org/works"
    params = {"query.title": title, "rows": 1}
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        items = data.get("message", {}).get("items", [])
        if items and "DOI" in items[0]:
            return items[0]["DOI"]
    except Exception:
        return None


def main():
    with open(INPUT_FILE, encoding="utf-8") as bibfile:
        bib_database = bibtexparser.load(bibfile)

    for entry in bib_database.entries:
        if "doi" not in entry and "title" in entry:
            print(f"Looking up DOI for: {entry['title']}")
            doi = find_doi(entry["title"])
            if doi:
                entry["doi"] = doi
                print(f"Found DOI: {doi}")
            else:
                print("No DOI found")
            time.sleep(1)  # be nice to Crossref API

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        bibtexparser.dump(bib_database, out)

    print(f"\nDone! Saved updated file as {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
