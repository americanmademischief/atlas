#!/usr/bin/env python3
"""Ingest new posts from data/inbox/*.json into data/corpus.json and rebuild HTML.

Supports:
  - Pre-labeled post records matching data/SCHEMA.md
  - Raw X bookmark / xarchive JSON exports (single object, list, or {posts|tweets|bookmarks: [...]})

Features:
  - Deduplicates by tweet_id against data/corpus.json and within the incoming batch
  - Deterministic non-colliding map placement inside the post's assigned chapter region
  - Optional --fetch-thumbs: downloads video thumbnails, converts to <=640px WebP in thumbs/
  - Optional --label-api: classifies unlabeled posts via any OpenAI-compatible API
    (xAI, OpenAI, or local Ollama/vLLM on an RTX 4070) using strictly neutral descriptive labels
  - Archives processed inbox files into data/inbox/processed/ and triggers build_atlas.py

Standard-library Python 3 only (uses ffmpeg or Pillow if installed for WebP conversion).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_atlas  # noqa: E402

CHAPTER_META: dict[str, dict[str, str]] = {
    "comparative": {
        "cluster_id": "01",
        "cluster_slug": "01_vaxxed_vs_unvaxxed",
        "cluster_label": "01. Vaxxed vs. Unvaxxed Outcomes",
        "display_chapter_label": "Vaxxed vs. Unvaxxed Outcomes",
    },
    "autism": {
        "cluster_id": "02",
        "cluster_slug": "02_autism_neurodevelopment",
        "cluster_label": "02. Autism / Neurodevelopment",
        "display_chapter_label": "Autism / Neurodevelopment",
    },
    "trial": {
        "cluster_id": "03",
        "cluster_slug": "03_trial_testing_failure",
        "cluster_label": "03. Trial / Testing Failure",
        "display_chapter_label": "Trial / Testing Failure",
    },
    "acute": {
        "cluster_id": "04",
        "cluster_slug": "04_infant_death_acute_harm",
        "cluster_label": "04. Infant Death / Acute Harm",
        "display_chapter_label": "Infant Death / Acute Harm",
    },
    "history": {
        "cluster_id": "05",
        "cluster_slug": "05_historical_narrative_collapse",
        "cluster_label": "05. Historical Narrative Collapse",
        "display_chapter_label": "Historical Narrative Collapse",
    },
    "institutional": {
        "cluster_id": "06",
        "cluster_slug": "06_institutional_concealment",
        "cluster_label": "06. Institutional Concealment / Incentives",
        "display_chapter_label": "Institutional Concealment / Incentives",
    },
}

CONTENT_TYPE_NAMES: dict[str, str] = {
    "commentary": "Commentary / argument / clip",
    "concealment_conflict": "Conflicts of interest / withheld or withdrawn information",
    "data_study": "Data / study / statistics",
    "doctor_statement": "Doctor / medical professional statement",
    "historical_record": "Historical record / history",
    "legal_action": "Lawsuit / legal action",
    "official_record": "Official document / FOIA / government record",
    "personal_account": "Personal account / anecdote",
    "policy_mandate": "Policy / mandate / schedule",
}

VALID_CASES = {
    "hep-b", "mmr", "gardasil", "vaxelis", "dpt", "flu",
    "shingrix", "anthrax", "menb", "covid-pfizer", "schedule",
}
VALID_VIBES = {"alarm", "mixed", "solemn"}
VALID_ROLES = {"anchor", "bridge", "product", "support", "witness"}


def _int_val(val: Any, default: int = 0) -> int:
    try:
        if val is None or val == "":
            return default
        return int(float(val))
    except (TypeError, ValueError):
        return default


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def extract_records(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)]
    if isinstance(payload, dict):
        for key in ("posts", "tweets", "bookmarks", "sources", "items", "records"):
            if isinstance(payload.get(key), list):
                return [r for r in payload[key] if isinstance(r, dict)]
        return [payload]
    return []


def normalize_raw_record(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize either a SCHEMA.md record or a raw X bookmark / xarchive object."""
    user = raw.get("user") if isinstance(raw.get("user"), dict) else {}
    legacy = raw.get("legacy") if isinstance(raw.get("legacy"), dict) else {}

    tweet_id = str(
        raw.get("tweet_id")
        or raw.get("id_str")
        or raw.get("id")
        or raw.get("rest_id")
        or legacy.get("id_str")
        or ""
    ).strip()

    if not tweet_id:
        url_cand = str(raw.get("tweet_url") or raw.get("url") or raw.get("source_url") or "")
        m = re.search(r"/status/(\d+)", url_cand)
        if m:
            tweet_id = m.group(1)

    author_handle = str(
        raw.get("author_handle")
        or raw.get("screen_name")
        or raw.get("username")
        or raw.get("handle")
        or user.get("screen_name")
        or ""
    ).lstrip("@").strip()

    author_name = str(
        raw.get("author_name")
        or raw.get("name")
        or user.get("name")
        or author_handle
        or "Unknown"
    ).strip()

    tweet_url = str(
        raw.get("tweet_url")
        or raw.get("source_url")
        or raw.get("url")
        or (f"https://twitter.com/{author_handle or 'i'}/status/{tweet_id}" if tweet_id else "")
    ).strip()

    tweet_text = str(
        raw.get("tweet_text")
        or raw.get("full_text")
        or raw.get("text")
        or legacy.get("full_text")
        or ""
    )
    tweet_text_clean = str(raw.get("tweet_text_clean") or _clean_text(tweet_text))

    created_at = str(raw.get("created_at") or legacy.get("created_at") or "")
    scraped_at = str(raw.get("scraped_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"))

    media_urls = list(raw.get("media_urls") or [])
    media_types = list(raw.get("media_types") or [])
    media_type = str(raw.get("media_type") or "").strip().lower()
    thumb_url = str(
        raw.get("thumbnail_url")
        or raw.get("poster_url")
        or raw.get("video_thumb_url")
        or raw.get("media_thumbnail_url")
        or ""
    ).strip()

    raw_media = raw.get("media")
    if isinstance(raw_media, list) and not media_urls:
        for item in raw_media:
            if not isinstance(item, dict):
                continue
            mtype = str(item.get("type") or "photo").lower()
            if mtype == "animated_gif":
                mtype = "video"
            media_types.append(mtype)
            if item.get("media_url_https") and mtype == "video" and not thumb_url:
                thumb_url = str(item["media_url_https"])
            url = item.get("url") or item.get("media_url_https") or ""
            if url:
                media_urls.append(str(url))

    if not media_type:
        if "video" in media_types:
            media_type = "video"
        elif "photo" in media_types or "image" in media_types:
            media_type = "photo"
        elif media_urls:
            media_type = "video" if any("video.twimg.com" in u or u.endswith(".mp4") for u in media_urls) else "photo"
        else:
            media_type = "none"
    if not media_types and media_type != "none":
        media_types = [media_type]

    reply_count = _int_val(raw.get("reply_count", legacy.get("reply_count", 0)))
    retweet_count = _int_val(raw.get("retweet_count", legacy.get("retweet_count", 0)))
    favorite_count = _int_val(raw.get("favorite_count", raw.get("like_count", legacy.get("favorite_count", 0))))
    quote_count = _int_val(raw.get("quote_count", legacy.get("quote_count", 0)))
    bookmark_count = _int_val(raw.get("bookmark_count", legacy.get("bookmark_count", 0)))
    view_count = _int_val(raw.get("view_count", raw.get("views", 0)))

    chapter = str(
        raw.get("chapter_id_v21")
        or raw.get("spine_chapter")
        or raw.get("chapter")
        or raw.get("theme")
        or ""
    ).strip().lower()

    case_ids_raw = raw.get("case_ids") or raw.get("case_ids_v21") or raw.get("cases") or []
    case_ids = [str(c).strip().lower() for c in case_ids_raw if str(c).strip().lower() in VALID_CASES]

    out = dict(raw)
    out.update({
        "tweet_id": tweet_id,
        "tweet_url": tweet_url,
        "source_url": tweet_url,
        "author_name": author_name,
        "author_handle": author_handle,
        "tweet_text": tweet_text,
        "tweet_text_clean": tweet_text_clean,
        "created_at": created_at,
        "scraped_at": scraped_at,
        "media_type": media_type,
        "media_types": media_types,
        "media_urls": media_urls,
        "media_count": _int_val(raw.get("media_count"), len(media_urls)),
        "expanded_urls": list(raw.get("expanded_urls") or []),
        "reply_count": reply_count,
        "retweet_count": retweet_count,
        "favorite_count": favorite_count,
        "quote_count": quote_count,
        "bookmark_count": bookmark_count,
        "view_count": view_count,
        "chapter_id_v21": chapter,
        "case_ids": case_ids,
        "_thumb_url_hint": thumb_url,
    })
    return out


