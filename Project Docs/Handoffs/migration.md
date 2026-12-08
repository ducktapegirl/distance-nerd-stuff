# Migration notes — extracted from `Experiments`

This repo was split out of a different repo that had a mix of early Claude experimentation projects/scratch work. Running Log and Strava Data were two ideas that I eventually merged.

## What came over

- `strava-data/` (incl. `data/`, ~40 MB of activity/stream/lap CSVs)
- `strava-export/` (older one-off export tool)
- `running-log/` (minus its `.netlify/` link — see below)
- `Claude Design/design_handoff_running_log/`
- `running-log/running_log_story_handoff.md` (was in `Create Presentations/`)
- `Agent Strava Plan.md`, `Claude's Log.md`
- `.github/workflows/strava-fetch.yml`
- `.claude/agents/strava-*.md`, `.claude/commands/{strava,strava-segments,requirements}.md`, and local `.claude/{settings.json,settings.local.json,launch.json}` (gitignored)

Fresh git history — the old history stays in `Experiments`.

## What deliberately did **not** come over

- **Netlify hook** (`.netlify/`, `running-log/.netlify/`). Deploy is being replaced by a GitHub Action — see `.github/workflows/deploy.yml`.
- `/reflect` + `document_work.py` were **elevated to a global Claude skill** at `~/.claude/skills/reflect/` (shared across all projects on this machine; not stored in this repo). `Claude's Log.md` itself did come over.
- All MATLAB/Simscape and other unrelated experiments.

## Manual setup checklist

1. **GitHub Actions secrets** — recreate on `ducktapegirl/distance-nerd-stuff` for `strava-fetch.yml`
   (they previously lived only on the `Experiments` repo):
   ```bash
   gh secret set STRAVA_CLIENT_ID      --repo ducktapegirl/distance-nerd-stuff
   gh secret set STRAVA_CLIENT_SECRET  --repo ducktapegirl/distance-nerd-stuff
   gh secret set STRAVA_REFRESH_TOKEN  --repo ducktapegirl/distance-nerd-stuff
   gh secret set GH_PAT                --repo ducktapegirl/distance-nerd-stuff   # PAT with Secrets: write (token rotation)
   gh secret set SMTP_USER            --repo ducktapegirl/distance-nerd-stuff
   gh secret set SMTP_PASSWORD        --repo ducktapegirl/distance-nerd-stuff
   gh secret set ALERT_TO             --repo ducktapegirl/distance-nerd-stuff
   ```
1b. **Private data repo** (since 2026-12). The raw Strava data lives in the **private**
   `ducktapegirl/distance-nerd-data`, not in this public repo. Set it up as follows:
   - **Clone it locally** into the folder every script reads:
     `git clone git@github.com:ducktapegirl/distance-nerd-data strava-data/data`
   - **Add two SSH deploy keys** on the data repo, and store each private half as a secret on
     this repo:
     ```bash
     ssh-keygen -t ed25519 -N "" -C "dns-data-write" -f data_write
     ssh-keygen -t ed25519 -N "" -C "dns-data-read"  -f data_read
     gh repo deploy-key add data_write.pub --repo ducktapegirl/distance-nerd-data --allow-write --title "fetch (write)"
     gh repo deploy-key add data_read.pub  --repo ducktapegirl/distance-nerd-data --title "deploy + PR checks (read)"
     gh secret set DATA_WRITE_KEY --repo ducktapegirl/distance-nerd-stuff < data_write
     gh secret set DATA_READ_KEY  --repo ducktapegirl/distance-nerd-stuff < data_read
     ```
     Then delete the four local key files.
   - **Check `privacy_zones.json`.** It lives in the data repo and lists the home zones that
     `strava.html` trims. The Strava build refuses to run without it. Re-pick the zones with
     `uv run python tools/find_home_clusters.py`; its output prints to the terminal only.
   - **Check `privacy_terms.json`.** Also in the data repo: the words (home ZIP, neighborhood)
     that `strava-data/qa.py` makes sure no published page contains. Keeping them there is what
     keeps them out of this public repo; the check fails if the file is missing.
   - **Cloud sessions:** add the data repo to the Claude GitHub App installation, attach it
     alongside this repo, then run `uv run python tools/link_data.py`.
2. **`frontend-design` plugin** — enable via `/plugin` so the Strava viz/ideation agents can use it.
3. **Deploy workflow** — finish `.github/workflows/deploy.yml` (pick Netlify / GitHub Pages / Cloudflare Pages, add its secret, remove the `if: false` guard).
4. **Local Strava fetch (optional)** — to run `strava-data/fetch.py` locally, create `strava-data/.env` + `.strava_tokens.json` (gitignored), or reuse the credentials in `strava-export/`.
5. **Python env** — use the bare `python` (3.13 venv with plotly/pandas) for `build_dashboard.py`.
6. **Merge the cleanup branch in `Experiments`** — the migrated files were removed there on branch `chore/extract-endurance-logs` (not pushed/merged automatically). Merge it once you've confirmed this repo is good.
