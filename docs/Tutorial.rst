Usage Examples
==============

Import the client:

.. code:: python

    from bangumi_api_client.client import (
        keyword_search,
        get_subject_detail,
        get_bangumi_records,
        build_anime_dataset,
        plot_score_distribution,
        plot_top_tags,
        extract_directors,
        add_directors_info,
        analyze_directors,
        analyze_top300_directors,
    )

Search for anime by keyword
.. code:: python

    df = keyword_search("Naruto", max_results=5)
    print(df)

Retrieve full metadata for one anime
.. code:: python

    detail = get_subject_detail(1)
    print(detail["name"], detail["date"])

Get a dataset of anime from Bangumi
.. code:: python

    df = get_bangumi_records(max_records=50)
    print(df[["name", "rating"]].head())

Build curated dataset from selected IDs
.. code:: python

    df = build_anime_dataset()
    print(df[["name", "score"]])

Visualize score distribution
.. code:: python

    df = build_anime_dataset()
    plot_score_distribution(df)

Visualize most common tags
.. code:: python

    df = build_anime_dataset()
    plot_top_tags(df, top_n=10)

Extract directors from detailed subject data
.. code:: python

    detail = get_subject_detail(1)
    directors = extract_directors(detail)
    print(directors)

Add directors info to dataset
.. code:: python

    df = build_anime_dataset()
    enriched_df = add_directors_info(df)
    print(enriched_df[["name", "directors"]])

Analyze directors by number of works and avg score
.. code:: python

    df = build_anime_dataset()
    enriched_df = add_directors_info(df)
    stats = analyze_directors(enriched_df)
    print(stats)

Analyze top directors from top anime dynamically
.. code:: python

    stats = analyze_top300_directors(max_fetch=200, top_n=100, plot=False)
    print(stats.head())