def label_with_api(record: dict[str, Any], api_url: str, model: str, api_key: str) -> dict[str, Any]:
    """Call an OpenAI-compatible chat completions endpoint to classify an unlabeled post.

    Uses strictly neutral descriptive taxonomy language (no truth-judgment wording).
    """
    endpoint = api_url.rstrip("/")
    if not endpoint.endswith("/chat/completions"):
        endpoint = endpoint + "/chat/completions"

    system_prompt = (
        "You classify X posts into a fixed archival taxonomy for an evidence map. "
        "Describe each post's stated topic, speaker attribution, and category faithfully and neutrally. "
        "Do not evaluate accuracy or add disclaimers. Return valid JSON only with keys: "
        "chapter (one of: history, trial, comparative, autism, acute, institutional), "
        "case_ids (array from: hep-b, mmr, gardasil, vaxelis, dpt, flu, shingrix, anthrax, menb, covid-pfizer, schedule), "
        "content_type (one of: commentary, concealment_conflict, data_study, doctor_statement, historical_record, legal_action, official_record, personal_account, policy_mandate), "
        "role (one of: anchor, bridge, product, support, witness), "
        "vibe (one of: alarm, mixed, solemn), "
        "board_label (concise 6-12 word headline describing the post), "
        "tags (array of 2-4 short topical tags), "
        "summary (one neutral sentence summarizing what the post presents)."
    )
    user_prompt = json.dumps({
        "author_name": record.get("author_name"),
        "author_handle": record.get("author_handle"),
        "media_type": record.get("media_type"),
        "tweet_text": record.get("tweet_text_clean"),
    }, ensure_ascii=False)

    payload = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    content = data["choices"][0]["message"]["content"]
    content = re.sub(r"^\`\`\`(?:json)?\s*|\s*\`\`\`$", "", content.strip())
    parsed = json.loads(content)

    chap = str(parsed.get("chapter", "")).strip().lower()
    if chap in CHAPTER_META:
        record["chapter_id_v21"] = chap
    if isinstance(parsed.get("case_ids"), list):
        record["case_ids"] = [c for c in parsed["case_ids"] if c in VALID_CASES]
    ct = str(parsed.get("content_type", "")).strip().lower()
    if ct in CONTENT_TYPE_NAMES:
        record["content_type_primary"] = ct
    role = str(parsed.get("role", "")).strip().lower()
    if role in VALID_ROLES:
        record["dot_role"] = role
    vibe = str(parsed.get("vibe", "")).strip().lower()
    if vibe in VALID_VIBES:
        record["dot_vibe"] = vibe
    if parsed.get("board_label"):
        record["board_label"] = str(parsed["board_label"]).strip()
    if isinstance(parsed.get("tags"), list) and parsed["tags"]:
        record["tags"] = [str(t).strip() for t in parsed["tags"] if str(t).strip()][:5]
    if parsed.get("summary"):
        record["source_summary_v21"] = str(parsed["summary"]).strip()
    return record


