import pytest
from app.scrapers.filters import (
    SCHOLARSHIP_KEYWORDS,
    is_scholarship_or_internship,
    score_item,
    filter_records,
)


class TestKeywords:
    def test_keywords_list_not_empty(self):
        assert len(SCHOLARSHIP_KEYWORDS) > 0

    def test_keywords_contains_core_terms(self):
        assert "scholarship" in SCHOLARSHIP_KEYWORDS
        assert "internship" in SCHOLARSHIP_KEYWORDS
        assert "fully funded" in SCHOLARSHIP_KEYWORDS
        assert "grant" in SCHOLARSHIP_KEYWORDS
        assert "fellowship" in SCHOLARSHIP_KEYWORDS


class TestIsScholarshipOrInternship:
    def test_positive_match(self):
        assert is_scholarship_or_internship("This is a fully funded scholarship") is True

    def test_positive_match_internship(self):
        assert is_scholarship_or_internship("Paid internship available") is True

    def test_positive_match_grant(self):
        assert is_scholarship_or_internship("Research grant for PhD students") is True

    def test_negative_match(self):
        assert is_scholarship_or_internship("Buy cheap products online") is False

    def test_negative_match_empty(self):
        assert is_scholarship_or_internship("") is False

    def test_case_insensitive(self):
        assert is_scholarship_or_internship("SCHOLARSHIP") is True
        assert is_scholarship_or_internship("Scholarship") is True
        assert is_scholarship_or_internship("sChOlArShIp") is True


class TestScoreItem:
    def test_single_keyword(self):
        assert score_item("This is a scholarship") >= 1

    def test_multiple_keywords(self):
        text = "Fully funded scholarship for PhD students with stipend"
        assert score_item(text) >= 3

    def test_no_keywords(self):
        assert score_item("Buy cheap products online") == 0

    def test_empty_string(self):
        assert score_item("") == 0


class TestFilterRecords:
    def test_filter_with_default_keywords(self):
        records = [
            {"title": "Fully funded scholarship", "description": "Apply now"},
            {"title": "Buy cheap products", "description": "Sale today"},
            {"title": "Paid internship available", "description": "Join us"},
        ]
        filtered = filter_records(records, min_score=1)
        assert len(filtered) == 2

    def test_filter_with_custom_keywords(self):
        records = [
            {"title": "Python developer needed", "description": "Tech company"},
            {"title": "Java developer needed", "description": "Tech company"},
            {"title": "Scholarship available", "description": "University"},
        ]
        filtered = filter_records(records, keywords=["python"], min_score=1)
        assert len(filtered) == 1

    def test_filter_with_min_score(self):
        records = [
            {"title": "Fully funded scholarship with stipend and grant", "description": ""},
            {"title": "Scholarship", "description": ""},
        ]
        filtered = filter_records(records, min_score=2)
        assert len(filtered) == 1

    def test_filter_empty_records(self):
        filtered = filter_records([], min_score=1)
        assert len(filtered) == 0

    def test_filter_no_match(self):
        records = [
            {"title": "Buy cheap products", "description": "Sale today"},
        ]
        filtered = filter_records(records, min_score=1)
        assert len(filtered) == 0
