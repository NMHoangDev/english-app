from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from db.database import get_connection, init_db
from scripts.data_banks.comm_it_12 import IT_COMMUNICATION_TOPICS
from scripts.data_banks.comm_life_12 import LIFE_COMMUNICATION_TOPICS


def seed_communication_bank(conn: sqlite3.Connection | None = None) -> dict[str, int]:
    own_conn = conn is None
    if own_conn:
        init_db()
        conn = get_connection()

    assert conn is not None
    all_topics = [*LIFE_COMMUNICATION_TOPICS, *IT_COMMUNICATION_TOPICS]
    topic_count = 0
    phrase_count = 0
    pattern_count = 0

    try:
        for t in all_topics:
            conn.execute(
                """
                INSERT OR REPLACE INTO communication_topics (
                    slug, category, order_index, title_vi, title_en,
                    level, summary_vi, situation_vi, dialogue_json, speaking_tips_vi
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    t["slug"],
                    t["category"],
                    t["order_index"],
                    t["title_vi"],
                    t["title_en"],
                    t.get("level", "B1-B2"),
                    t["summary_vi"],
                    t["situation_vi"],
                    json.dumps(t["dialogue"], ensure_ascii=False),
                    t["speaking_tips_vi"],
                ),
            )
            topic_count += 1

            for idx, p in enumerate(t["phrases"], start=1):
                pid = f"{t['slug']}_p{idx:02d}"
                patterns = p["patterns"]
                conn.execute(
                    """
                    INSERT OR REPLACE INTO communication_phrases (
                        id, topic_slug, order_index, keyword, ipa, pos,
                        meaning_vi, patterns_json, reflex_prompt_vi,
                        reflex_answer_en, follow_up_en, follow_up_vi
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        pid,
                        t["slug"],
                        idx,
                        p["keyword"],
                        p.get("ipa", ""),
                        p.get("pos", "phrase"),
                        p["meaning_vi"],
                        json.dumps(patterns, ensure_ascii=False),
                        p["reflex_prompt_vi"],
                        p["reflex_answer_en"],
                        p.get("follow_up_en", ""),
                        p.get("follow_up_vi", ""),
                    ),
                )
                phrase_count += 1
                pattern_count += len(patterns)

        conn.commit()
    finally:
        if own_conn:
            conn.close()

    return {
        "topics": topic_count,
        "phrases": phrase_count,
        "patterns": pattern_count,
    }


if __name__ == "__main__":
    stats = seed_communication_bank()
    print(json.dumps({"status": "SEEDED_COMMUNICATION_OK", **stats}, ensure_ascii=False))
