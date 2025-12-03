"""
Bangumi API Client
Provides functions to query Bangumi v0 API for anime metadata,
search, detailed records, and director analysis.
"""


import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']  # 中文黑体字体
plt.rcParams['axes.unicode_minus'] = False    # 正常显示负号


BASE_URL = "https://api.bgm.tv/v0"
HEADERS = {"User-Agent": "QMSS-Final-Project/1.0"}

def get_bangumi_records(subject_type=2, limit=50, offset=0, max_records=300):
    """
    Fetch multiple subject records from the Bangumi v0 API with pagination.

    Parameters
    ----------
    subject_type : int, optional
        Bangumi subject type (2 = Anime). Default is 2.
    limit : int, optional
        Number of records per API request. Default is 50.
    offset : int, optional
        Initial offset for pagination. Default is 0.
    max_records : int, optional
        Maximum number of records to fetch. Default is 300.

    Returns
    -------
    pandas.DataFrame
        DataFrame containing assembled subject metadata including
        at least `id`, `name`, and potential `rating` fields.
    """
    url = f"{BASE_URL}/subjects"
    params = {"type": subject_type, "limit": limit, "offset": offset}
    all_rec = []

    while len(all_rec) < max_records:
        resp = requests.get(url, headers=HEADERS, params=params, timeout=10)
        resp.raise_for_status()
        batch = resp.json().get("data", [])
        if not batch:
            break
        all_rec.extend(batch)
        params["offset"] += limit

    df = pd.DataFrame(all_rec)
    return df

