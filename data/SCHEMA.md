# Investigation Atlas Data Schema

This document describes the canonical `data/corpus.json` store and the drop-in `data/inbox/*.json` format consumed by `scripts/ingest_posts.py` and `scripts/build_atlas.py`.

## Canonical Store: `data/corpus.json`

Top-level keys:

| Key | Type | Description |
| --- | --- | --- |
| `schema_version` | `string` | Currently `"1.0"`. |
| `vthumb` | `object` | Map of `tweet_id -> pbs.twimg.com` fallback thumbnail URL for video posts (paired with bundled `thumbs/<tweet_id>.webp`). |
| `posts` | `array` | Unified list of every post in the Atlas. Each post appears exactly once. |
| `views.evidence_web` | `object` | Evidence Web chapters, `productCases`, Venn region geometry (`venn`), `case_copy`, and version metadata. |
| `views.linear_dossier` | `object` | Linear Dossier chapter metadata, `case_defs`, `case_order`, and `dsmv_picks`. |

### Fixed Taxonomy Values

- **Chapters (`chapter_id_v21` / `spine_chapter`)**:
  - `history` — Historical Narrative Collapse (`05`)
  - `trial` — Trial / Testing Failure (`03`)
  - `comparative` — Vaxxed vs. Unvaxxed Outcomes (`01`)
  - `autism` — Autism / Neurodevelopment (`02`)
  - `acute` — Infant Death / Acute Harm (`04`)
  - `institutional` — Institutional Concealment / Incentives (`06`)
- **Product / Case IDs (`case_ids`)**:
  `hep-b`, `mmr`, `gardasil`, `vaxelis`, `dpt`, `flu`, `shingrix`, `anthrax`, `menb`, `covid-pfizer`, `schedule`
- **Content Types (`_map.content_type.primary`)**:
  `commentary`, `concealment_conflict`, `data_study`, `doctor_statement`, `historical_record`, `legal_action`, `official_record`, `personal_account`, `policy_mandate`
- **Dot Roles (`_map.dot_style.role`)**:
  `anchor`, `bridge`, `product`, `support`, `witness`
- **Dot Vibes (`_map.dot_style.vibe`)**:
  `alarm`, `mixed`, `solemn`

## Drop-in Format: `data/inbox/*.json`

Place a JSON file containing a single post object, a JSON array of post objects, or `{ "posts": [...] }` (raw X bookmark / `xarchive` exports are also accepted).

- **Required for pre-labeled drop-ins**: `tweet_id`, `author_handle`, `tweet_text`, and `chapter_id_v21` (one of the 6 chapters above).
- **Optional (auto-computed if omitted)**: `source_id`, `_map.pos` (deterministically placed inside the assigned chapter circle with collision avoidance), `_map.dot_size`, `_map.dot_style`, `_map.content_type`, and `_up`.
- **Unlabeled exports**: Omit `chapter_id_v21` and run `ingest_posts.py --label-api` with `ATLAS_LLM_API_URL` and `ATLAS_LLM_MODEL` set (remote API or local RTX 4070 Ollama/vLLM).

## Real Example Post (from `data/corpus.json`, `S001`)

```json
{
  "tweet_id": "2073668828202942508",
  "tweet_url": "https://twitter.com/ABridgen/status/2073668828202942508",
  "author_name": "Andrew Bridgen",
  "author_handle": "ABridgen",
  "created_at": "Sun Jul 05 07:22:30 +0000 2026",
  "tweet_text": "“This is insane!” —  A new vaccine is on the market called VAXELIS lt has 6 VACCINES in ONE SHOT for 6-WEEK-OLD BABIES...6 Infants Died In Trials.",
  "media_type": "video",
  "media_urls": [
    "https://video.twimg.com/amplify_video/2073668618982686720/vid/avc1/720x1280/laN_scIxLGQoUNc3.mp4?tag=21"
  ],
  "chapter_id_v21": "trial",
  "case_ids": ["vaxelis"],
  "board_label": "New 6-in-1 vaccine trial killed 6 infants statement",
  "node_role": "Anchor",
  "tags": ["VAXELIS", "6-in-1", "infant trial deaths"],
  "reply_count": 1513,
  "retweet_count": 26096,
  "favorite_count": 40276,
  "view_count": 681895,
  "_map": {
    "pos": { "c": "trial", "x": 329.0, "y": 518.9 },
    "dot_style": { "vibe": "mixed", "role": "witness", "ct": "doctor_statement" },
    "dot_size": {
      "popularity": 0.9787,
      "replies": 0.9173,
      "relevance": 0.9021,
      "composite": 0.9335,
      "size_u": 0.9915,
      "r": 17.56
    },
    "content_type": {
      "primary": "doctor_statement",
      "primary_name": "Doctor / medical professional statement",
      "secondary": ["personal_account"],
      "tags": ["VAXELIS", "6-in-1", "infant trial deaths"]
    }
  }
}
```
