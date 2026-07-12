"""
Generates backend/ml/datasets/intent_dataset.csv — a labeled dataset for
training the intent classifier, built from templated combinations of
subjects/verbs/objects per intent so the corpus has realistic lexical
variety (not just a handful of hand-typed rows repeated).

Intents cover the core things LexAI's chatbot needs to route:
  - theft_property        - fraud_cheating         - salary_employment_dispute
  - contract_query         - domestic_violence      - assault_injury
  - cybercrime_online      - tenant_landlord_dispute - defamation
  - general_legal_info     - greeting                - other_unclear
"""
import csv
import random
import sys
from itertools import product
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import ML_DATASETS_DIR

random.seed(42)

TEMPLATES: dict[str, list[str]] = {
    "theft_property": [
        "my {item} was stolen from {place}",
        "someone stole my {item}",
        "a {person} took my {item} without permission",
        "I found my {item} missing after {event}",
        "my {item} got stolen while I was at {place}",
        "somebody broke into my {place} and took my {item}",
        "my {person} stole {item} from our house",
        "I think my {item} was stolen at {place}",
    ],
    "fraud_cheating": [
        "I got cheated by a {person} online",
        "someone scammed me on {platform}",
        "I paid money for {item} but never received it",
        "a fake {person} took my money and disappeared",
        "I was defrauded during an online {event}",
        "a fraudulent {person} promised me {item} and cheated me",
        "I lost money in an online investment scam",
        "I was tricked into transferring money to a fake {person}",
    ],
    "salary_employment_dispute": [
        "my company is not paying my salary",
        "my employer has not paid me for {event}",
        "I was fired without notice from my {job}",
        "my boss is withholding my {item}",
        "I did not get my full and final settlement after resigning",
        "my company terminated me without any reason",
        "I am not being paid overtime for my {job}",
        "my employer is not giving my provident fund",
    ],
    "contract_query": [
        "can you explain this {document}",
        "I signed a {document} and want to understand a clause",
        "what does this {document} mean",
        "I need help reviewing my {document}",
        "is this clause in my {document} legal",
        "my {document} has a termination clause I don't understand",
        "what happens if I break my {document}",
        "please explain the terms of this {document}",
    ],
    "domestic_violence": [
        "my {person} is abusing me at home",
        "I am facing cruelty from my {person}",
        "my {person} is harassing me for dowry",
        "I need help against domestic violence from my {person}",
        "my {person} threatened to hurt me",
        "I am being subjected to cruelty by my in-laws",
    ],
    "assault_injury": [
        "someone assaulted me at {place}",
        "I was beaten up by a {person}",
        "a {person} attacked me with a weapon",
        "I got hurt because a {person} hit me at {place}",
        "someone injured me during a fight at {place}",
    ],
    "cybercrime_online": [
        "someone hacked my {platform} account",
        "my photos were leaked on {platform}",
        "I am being blackmailed online",
        "someone created a fake profile using my photos",
        "I received threatening messages on {platform}",
        "my identity was stolen online",
        "someone is harassing me on social media",
    ],
    "tenant_landlord_dispute": [
        "my landlord is not returning my deposit",
        "my {person} wants to evict me without notice",
        "my landlord entered my house without permission",
        "I have a dispute with my {person} over rent",
        "my landlord is not doing repairs in the {place}",
    ],
    "defamation": [
        "someone posted false things about me on {platform}",
        "a {person} is spreading lies about me",
        "my reputation was damaged by a false statement",
        "someone defamed me publicly at {place}",
    ],
    "general_legal_info": [
        "what is section {number} about",
        "explain {act_name} to me",
        "what does the law say about {topic}",
        "what are my rights regarding {topic}",
        "how does {topic} work legally in India",
    ],
    "greeting": [
        "hi", "hello", "hey there", "good morning", "namaste",
        "hi, I need some help", "hello, are you there",
    ],
    "other_unclear": [
        "I don't know what to do",
        "something happened and I'm confused",
        "can you help me with a problem",
        "I have an issue but not sure how to explain it",
        "what should I do next",
    ],
}

FILLERS = {
    "item": ["bike", "phone", "laptop", "wallet", "jewellery", "car", "documents", "cash", "gold chain", "watch"],
    "place": ["home", "office", "the market", "a parking lot", "the railway station", "my apartment", "a shop"],
    "person": ["neighbour", "colleague", "landlord", "business partner", "stranger", "relative", "friend", "husband", "wife", "employer"],
    "event": ["a trip", "a festival", "a wedding", "work", "college", "a delivery"],
    "platform": ["Instagram", "WhatsApp", "Facebook", "an online marketplace", "a dating app", "a shopping website"],
    "job": ["job", "contract role", "position", "internship"],
    "document": ["NDA", "rental agreement", "employment contract", "loan agreement", "partnership deed", "sale deed"],
    "number": ["302", "420", "375", "34", "63", "103"],
    "act_name": ["the Bharatiya Nyaya Sanhita", "the evidence law", "the criminal procedure law"],
    "topic": ["consumer rights", "property inheritance", "divorce", "bail", "cyber fraud", "employment termination"],
}


def fill_template(template: str) -> str:
    result = template
    for key, options in FILLERS.items():
        placeholder = "{" + key + "}"
        while placeholder in result:
            result = result.replace(placeholder, random.choice(options), 1)
    return result


def generate_dataset(rows_per_intent: int = 250) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for intent, templates in TEMPLATES.items():
        seen = set()
        attempts = 0
        while len([r for r in rows if r[1] == intent]) < rows_per_intent and attempts < rows_per_intent * 20:
            attempts += 1
            template = random.choice(templates)
            text = fill_template(template)
            if text in seen:
                continue
            seen.add(text)
            rows.append((text, intent))
    random.shuffle(rows)
    return rows


def main():
    rows = generate_dataset(rows_per_intent=250)
    out_path = ML_DATASETS_DIR / "intent_dataset.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "intent"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    main()
