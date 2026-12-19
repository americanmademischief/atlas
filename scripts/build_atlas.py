#!/usr/bin/env python3
"""Build Investigation Atlas single-file offline HTML views from data/corpus.json.

Standard-library Python 3 only. Regenerates:
  - investigation_atlas_evidence_web_v2_31_mobile.html
  - investigation_atlas_linear_dossier_v3_6_mobile.html

Usage:
  python3 scripts/build_atlas.py              # validate and build both HTML files
  python3 scripts/build_atlas.py --validate   # validate corpus and build both HTML files
  python3 scripts/build_atlas.py --check      # validate and exit non-zero if HTML is out of sync
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import sys
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS_PATH = REPO_ROOT / "data" / "corpus.json"
THUMBS_DIR = REPO_ROOT / "thumbs"

WEB_TEMPLATE = REPO_ROOT / "templates" / "evidence_web.template.html"
DOS_TEMPLATE = REPO_ROOT / "templates" / "linear_dossier.template.html"

WEB_OUTPUT = REPO_ROOT / "investigation_atlas_evidence_web_v2_31_mobile.html"
DOS_OUTPUT = REPO_ROOT / "investigation_atlas_linear_dossier_v3_6_mobile.html"

INTERNAL_POST_KEYS = ("_map", "_up", "_dossier_overrides")


def load_corpus(path: pathlib.Path = CORPUS_PATH) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_corpus(corpus: dict[str, Any], thumbs_dir: pathlib.Path = THUMBS_DIR) -> tuple[list[str], list[str]]:
    """Validate corpus schema, referential integrity, coordinates, and thumbnails.

    Returns (errors, warnings).
    """
    errors: list[str] = []
    warnings: list[str] = []

    posts = corpus.get("posts")
    if not isinstance(posts, list) or not posts:
        errors.append("corpus.posts must be a non-empty list")
        return errors, warnings

    views = corpus.get("views", {})
    web_view = views.get("evidence_web", {})
    dos_view = views.get("linear_dossier", {})
    vthumb = corpus.get("vthumb", {})

    valid_chapters = {c["id"] for c in web_view.get("chapters", []) if "id" in c}
    if not valid_chapters:
        errors.append("views.evidence_web.chapters has no valid chapter ids")

    venn_regions = web_view.get("venn", {}).get("regions", {})
    seen_sids: set[str] = set()
    seen_tids: set[str] = set()

    for idx, post in enumerate(posts):
        sid = post.get("source_id")
        tid = str(post.get("tweet_id", "")).strip()
        if not sid:
            errors.append(f"post[{idx}] missing source_id")
            continue
        if sid in seen_sids:
            errors.append(f"duplicate source_id: {sid}")
        seen_sids.add(sid)

        if not tid:
            errors.append(f"{sid}: missing tweet_id")
        elif tid in seen_tids:
            errors.append(f"{sid}: duplicate tweet_id: {tid}")
        else:
            seen_tids.add(tid)

        chap = post.get("chapter_id_v21") or post.get("spine_chapter")
        if valid_chapters and chap not in valid_chapters:
            errors.append(f"{sid}: invalid chapter {chap!r} (expected one of {sorted(valid_chapters)})")

        spine_chap = post.get("spine_chapter")
        if valid_chapters and spine_chap and spine_chap not in valid_chapters:
            errors.append(f"{sid}: invalid spine_chapter {spine_chap!r}")

        mp = post.get("_map")
        if not isinstance(mp, dict):
            errors.append(f"{sid}: missing _map metadata")
        else:
            pos = mp.get("pos")
            if not isinstance(pos, dict):
                errors.append(f"{sid}: missing _map.pos")
            else:
                if valid_chapters and pos.get("c") not in valid_chapters:
                    errors.append(f"{sid}: invalid _map.pos.c {pos.get('c')!r}")
                x, y = pos.get("x"), pos.get("y")
                if not isinstance(x, (int, float)) or not isinstance(y, (int, float)) or not (math.isfinite(x) and math.isfinite(y)):
                    errors.append(f"{sid}: invalid _map.pos coordinates ({x!r}, {y!r})")
                elif pos.get("c") in venn_regions:
                    reg = venn_regions[pos["c"]]
                    dist = math.hypot(x - reg["x"], y - reg["y"])
                    # Allow generous margin for bridge/overlap placement while catching wildly out-of-bounds coordinates
                    if dist > reg["R"] * 1.35:
                        warnings.append(f"{sid}: coordinate ({x:.1f}, {y:.1f}) is {dist:.1f}px from {pos['c']} center (R={reg['R']})")

            for req_key in ("dot_style", "dot_size", "content_type"):
                if not isinstance(mp.get(req_key), dict):
                    errors.append(f"{sid}: missing _map.{req_key}")

        if not isinstance(post.get("_up"), dict):
            errors.append(f"{sid}: missing _up structured annotation")

        if post.get("media_type") == "video" and tid:
            thumb_file = thumbs_dir / f"{tid}.webp"
            if not thumb_file.exists() and tid not in vthumb:
                warnings.append(f"{sid} ({tid}): video post has neither thumbs/{tid}.webp nor vthumb fallback URL")

    for tid in vthumb:
        thumb_file = thumbs_dir / f"{tid}.webp"
        if not thumb_file.exists():
            warnings.append(f"vthumb entry {tid} has no local file thumbs/{tid}.webp")

    if not dos_view.get("chapters"):
        errors.append("views.linear_dossier.chapters is empty")

    return errors, warnings


def build_view_payloads(corpus: dict[str, Any]) -> tuple[dict[str, str], dict[str, str]]:
    """Construct all serialized JSON strings for Evidence Web and Linear Dossier."""
    posts = corpus["posts"]
    vthumb = corpus.get("vthumb", {})
    web_view = corpus["views"]["evidence_web"]
    dos_view = corpus["views"]["linear_dossier"]
    web_only_keys = set(web_view.get("web_only_source_keys", []))

    web_sources = []
    dos_sources = []
    dot_style = {}
    dot_size = {}
    web_ct = {}
    baked_pos = {}
    web_up = {}
    dos_up = {}

    for post in posts:
        sid = post["source_id"]
        mp = post["_map"]
        ov = post.get("_dossier_overrides", {})

        w_src = {k: v for k, v in post.items() if k not in INTERNAL_POST_KEYS}
        web_sources.append(w_src)

        omit_sids_set = set(dos_view.get("omit_web_keys_sids", []))
        if sid in omit_sids_set:
            base_d = {k: v for k, v in w_src.items() if k not in web_only_keys}
            key_order = dos_view.get("source_key_order_65", [])
        else:
            base_d = dict(w_src)
            key_order = dos_view.get("source_key_order_71", [])
        if "board_label" in ov:
            base_d["board_label"] = ov["board_label"]
        if key_order:
            d_src = {k: base_d[k] for k in key_order if k in base_d}
            for k, v in base_d.items():
                if k not in d_src:
                    d_src[k] = v
        else:
            d_src = base_d
        dos_sources.append(d_src)

        dot_style[sid] = mp["dot_style"]
        dot_size[sid] = mp["dot_size"]
        web_ct[sid] = mp["content_type"]
        baked_pos[sid] = mp["pos"]
        web_up[sid] = post["_up"]
        dos_up[sid] = ov["up"] if "up" in ov else post["_up"]

    # Reconstruct Dossier CONTENT_TYPE preserving original key order + any newly added posts
    legacy_extra = dos_view.get("legacy_content_type_extra", {})
    ct_order = dos_view.get("content_type_keys_order", [])
    dos_ct: dict[str, Any] = {}
    for k in ct_order:
        if k in web_ct:
            dos_ct[k] = web_ct[k]
        elif k in legacy_extra:
            dos_ct[k] = legacy_extra[k]
    for post in posts:
        sid = post["source_id"]
        if sid not in dos_ct and sid not in ct_order:
            # Include newly ingested posts automatically while preserving baseline parity
            if len(posts) > 236 or not ct_order:
                dos_ct[sid] = web_ct[sid]

    web_meta = {
        "sourceCount": len(web_sources),
        "spineCount": len(web_sources),
        "witnessCount": sum(1 for p in web_sources if p.get("is_witness")),
        "productPrimaryCount": sum(1 for p in web_sources if p.get("is_product_primary")),
        "version": web_view["meta_version"],
    }

    web_data = {
        "sources": web_sources,
        "chapters": web_view["chapters"],
        "productCases": web_view["productCases"],
        "meta": web_meta,
    }

    dos_data = {
        "sources": dos_sources,
        "chapters": dos_view["chapters"],
        "case_defs": dos_view["case_defs"],
        "case_order": dos_view["case_order"],
    }

    compact_utf8 = lambda obj: json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    default_utf8 = lambda obj: json.dumps(obj, ensure_ascii=False)

    post_count = str(len(posts))
    vthumb_json = compact_utf8(vthumb)

    web_tokens = {
        "/*__VTHUMB_JSON__*/": vthumb_json,
        "/*__WEB_DATA_JSON__*/": default_utf8(web_data),
        "/*__DOT_STYLE_JSON__*/": compact_utf8(dot_style),
        "/*__DOT_SIZE_JSON__*/": compact_utf8(dot_size),
        "/*__WEB_CONTENT_TYPE_JSON__*/": compact_utf8(web_ct),
        "/*__BAKED_POS_JSON__*/": compact_utf8(baked_pos),
        "/*__VENN_JSON__*/": compact_utf8(web_view["venn"]),
        "/*__CASE_COPY_JSON__*/": default_utf8(web_view["case_copy"]),
        "/*__WEB_UP_JSON__*/": compact_utf8(web_up),
        "__POST_COUNT__": post_count,
    }

    dos_tokens = {
        "/*__DSMV_PICKS_JSON__*/": default_utf8(dos_view["dsmv_picks"]),
        "/*__VTHUMB_JSON__*/": vthumb_json,
        "/*__DOSSIER_DATA_JSON__*/": default_utf8(dos_data),
        "/*__DOSSIER_UP_JSON__*/": compact_utf8(dos_up),
        "/*__DOSSIER_CONTENT_TYPE_JSON__*/": compact_utf8(dos_ct),
        "__POST_COUNT__": post_count,
    }

    return web_tokens, dos_tokens


def render_template(template_path: pathlib.Path, tokens: dict[str, str]) -> str:
    html = template_path.read_text(encoding="utf-8")
    for marker, value in tokens.items():
        if marker not in html:
            raise ValueError(f"Template {template_path.name} missing marker {marker}")
        html = html.replace(marker, value)
    return html


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_all(
    repo_root: pathlib.Path = REPO_ROOT,
    check_only: bool = False,
) -> tuple[bool, dict[str, Any]]:
    corpus_path = repo_root / "data" / "corpus.json"
    thumbs_dir = repo_root / "thumbs"
    web_tpl = repo_root / "templates" / "evidence_web.template.html"
    dos_tpl = repo_root / "templates" / "linear_dossier.template.html"
    web_out = repo_root / "investigation_atlas_evidence_web_v2_31_mobile.html"
    dos_out = repo_root / "investigation_atlas_linear_dossier_v3_6_mobile.html"

    corpus = load_corpus(corpus_path)
    errors, warnings = validate_corpus(corpus, thumbs_dir)
    if errors:
        return False, {"errors": errors, "warnings": warnings}

    web_tokens, dos_tokens = build_view_payloads(corpus)
    web_html = render_template(web_tpl, web_tokens)
    dos_html = render_template(dos_tpl, dos_tokens)

    outputs = [
        ("evidence_web", web_out, web_html),
        ("linear_dossier", dos_out, dos_html),
    ]

    summary: dict[str, Any] = {
        "post_count": len(corpus["posts"]),
        "vthumb_count": len(corpus.get("vthumb", {})),
        "warnings": warnings,
        "files": {},
    }

    out_of_sync: list[str] = []
    for key, out_path, rendered in outputs:
        new_sha = sha256_text(rendered)
        existing_sha = sha256_text(out_path.read_text(encoding="utf-8")) if out_path.exists() else None
        changed = new_sha != existing_sha
        summary["files"][key] = {
            "path": str(out_path),
            "bytes": len(rendered.encode("utf-8")),
            "sha256": new_sha,
            "changed": changed,
        }
        if check_only:
            if changed:
                out_of_sync.append(out_path.name)
        else:
            if changed:
                out_path.write_text(rendered, encoding="utf-8")

    if check_only and out_of_sync:
        summary["out_of_sync"] = out_of_sync
        return False, summary

    return True, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Investigation Atlas HTML views from data/corpus.json")
    parser.add_argument("--check", action="store_true", help="Validate and exit non-zero if committed HTML is out of sync")
    parser.add_argument("--validate", action="store_true", help="Validate corpus schema and rebuild HTML outputs")
    parser.add_argument("--repo-root", type=pathlib.Path, default=REPO_ROOT, help="Override repository root directory")
    args = parser.parse_args(argv)

    ok, summary = build_all(repo_root=args.repo_root, check_only=args.check)
    for w in summary.get("warnings", []):
        print(f"WARN: {w}", file=sys.stderr)

    if not ok:
        for e in summary.get("errors", []):
            print(f"ERROR: {e}", file=sys.stderr)
        if summary.get("out_of_sync"):
            print(f"OUT OF SYNC: {', '.join(summary['out_of_sync'])}", file=sys.stderr)
        return 1

    mode = "CHECK OK" if args.check else "BUILD OK"
    print(f"{mode}: {summary['post_count']} posts, {summary['vthumb_count']} video thumbs")
    for key, info in summary["files"].items():
        status = "updated" if info["changed"] else "unchanged"
        print(f"  {key:14s}: {info['bytes']:>9,} bytes  sha256={info['sha256'][:12]}  ({status})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
