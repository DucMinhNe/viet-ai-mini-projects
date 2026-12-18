import csv
import re
import sys
import unicodedata
from pathlib import Path


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "vietnamese_voice" / "commands.csv"

INTENT_KEYWORDS = {
    "weather_query": ["thoi tiet", "mua", "nang", "nhiet do", "du bao"],
    "calendar_reminder": ["nhac toi", "lich", "cuoc hop", "goi", "luc", "hen"],
    "music_control": ["mo nhac", "phat bai", "dung nhac", "tang am luong", "giam am luong"],
    "smart_home": ["bat den", "tat den", "may lanh", "dieu hoa", "cua", "quat"],
    "web_search": ["tim", "tra cuu", "google", "kiem tra", "search"],
}


def normalize(text):
    decomposed = unicodedata.normalize("NFD", text.lower())
    ascii_text = "".join(
        "d" if char == "đ" else char
        for char in decomposed
        if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"\s+", " ", ascii_text).strip()


def classify(text):
    normalized = normalize(text)
    scores = {}

    for intent, keywords in INTENT_KEYWORDS.items():
        score = sum(
            len(keyword.split())
            for keyword in keywords
            if re.search(rf"\b{re.escape(keyword)}\b", normalized)
        )
        if score:
            scores[intent] = score

    if not scores:
        return "unknown", 0.0

    intent = max(scores, key=scores.get)
    confidence = min(scores[intent] / 4, 1.0)
    return intent, round(confidence, 2)


def load_samples(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main():
    samples = [{"transcript": " ".join(sys.argv[1:]), "expected_intent": ""}]
    if len(sys.argv) == 1:
        samples = load_samples(DATA_PATH)

    print("Vietnamese Voice Intent Classifier")
    correct = 0
    for sample in samples:
        transcript = sample["transcript"]
        intent, confidence = classify(transcript)
        expected = sample.get("expected_intent", "")
        correct += int(expected == intent) if expected else 0
        label = f" expected={expected:17}" if expected else ""
        print(f"- intent={intent:17}{label} confidence={confidence:.2f} | {transcript}")

    if samples and samples[0].get("expected_intent"):
        print(f"\nAccuracy: {correct / len(samples):.2f}")


if __name__ == "__main__":
    main()
