"""
Generates backend/ml/datasets/crime_dataset.csv for the Legal Category
Classifier used by the Crime Analyzer. Labels are broad legal-category
groupings (not specific section numbers — those are determined later by
RAG retrieval against the actual BNS/BNSS/BSA text, never guessed by the
classifier itself).
"""
import csv
import random
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import ML_DATASETS_DIR

random.seed(7)

CATEGORY_TEMPLATES = {
    "offence_against_property": [
        "someone broke into my {place} and stole {item}",
        "my {item} was stolen from {place}",
        "a {person} robbed me at {place}",
        "I was burgled while I was away from {place}",
        "someone snatched my {item} on the street",
        "my {item} got looted during {event}",
    ],
    "offence_against_body": [
        "a {person} assaulted me physically at {place}",
        "I was beaten up by a {person}",
        "someone attacked me with a {weapon}",
        "I was seriously injured after a fight at {place}",
        "a {person} tried to kill me",
    ],
    "offence_against_woman": [
        "I am facing harassment from my {person}",
        "my {person} is demanding dowry and torturing me",
        "I was harassed by a {person} at {place}",
        "my {person} subjected me to cruelty",
        "I was stalked by a {person}",
    ],
    "cyber_offence": [
        "someone hacked my {platform} account and stole money",
        "I am being blackmailed with my private photos online",
        "a {person} created a fake profile using my identity",
        "I lost money in an online scam on {platform}",
        "someone is sending me threatening messages on {platform}",
    ],
    "fraud_cheating": [
        "a {person} cheated me out of {amount} rupees",
        "I paid for {item} online but never got it",
        "a fraudulent {person} promised returns and disappeared with my money",
        "I was tricked into signing away my {item}",
    ],
    "contractual_civil_matter": [
        "my employer is not paying my {item}",
        "my landlord is not returning my deposit",
        "I have a dispute over a {document} I signed",
        "my business partner is not honouring our {document}",
        "I want to understand the termination clause in my {document}",
    ],
    "defamation_reputation": [
        "a {person} spread false rumours about me at {place}",
        "someone posted defamatory content about me on {platform}",
        "my reputation was damaged by false statements from a {person}",
    ],
}

FILLERS = {
    "item": ["bike", "phone", "jewellery", "cash", "laptop", "documents", "car", "salary", "provident fund"],
    "place": ["home", "office", "the market", "my apartment", "a parking lot", "the railway station"],
    "person": ["neighbour", "stranger", "colleague", "landlord", "husband", "in-laws", "business partner", "employer"],
    "weapon": ["knife", "stick", "rod", "sharp object"],
    "event": ["a robbery", "a break-in", "a riot", "a protest"],
    "platform": ["Instagram", "WhatsApp", "an online marketplace", "a dating app", "Facebook"],
    "amount": ["10,000", "50,000", "1 lakh", "25,000", "2 lakh"],
    "document": ["rental agreement", "employment contract", "loan agreement", "partnership deed"],
}


def fill(template: str) -> str:
    result = template
    for key, options in FILLERS.items():
        placeholder = "{" + key + "}"
        while placeholder in result:
            result = result.replace(placeholder, random.choice(options), 1)
    return result


def generate(rows_per_category: int = 200) -> list[tuple[str, str]]:
    rows = []
    for category, templates in CATEGORY_TEMPLATES.items():
        seen = set()
        attempts = 0
        while len([r for r in rows if r[1] == category]) < rows_per_category and attempts < rows_per_category * 20:
            attempts += 1
            text = fill(random.choice(templates))
            if text in seen:
                continue
            seen.add(text)
            rows.append((text, category))
    random.shuffle(rows)
    return rows


def main():
    rows = generate(rows_per_category=200)
    out_path = ML_DATASETS_DIR / "crime_dataset.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "legal_category"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    main()
