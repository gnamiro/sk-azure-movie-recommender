# plugins/movie_plugin.py
from __future__ import annotations

import json
from typing import Annotated, Optional

# You can use either import style depending on your SK version.
# This one matches the Microsoft Learn examples:
from semantic_kernel.functions import kernel_function  # :contentReference[oaicite:1]{index=1}


_MOVIES = [
    {
        "title": "The Prestige",
        "year": 2006,
        "genres": ["Mystery", "Thriller", "Drama"],
        "tags": ["smart plot", "twists", "satisfying ending"],
        "pitch": "Two rival magicians escalate a feud into obsession, deception, and sacrifice.",
    },
    {
        "title": "Knives Out",
        "year": 2019,
        "genres": ["Mystery", "Comedy", "Crime"],
        "tags": ["smart plot", "whodunit", "satisfying ending"],
        "pitch": "A detective untangles a wealthy family’s lies after a sudden death in a mansion.",
    },
    {
        "title": "Gone Girl",
        "year": 2014,
        "genres": ["Thriller", "Mystery", "Drama"],
        "tags": ["smart plot", "dark", "twists"],
        "pitch": "A marriage becomes a media circus when a wife disappears and suspicion hardens.",
    },
    {
        "title": "Arrival",
        "year": 2016,
        "genres": ["Sci-Fi", "Drama"],
        "tags": ["smart plot", "emotional", "thought-provoking", "satisfying ending"],
        "pitch": "A linguist races to communicate with aliens while time and meaning bend.",
    },
    {
        "title": "Parasite",
        "year": 2019,
        "genres": ["Thriller", "Drama"],
        "tags": ["smart plot", "social satire"],
        "pitch": "A poor family infiltrates a wealthy household—until the scheme fractures.",
    },
]


class MoviePlugin:
    """Simple movie tools (local dataset). Expand/replace with your own DB/API later."""

    @kernel_function(description="Search movies by constraints like mood, genres, and tags.")
    def search_movies(
        self,
        query: Annotated[str, "Free-text constraints, e.g. 'smart plot, satisfying ending, not too dark'"],
        limit: Annotated[int, "Max number of results to return"] = 5,
        year_min: Annotated[int, "Minimum release year"] = 1990,
        year_max: Annotated[int, "Maximum release year"] = 2100,
    ) -> Annotated[str, "JSON list of matching movies (title/year/genres/tags/pitch)."]:
        q = query.lower()

        def score(m: dict) -> int:
            s = 0
            hay = " ".join(
                [m["title"], str(m["year"]), " ".join(m["genres"]), " ".join(m["tags"]), m["pitch"]]
            ).lower()
            for token in ["smart", "twist", "mystery", "satisfying", "ending", "funny", "dark", "emotional"]:
                if token in q and token in hay:
                    s += 2
            # small boost if many words overlap
            for w in set(q.split()):
                if len(w) >= 4 and w in hay:
                    s += 1
            return s

        filtered = [
            m for m in _MOVIES
            if year_min <= m["year"] <= year_max
        ]

        ranked = sorted(filtered, key=score, reverse=True)[: max(1, limit)]
        return json.dumps(ranked, ensure_ascii=False)

    @kernel_function(description="Get detailed info about a single movie by title.")
    def get_movie_details(
        self,
        title: Annotated[str, "Movie title, e.g. 'Arrival'"],
    ) -> Annotated[str, "JSON object with details if found; else an error message."]:
        t = title.strip().lower()
        for m in _MOVIES:
            if m["title"].lower() == t:
                return json.dumps(m, ensure_ascii=False)
        return json.dumps({"error": f"Movie not found: {title}"}, ensure_ascii=False)

    @kernel_function(description="Return a short spoiler-free explanation of why a movie matches a request.")
    def explain_match(
        self,
        title: Annotated[str, "Movie title"],
        request: Annotated[str, "User request text"],
    ) -> Annotated[str, "Short explanation string."]:
        # Keep it deterministic & brief; the model can rewrite nicely.
        t = title.strip().lower()
        for m in _MOVIES:
            if m["title"].lower() == t:
                return (
                    f"{m['title']} ({m['year']}) matches because it leans into "
                    f"{', '.join(m['tags'][:3])} and stays spoiler-free while delivering a coherent payoff."
                )
        return "I couldn't find that title in the local catalog."
