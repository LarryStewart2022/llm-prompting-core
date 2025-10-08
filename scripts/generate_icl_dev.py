import argparse, json, random, unicodedata
from pathlib import Path

BASE_PAIRS = {
    "France": "Paris",
    "Japan": "Tokyo",
    "Germany": "Berlin",
    "Italy": "Rome",
    "Spain": "Madrid",
    "Portugal": "Lisbon",
    "United Kingdom": "London",
    "Ireland": "Dublin",
    "Netherlands": "Amsterdam",
    "Belgium": "Brussels",
    "Switzerland": "Bern",
    "Austria": "Vienna",
    "Poland": "Warsaw",
    "Czechia": "Prague",
    "Hungary": "Budapest",
    "Greece": "Athens",
    "Turkey": "Ankara",
    "Norway": "Oslo",
    "Sweden": "Stockholm",
    "Finland": "Helsinki",
    "Denmark": "Copenhagen",
    "Iceland": "Reykjavik",
    "Canada": "Ottawa",
    "United States": "Washington",
    "Mexico": "Mexico City",
    "Brazil": "Brasilia",
    "Argentina": "Buenos Aires",
    "Chile": "Santiago",
    "Colombia": "Bogota",
    "Peru": "Lima",
    "Australia": "Canberra",
    "New Zealand": "Wellington",
    "China": "Beijing",
    "South Korea": "Seoul",
    "North Korea": "Pyongyang",
    "India": "New Delhi",
    "Pakistan": "Islamabad",
    "Bangladesh": "Dhaka",
    "Vietnam": "Hanoi",
    "Thailand": "Bangkok",
    "Malaysia": "Kuala Lumpur",
    "Singapore": "Singapore",
    "Philippines": "Manila",
    "Indonesia": "Jakarta",
    "Saudi Arabia": "Riyadh",
    "United Arab Emirates": "Abu Dhabi",
    "Israel": "Jerusalem",
    "Egypt": "Cairo",
    "South Africa": "Pretoria",
    "Nigeria": "Abuja",
    "Kenya": "Nairobi",
    "Ethiopia": "Addis Ababa",
    "Ghana": "Accra",
    "Morocco": "Rabat",
    "Algeria": "Algiers",
    "Tunisia": "Tunis",
    "Cote d'Ivoire": "Yamoussoukro",
    "Côte d’Ivoire": "Yamoussoukro",
    "Congo (Democratic Republic)": "Kinshasa",
}


def variations(country: str) -> list[str]:
    v = [country]
    # casing
    v.append(country.upper())
    v.append(country.lower())
    # trailing/leading spaces
    v.append(country + " ")
    v.append(" " + country)
    # NFC normalization
    v.append(unicodedata.normalize("NFC", country))
    # ASCII fallback
    v.append(unicodedata.normalize("NFKD", country).encode("ascii", "ignore").decode() or country)
    return list(dict.fromkeys(v))  # unique


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--out", default="data/icl/dev.jsonl")
    args = ap.parse_args()

    random.seed(42)
    pairs = list(BASE_PAIRS.items())
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    recs = []
    # Build a pool of candidate inputs with confounders/variations
    pool = []
    for c, cap in pairs:
        for var in variations(c):
            pool.append((var, cap))
        # near-miss variants
        if "," not in c:
            pool.append((c.replace(" ", ""), cap))
        pool.append((c.replace("-", " "), cap))

    # Sample to reach N
    for i in range(args.n):
        country, capital = random.choice(pool)
        recs.append({
            "id": f"ex-{i+1:04d}",
            "input": country,
            "label": capital,
        })

    with open(args.out, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Wrote {len(recs)} examples to {args.out}")


