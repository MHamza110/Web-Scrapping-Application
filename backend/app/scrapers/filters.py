from typing import List

SCHOLARSHIP_KEYWORDS = [
    "scholarship",
    "fully funded",
    "partially funded",
    "partial funded",
    "full funding",
    "internship",
    "paid internship",
    "unpaid internship",
    "free internship",
    "grant",
    "fellowship",
    "stipend",
    "tuition waiver",
    "financial aid",
    "exchange program",
    "research assistant",
    "teaching assistant",
    "opportunity",
    "sponsorship",
    "award",
    "funding",
    "study abroad",
    "summer program",
    "volunteer program",
    "trainee",
    "apprentice",
    "placement",
]


def is_scholarship_or_internship(text: str) -> bool:
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in SCHOLARSHIP_KEYWORDS)


def score_item(text: str) -> int:
    text_lower = text.lower()
    return sum(1 for kw in SCHOLARSHIP_KEYWORDS if kw in text_lower)


def filter_records(
    records: List[dict],
    keywords: List[str] | None = None,
    min_score: int = 1,
) -> List[dict]:
    if keywords:
        active_keywords = [kw.lower() for kw in keywords]
        scored = []
        for record in records:
            text = " ".join(str(v) for v in record.values() if v)
            text_lower = text.lower()
            score = sum(1 for kw in active_keywords if kw in text_lower)
            if score >= min_score:
                record["_score"] = str(score)
                scored.append(record)
        return scored

    scored = []
    for record in records:
        text = " ".join(str(v) for v in record.values() if v)
        score = score_item(text)
        if score >= min_score:
            record["_score"] = str(score)
            scored.append(record)
    return scored
