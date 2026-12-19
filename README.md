# Investigation Atlas

Data-driven static build pipeline for the **Investigation Atlas** (Evidence Web + Linear Dossier), published as single-file offline HTML on GitHub Pages.

- **Evidence Web**: `investigation_atlas_evidence_web_v2_31_mobile.html` (served via `index.html`)
- **Linear Dossier**: `investigation_atlas_linear_dossier_v3_6_mobile.html`

## Directory Layout

```text
.
├── data/
│   ├── corpus.json          # Canonical single source of truth for all posts & view metadata
│   ├── SCHEMA.md            # Field schema, taxonomy enums, and real post example
│   └── inbox/               # Drop new .json post batches here (processed files move to inbox/processed/)
├── templates/
│   ├── evidence_web.template.html
│   └── linear_dossier.template.html
├── scripts/
│   ├── build_atlas.py       # Standard-library builder & validator (--validate, --check)
│   ├── ingest_posts.py      # Deduplicates, optionally labels/fetches thumbs, places dots, rebuilds
│   └── watch_inbox_4070.py  # Local Windows/Linux folder watcher for RTX 4070 Ollama/vLLM labeling
├── thumbs/                  # Bundled WebP video preview thumbnails (<tweet_id>.webp)
└── .github/workflows/
    └── build-and-deploy.yml # Auto-ingests data/inbox/, validates, rebuilds HTML, pushes [skip ci]
```

## Local Build & Validation

No third-party Python packages are required for normal builds:

```bash
python3 scripts/build_atlas.py --validate   # validate corpus.json and regenerate both HTML files
python3 scripts/build_atlas.py --check      # exit non-zero if validation fails or HTML is out of sync
```

## Three Ways to Add New Posts

### 1. Drop Pre-Labeled JSON into `data/inbox/`
Add a `.json` file matching `data/SCHEMA.md` to `data/inbox/` and push to `main` (or run `python3 scripts/ingest_posts.py --fetch-thumbs` locally). GitHub Actions automatically deduplicates by `tweet_id`, places each post cleanly inside its assigned chapter circle, moves the processed file to `data/inbox/processed/`, rebuilds both HTML files, and pushes back to `main` with `[skip ci]` so GitHub Pages republishes automatically.

### 2. Run the Local RTX 4070 Watcher (`scripts/watch_inbox_4070.py`)
Watch a local folder for raw X bookmark / `xarchive` exports, classify them locally using Ollama or any OpenAI-compatible server on your RTX 4070, rebuild the HTML, and push to GitHub:

```powershell
python scripts\watch_inbox_4070.py `
  --watch-dir "C:\Users\erict\Desktop\Atlas_Inbox" `
  --api-url http://127.0.0.1:11434/v1 `
  --model qwen2.5:14b `
  --fetch-thumbs `
  --git-push
```

### 3. Automatic Labeling in GitHub Actions
In **Settings -> Secrets and variables -> Actions**, add:
- `ATLAS_LLM_API_URL` (e.g. `https://api.x.ai/v1` or any OpenAI-compatible base URL)
- `ATLAS_LLM_API_KEY`
- `ATLAS_LLM_MODEL`

When those secrets are set, pushing raw unlabeled `.json` exports into `data/inbox/` lets GitHub Actions classify, place, rebuild, and publish them automatically.
