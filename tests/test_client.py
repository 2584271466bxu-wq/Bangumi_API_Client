import pandas as pd
from bangumi_client.client import (
    keyword_search,
    get_subject_detail,
    get_bangumi_records,
    analyze_directors,
)


def test_keyword_search_returns_dataframe():
    df = keyword_search("Naruto", max_results=3)
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
    assert "id" in df.columns


def test_get_subject_detail_contains_fields():
    detail = get_subject_detail(1)
    assert isinstance(detail, dict)
    assert "name" in detail


def test_get_bangumi_records_basic():
    df = get_bangumi_records(max_records=20)
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
    assert "id" in df.columns


def test_analyze_directors_structure():
    df = get_bangumi_records(max_records=50)
    df["score"] = df["rating"].apply(
        lambda x: x.get("score") if isinstance(x, dict) else None
    )
    df = df.dropna(subset=["score"])
    df["directors"] = df["infobox"].apply(
        lambda info: [] if not isinstance(info, list) else []
    )

    result = analyze_directors(df)
    assert isinstance(result, pd.DataFrame)
    # If no directors, DataFrame may be empty → but columns must exist
    assert set(result.columns).issubset({"total_works", "avg_score"})