def place_in_region(
    tweet_id: str,
    chapter: str,
    venn_regions: dict[str, dict[str, float]],
    existing_points: list[tuple[float, float]],
) -> dict[str, Any]:
    """Deterministically place a post inside its chapter circle without overlapping existing dots."""
    reg = venn_regions[chapter]
    cx, cy, R = float(reg["x"]), float(reg["y"]), float(reg["R"])
    seed = int(hashlib.sha256(f"{tweet_id}:{chapter}".encode("utf-8")).hexdigest()[:8], 16)
    base_angle = (seed % 3600) * (2.0 * math.pi / 3600.0)
    golden_angle = 2.399963229728653

    for min_dist in (28.0, 22.0, 16.0, 10.0):
        for step in range(420):
            frac = 0.24 + 0.58 * math.sqrt((step + 0.5) / 420.0)
            theta = base_angle + step * golden_angle
            x = round(cx + R * frac * math.cos(theta), 1)
            y = round(cy + R * frac * math.sin(theta), 1)
            if all(math.hypot(x - ex, y - ey) >= min_dist for ex, ey in existing_points):
                return {"c": chapter, "x": x, "y": y}

    return {"c": chapter, "x": round(cx + R * 0.45 * math.cos(base_angle), 1), "y": round(cy + R * 0.45 * math.sin(base_angle), 1)}