def keyword_search(keyword: str, subject_type: int = 2, max_results: int = 10) -> pd.DataFrame:
    """
    Search Bangumi subjects by keyword.

    Parameters
    ----------
    keyword : str
        Search term, e.g. series name.
    subject_type : int, optional
        Bangumi subject type (2 = Anime). Default is 2.
    max_results : int, optional
        Maximum number of returned subjects. Default is 10.

    Returns
    -------
    pandas.DataFrame
        Limited to exactly `max_results` rows when available.
    """
    url = f"{BASE_URL}/search/subjects"
    payload = {
        "keyword": keyword,
        "type": subject_type,
        "limit": max_results,  # API may ignore this
        "offset": 0
    }
    resp = requests.post(url, json=payload, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    data = resp.json().get("data", [])

    rows = []
    for item in data:
        s = item.get("subject", item)
        rating = s.get("rating") or {}
        rows.append({
            "id": s.get("id"),
            "name": s.get("name"),
            "name_cn": s.get("name_cn"),
            "date": s.get("date"),
            "score": rating.get("score")
        })

    df = pd.DataFrame(rows)

    # Enforce the max_results constraint
    return df.head(max_results)

def get_subject_detail(subject_id: int) -> dict:
    """
    Get complete subject metadata from the Bangumi v0 API.

    Parameters
    ----------
    subject_id : int
        Bangumi subject ID.

    Returns
    -------
    dict
        Full metadata JSON including rating, tags, staff, and infobox fields.
    """
    url = f"{BASE_URL}/subjects/{subject_id}"
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.json()

def build_anime_dataset(ids=[238887, 8391, 265]):
    """
    Fetch curated anime dataset with scores and tags.

    Parameters
    ----------
    ids : list of int
        List of subject IDs to retrieve.

    Returns
    -------
    pandas.DataFrame
        Sorted by score (descending) containing columns:
        `id`, `name`, `name_cn`, `date`, `score`, `tags`.
    """
    records = []
    for sid in ids:
        try:
            d = get_subject_detail(sid)
            rating = d.get("rating") or {}
            tags = [t.get("name") for t in (d.get("tags") or []) if isinstance(t, dict)]

            records.append({
                "id": sid,
                "name": d.get("name"),
                "name_cn": d.get("name_cn"),
                "date": d.get("date"),
                "score": rating.get("score"),
                "tags": tags
            })
        except Exception:
            pass

    df = pd.DataFrame(records)
    df = df.dropna(subset=["score"])
    df = df.sort_values("score", ascending=False).reset_index(drop=True)
    return df


def plot_score_distribution(df):
    """
    Plot histogram of rating scores.

    Parameters
    ----------
    df : pandas.DataFrame
        DataFrame with a `score` column.

    Returns
    -------
    None
        Displays a histogram.
    """
    plt.hist(df["score"], bins=10)
    plt.title("Anime Rating Distribution")
    plt.xlabel("Score")
    plt.ylabel("Count")
    plt.show()


def plot_top_tags(df, top_n=15):
    """
    Plot most frequent tags in a dataset.

    Parameters
    ----------
    df : pandas.DataFrame
        DataFrame with a `tags` column (list of strings).
    top_n : int, optional
        Number of tags to display. Default is 15.

    Returns
    -------
    None
        Displays a bar chart.
    """
    tags = []
    for tlist in df["tags"]:
        if isinstance(tlist, list):
            tags.extend(tlist)

    tag_counts = pd.Series(tags).value_counts().head(top_n)
    plt.figure(figsize=(8,5))
    tag_counts.plot(kind="bar")
    plt.title("Top Tags in Dataset")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.show()

def extract_directors(detail: dict) -> list:
    """
    Extract director names from Bangumi metadata.

    Parameters
    ----------
    detail : dict
        Subject detail JSON returned from Bangumi v0 API.

    Returns
    -------
    list of str
        Unique list of directors parsed from `infobox` and (if available) `persons`.
    """
    directors = set()

    for info in detail.get("infobox", []):
        if info.get("key") in ["导演", "监督", "監督", "Director"]:
            val = info.get("value")
            if isinstance(val, str):
                directors.add(val)
            elif isinstance(val, list):
                for n in val:
                    directors.add(n)

    for p in detail.get("persons", []):
        role = p.get("role_name", "") or ""
        name = p.get("name_cn") or p.get("name")
        if not name:
            continue
        if any(x in role for x in ["导演", "监督", "監督", "Director"]):
            directors.add(name)

    return list(directors)


def add_directors_info(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enrich dataset with director lists from API.

    Parameters
    ----------
    df : pandas.DataFrame
        Must include column `id`.

    Returns
    -------
    pandas.DataFrame
        Includes new column `directors` (list of names).
    """
    enriched = []

    for _, row in df.iterrows():
        sid = int(row["id"])
        detail = get_subject_detail(sid)
        directors = extract_directors(detail)

        enriched.append({**row, "directors": directors})

    return pd.DataFrame(enriched)

def analyze_directors(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize director-level performance across a dataset.

    Parameters
    ----------
    df : pandas.DataFrame
        Must include columns `score` and `directors` (list).

    Returns
    -------
    pandas.DataFrame
        Columns:
            - `director` : str
            - `total_works` : int
            - `avg_score` : float
    """

    records = []
    
    for _, row in df.iterrows():
        if isinstance(row["directors"], list):
            for d in row["directors"]:
                records.append({
                    "director": d,
                    "score": row.get("score")
                })
    
    if not records:
        return pd.DataFrame()
    
    summary = (pd.DataFrame(records)
               .groupby("director")
               .agg(total_works=("score", "count"),
                    avg_score=("score", "mean"))
               .sort_values("avg_score", ascending=False))
    
    return summary

def analyze_top_directors(max_fetch=400, top_n=300, plot=True):
    """
    Retrieve highly rated anime, extract directors, and compute overall statistics.

    Parameters
    ----------
    max_fetch : int, optional
        Number of subjects to fetch before filtering. Default is 400.
    top_n : int, optional
        Number of top-scoring anime to analyze. Default is 300.
    plot : bool, optional
        Whether to display a bar plot for average scores. Default is True.

    Returns
    -------
    pandas.DataFrame
        Director statistics sorted by `avg_score` descending.
    """
    df = get_bangumi_records(subject_type=2, max_records=max_fetch)

    df["score"] = df["rating"].apply(
        lambda x: x.get("score") if isinstance(x, dict) else None
    )
    df = df.dropna(subset=["score"])

    df = df.sort_values("score", ascending=False).head(top_n)

    df["directors"] = df["infobox"].apply(
        lambda info: extract_directors({"infobox": info, "persons": []})
    )

    df = df[df["directors"].str.len() > 0]

    director_records = []
    for _, row in df.iterrows():
        for d in row["directors"]:
            director_records.append({
                "director": d,
                "score": row["score"]
            })

    stats = (pd.DataFrame(director_records)
             .groupby("director")
             .agg(total_works=("score", "count"),
                  avg_score=("score", "mean"))
             .sort_values("avg_score", ascending=False))

    if plot:
        stats.sort_values("avg_score").plot(
            kind="barh", figsize=(10,8),
            title="Top Directors in Top 300 Anime (Bangumi)",
            xlabel="Average Score"
        )
        plt.show()

    return stats.reset_index()
