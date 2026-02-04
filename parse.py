import csv
import re
from bs4 import BeautifulSoup

IN_HTML = "cs2_reviews.html"
OUT_CSV = "reviews.csv"
OUT_TSV = "reviews.tsv"


def clean_text(text):
    return " ".join(text.split())


def extract_int(s):
    m = re.search(r"([\d,]+)", s)
    if not m:
        return None
    return int(m.group(1).replace(",", ""))


def extract_float(s):
    m = re.search(r"([\d.,]+)", s)
    if not m:
        return None
    return float(m.group(1).replace(",", ""))


def parse_reviews(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for card in soup.select("div.apphub_Card"):
        title_el = card.select_one(".reviewInfo .title")
        if not title_el:
            continue
        title_text = title_el.get_text(" ", strip=True).lower()
        if "не рекомендую" in title_text:
            recommended = 0
        elif "рекомендую" in title_text:
            recommended = 1
        else:
            continue
        hours_el = card.select_one(".reviewInfo .hours")
        hours = None
        if hours_el:
            hours = extract_float(hours_el.get_text(" ", strip=True))
        helpful = None
        funny = None
        found_el = card.select_one(".found_helpful")
        if found_el:
            found_text = found_el.get_text(" ", strip=True)

            m1 = re.search(r"Пользователей.*полезным:\s*([\d,]+)", found_text)
            if m1: helpful = extract_int(m1.group(1))

            m2 = re.search(r"Пользователей.*забавным:\s*([\d,]+)", found_text)
            if m2: funny = extract_int(m2.group(1))
        text_el = card.select_one(".apphub_CardTextContent")
        if not text_el:
            continue
        date_el = text_el.select_one(".date_posted")
        date = None
        if date_el:
            date = date_el.get_text(" ", strip=True).replace("Опубликовано:", "").strip()
            date_el.extract()
        text = clean_text(text_el.get_text(" ", strip=True))

        if not text or len(text) < 2:
            continue

        out.append({
            "recommended": recommended,
            "hours": hours,
            "helpful": helpful,
            "funny": funny,
            "date": date,
            "text": text
        })

    return out


def main():
    with open(IN_HTML, "r", encoding="utf-8") as f:
        html = f.read()

    rows = parse_reviews(html)

    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["recommended", "hours", "helpful", "funny", "date", "text"])
        w.writeheader()
        for r in rows:
            w.writerow(r)

    with open(OUT_TSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["recommended", "hours", "helpful", "funny", "date", "text"], delimiter="\t")
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    print("Parsed:", len(rows), "reviews")
    print("Saved CSV:", OUT_CSV)
    print("Saved TSV:", OUT_TSV)


if __name__ == "__main__":
    main()