def fetch_video_thumb(tweet_id: str, hint_url: str, thumbs_dir: pathlib.Path) -> str | None:
    """Download video thumbnail and convert to <=640px WebP in thumbs/<tweet_id>.webp."""
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    out_webp = thumbs_dir / f"{tweet_id}.webp"
    url = hint_url

    if not url:
        try:
            syn_url = f"https://cdn.syndication.twimg.com/tweet-result?id={tweet_id}&token=0"
            req = urllib.request.Request(syn_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                syn = json.loads(resp.read().decode("utf-8"))
            for m in syn.get("mediaDetails", []):
                if m.get("media_url_https"):
                    url = str(m["media_url_https"])
                    break
        except Exception:
            return None

    if not url:
        return None

    if out_webp.exists():
        return url

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw_bytes = resp.read()
    except Exception:
        return url

    with tempfile.NamedTemporaryFile(suffix=".img", delete=False) as tmp:
        tmp.write(raw_bytes)
        tmp_path = pathlib.Path(tmp.name)

    try:
        ffmpeg_bin = shutil.which("ffmpeg")
        if ffmpeg_bin:
            cmd = [
                ffmpeg_bin, "-y", "-i", str(tmp_path),
                "-vf", "scale='min(640,iw)':-2",
                "-c:v", "libwebp", "-quality", "82",
                str(out_webp),
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            try:
                from PIL import Image  # type: ignore
                with Image.open(tmp_path) as im:
                    im = im.convert("RGB")
                    if im.width > 640:
                        h = max(1, int(im.height * (640 / im.width)))
                        im = im.resize((640, h))
                    im.save(out_webp, format="WEBP", quality=82)
            except Exception:
                pass
    finally:
        tmp_path.unlink(missing_ok=True)

    return url


def build_canonical_post(
    rec: dict[str, Any],
    next_sid: str,
    venn_regions: dict[str, dict[str, float]],
    existing_points: list[tuple[float, float]],
) -> dict[str, Any]:
    """Assemble a complete canonical corpus.json post entry from a normalized labeled record."""
    chapter = rec["chapter_id_v21"]
    cmeta = CHAPTER_META[chapter]
    case_ids = list(rec.get("case_ids") or [])
    text_clean = rec["tweet_text_clean"]
    board_label = str(rec.get("board_label") or (text_clean[:78].rstrip() + ("..." if len(text_clean) > 78 else ""))).strip()

    eng_total = (
        rec["reply_count"]
        + rec["retweet_count"]
        + rec["favorite_count"]
        + rec["quote_count"]
        + rec["bookmark_count"]
        + rec["view_count"]
    )
    eng_score = round(math.log10(max(10, eng_total)), 2) if eng_total > 0 else 1.0
    pop_u = min(1.0, max(0.05, round(math.log10(max(10, rec["favorite_count"] + rec["retweet_count"] + 10)) / 5.5, 4)))
    rep_u = min(1.0, max(0.05, round(math.log10(max(10, rec["reply_count"] + 10)) / 3.8, 4)))
    rel_u = float(rec.get("relevance_u", 0.55))
    comp_u = round(0.4 * pop_u + 0.25 * rep_u + 0.35 * rel_u, 4)
    size_u = round(min(1.0, max(0.08, comp_u)), 4)
    radius = round(6.5 + 8.5 * size_u, 2)

    dot_vibe = str(rec.get("dot_vibe") or (rec.get("_map", {}).get("dot_style", {}).get("vibe")) or "solemn").lower()
    if dot_vibe not in VALID_VIBES:
        dot_vibe = "solemn"

    dot_role = str(rec.get("dot_role") or (rec.get("_map", {}).get("dot_style", {}).get("role")) or "support").lower()
    if dot_role not in VALID_ROLES:
        dot_role = "support"

    ct_primary = str(
        rec.get("content_type_primary")
        or (rec.get("_map", {}).get("content_type", {}).get("primary"))
        or "commentary"
    ).lower()
    if ct_primary not in CONTENT_TYPE_NAMES:
        ct_primary = "commentary"

    existing_map = rec.get("_map") if isinstance(rec.get("_map"), dict) else {}
    pos = existing_map.get("pos")
    if not (isinstance(pos, dict) and pos.get("c") in CHAPTER_META and isinstance(pos.get("x"), (int, float)) and isinstance(pos.get("y"), (int, float))):
        pos = place_in_region(rec["tweet_id"], chapter, venn_regions, existing_points)

    dot_style = existing_map.get("dot_style") or {
        "vibe": dot_vibe,
        "role": dot_role,
        "ct": ct_primary,
    }
    dot_size = existing_map.get("dot_size") or {
        "popularity": pop_u,
        "replies": rep_u,
        "relevance": rel_u,
        "composite": comp_u,
        "size_u": size_u,
        "r": radius,
    }
    content_type = existing_map.get("content_type") or {
        "primary": ct_primary,
        "primary_name": CONTENT_TYPE_NAMES[ct_primary],
        "secondary": [],
        "tags": list(rec.get("tags") or []),
    }

    summary = str(rec.get("source_summary_v21") or board_label)
    up_block = rec.get("_up") if isinstance(rec.get("_up"), dict) else {
        "r": rec["reply_count"],
        "a": [
            {
                "q": text_clean[:220],
                "w": summary,
                "k": [],
                "sh": "STATEMENT",
                "v": f"@{rec['author_handle']} (the poster)" if rec["author_handle"] else rec["author_name"],
                "at": "poster",
                "t": False,
            }
        ],
    }

    node_role_title = str(rec.get("node_role") or dot_role.capitalize())
    is_witness = bool(rec.get("is_witness", dot_role == "witness"))
    is_product_primary = bool(rec.get("is_product_primary", bool(case_ids)))

    post: dict[str, Any] = {
        "source_id": next_sid,
        "tweet_id": rec["tweet_id"],
        "tweet_url": rec["tweet_url"],
        "author_name": rec["author_name"],
        "author_handle": rec["author_handle"],
        "tweet_text": rec["tweet_text"],
        "tweet_text_clean": text_clean,
        "created_at": rec["created_at"],
        "scraped_at": rec["scraped_at"],
        "media_type": rec["media_type"],
        "media_types": rec["media_types"],
        "media_urls": rec["media_urls"],
        "media_count": rec["media_count"],
        "expanded_urls": rec["expanded_urls"],
        "cluster_id": cmeta["cluster_id"],
        "cluster_slug": cmeta["cluster_slug"],
        "cluster_label": cmeta["cluster_label"],
        "node_role": node_role_title,
        "evidence_role": str(rec.get("evidence_role") or node_role_title),
        "evidence_strength": _int_val(rec.get("evidence_strength"), 3),
        "evidence_as_presented": str(rec.get("evidence_as_presented") or "Substantive"),
        "tags": list(rec.get("tags") or []),
        "final_tag_set": list(rec.get("final_tag_set") or rec.get("tags") or []),
        "bridge_set": list(rec.get("bridge_set") or []),
        "secondary_connects_to": list(rec.get("secondary_connects_to") or []),
        "board_label": board_label,
        "claim_type": str(rec.get("claim_type") or ""),
        "verification_status": str(rec.get("verification_status") or "as_presented"),
        "review_status": str(rec.get("review_status") or "as_presented"),
        "needs_review": bool(rec.get("needs_review", False)),
        "inherited_cluster_from_tweet_id": rec.get("inherited_cluster_from_tweet_id", None),
        "reply_count": rec["reply_count"],
        "retweet_count": rec["retweet_count"],
        "favorite_count": rec["favorite_count"],
        "quote_count": rec["quote_count"],
        "bookmark_count": rec["bookmark_count"],
        "view_count": rec["view_count"],
        "possibly_sensitive": str(rec.get("possibly_sensitive") or "No"),
        "language": str(rec.get("language") or "en"),
        "source_note": str(rec.get("source_note") or ""),
        "case_ids": case_ids,
        "spine_chapter": chapter,
        "is_witness": is_witness,
        "is_product_primary": is_product_primary,
        "product_linked_chapters": list(rec.get("product_linked_chapters") or [chapter]),
        "sort_score": float(rec.get("sort_score", round(eng_score * 35.0, 2))),
        "broad_case_ids_prior": list(rec.get("broad_case_ids_prior") or case_ids),
        "source_url": rec["source_url"],
        "case_ids_v21": case_ids,
        "chapter_id_v21": chapter,
        "display_chapter_label": cmeta["display_chapter_label"],
        "engagement_total": eng_total,
        "engagement_score": eng_score,
        "source_importance": _int_val(rec.get("source_importance"), 3),
        "evidence_object_v21": str(rec.get("evidence_object_v21") or rec["media_type"]),
        "evidence_directness_v21": _int_val(rec.get("evidence_directness_v21"), 3),
        "media_value_v21": _int_val(rec.get("media_value_v21"), 4 if rec["media_type"] != "none" else 2),
        "reader_clarity_v21": _int_val(rec.get("reader_clarity_v21"), 4),
        "claim_families_v21": list(rec.get("claim_families_v21") or []),
        "display_role_v21": str(rec.get("display_role_v21") or dot_role),
        "rhetorical_function_v21": str(rec.get("rhetorical_function_v21") or ""),
        "source_summary_v21": summary,
        "claim_as_presented_v21": str(rec.get("claim_as_presented_v21") or text_clean[:240]),
        "receipt_as_presented_v21": str(rec.get("receipt_as_presented_v21") or rec["media_type"]),
        "implication_v21": str(rec.get("implication_v21") or ""),
        "safe_framing_v21": str(rec.get("safe_framing_v21") or ""),
        "sort_score_v21": float(rec.get("sort_score_v21", round(eng_score * 35.0, 2))),
        "map_group_v22": str(rec.get("map_group_v22") or (case_ids[0] if case_ids else chapter)),
        "map_group_rank_v22": _int_val(rec.get("map_group_rank_v22"), 1),
        "map_radius_v22": float(rec.get("map_radius_v22", radius)),
        "region_stage2_v222": rec.get("region_stage2_v222") or {
            "home": chapter,
            "bridges": [],
            "flags": [],
            "source_row": "ingested",
        },
        "_map": {
            "pos": pos,
            "dot_style": dot_style,
            "dot_size": dot_size,
            "content_type": content_type,
        },
        "_up": up_block,
    }
    return post


def ingest_inbox(
    repo_root: pathlib.Path = REPO_ROOT,
    inbox_dir: pathlib.Path | None = None,
    inbox_only: bool = False,
    fetch_thumbs: bool = False,
    label_api: bool = False,
    keep_inbox: bool = False,
    no_build: bool = False,
) -> dict[str, Any]:
    corpus_path = repo_root / "data" / "corpus.json"
    thumbs_dir = repo_root / "thumbs"
    inbox = inbox_dir or (repo_root / "data" / "inbox")
    processed_dir = inbox / "processed"

    json_files = sorted(p for p in inbox.glob("*.json") if p.is_file()) if inbox.exists() else []
    if not json_files:
        if inbox_only:
            print("INGEST: no JSON files in data/inbox/ (nothing to do)")
            return {"files": 0, "added": 0, "duplicates": 0, "skipped_unlabeled": 0}
        print("INGEST: no JSON files found in inbox")
        return {"files": 0, "added": 0, "duplicates": 0, "skipped_unlabeled": 0}

    corpus = build_atlas.load_corpus(corpus_path)
    posts = corpus["posts"]
    vthumb = corpus.setdefault("vthumb", {})
    venn_regions = corpus["views"]["evidence_web"]["venn"]["regions"]

    existing_tids = {str(p["tweet_id"]).strip() for p in posts}
    existing_points = [
        (float(p["_map"]["pos"]["x"]), float(p["_map"]["pos"]["y"]))
        for p in posts
        if isinstance(p.get("_map", {}).get("pos"), dict)
    ]
    max_num = max((int(p["source_id"][1:]) for p in posts if re.fullmatch(r"S\d+", str(p.get("source_id", "")))), default=0)

    api_url = os.environ.get("ATLAS_LLM_API_URL", "").strip()
    api_model = os.environ.get("ATLAS_LLM_MODEL", "").strip()
    api_key = os.environ.get("ATLAS_LLM_API_KEY", "").strip()

    added = 0
    duplicates = 0
    skipped_unlabeled = 0
    thumbs_added = 0
    processed_files: list[str] = []

    for jf in json_files:
        raw_payload = json.loads(jf.read_text(encoding="utf-8"))
        records = extract_records(raw_payload)
        file_had_unlabeled = False

        for raw in records:
            rec = normalize_raw_record(raw)
            tid = rec["tweet_id"]
            if not tid:
                print(f"WARN: skipping record without tweet_id in {jf.name}", file=sys.stderr)
                continue
            if tid in existing_tids:
                duplicates += 1
                continue

            if rec["chapter_id_v21"] not in CHAPTER_META:
                if label_api and api_url and api_model:
                    rec = label_with_api(rec, api_url, api_model, api_key)
                if rec["chapter_id_v21"] not in CHAPTER_META:
                    skipped_unlabeled += 1
                    file_had_unlabeled = True
                    print(
                        f"WARN: {tid} in {jf.name} lacks a valid chapter (set chapter_id_v21 or run with --label-api)",
                        file=sys.stderr,
                    )
                    continue

            max_num += 1
            sid = f"S{max_num:03d}"
            post = build_canonical_post(rec, sid, venn_regions, existing_points)
            posts.append(post)
            existing_tids.add(tid)
            existing_points.append((float(post["_map"]["pos"]["x"]), float(post["_map"]["pos"]["y"])))
            added += 1

            if fetch_thumbs and post["media_type"] == "video":
                resolved = fetch_video_thumb(tid, rec.get("_thumb_url_hint", ""), thumbs_dir)
                if resolved and tid not in vthumb:
                    vthumb[tid] = resolved
                    thumbs_added += 1

        if not keep_inbox and not file_had_unlabeled:
            processed_dir.mkdir(parents=True, exist_ok=True)
            dest = processed_dir / jf.name
            if dest.exists():
                stem = jf.stem
                stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                dest = processed_dir / f"{stem}_{stamp}.json"
            shutil.move(str(jf), str(dest))
            processed_files.append(jf.name)

    if added > 0 or thumbs_added > 0:
        corpus_path.write_text(json.dumps(corpus, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if not no_build and (added > 0 or thumbs_added > 0):
        ok, summary = build_atlas.build_all(repo_root=repo_root, check_only=False)
        if not ok:
            raise RuntimeError(f"build_atlas failed after ingest: {summary.get('errors')}")

    result = {
        "files": len(json_files),
        "processed_files": processed_files,
        "added": added,
        "duplicates": duplicates,
        "skipped_unlabeled": skipped_unlabeled,
        "thumbs_added": thumbs_added,
        "total_posts": len(posts),
    }
    print(
        f"INGEST OK: files={result['files']} added={added} duplicates={duplicates} "
        f"skipped_unlabeled={skipped_unlabeled} thumbs_added={thumbs_added} total_posts={len(posts)}"
    )
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest JSON posts from data/inbox/ into data/corpus.json")
    parser.add_argument("--repo-root", type=pathlib.Path, default=REPO_ROOT, help="Override repository root")
    parser.add_argument("--inbox-dir", type=pathlib.Path, default=None, help="Override inbox directory")
    parser.add_argument("--inbox-only", action="store_true", help="Exit 0 quietly when data/inbox/*.json is empty")
    parser.add_argument("--fetch-thumbs", action="store_true", help="Fetch & convert missing video thumbnails to WebP")
    parser.add_argument("--label-api", action="store_true", help="Classify unlabeled posts via ATLAS_LLM_API_URL")
    parser.add_argument("--keep-inbox", action="store_true", help="Leave processed files in inbox instead of moving to processed/")
    parser.add_argument("--no-build", action="store_true", help="Skip running build_atlas.py after ingest")
    args = parser.parse_args(argv)

    ingest_inbox(
        repo_root=args.repo_root,
        inbox_dir=args.inbox_dir,
        inbox_only=args.inbox_only,
        fetch_thumbs=args.fetch_thumbs,
        label_api=args.label_api,
        keep_inbox=args.keep_inbox,
        no_build=args.no_build,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
