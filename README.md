# Spotify Playlist Daily Monitor

A project to identify and monitor Spotify playlists that genuinely update with new songs every day, using real git history from the [mackorone/spotify-playlist-archive](https://github.com/mackorone/spotify-playlist-archive) project as the source of truth.

---

## How We Know What Updates Daily

### The Archive

[mackorone/spotify-playlist-archive](https://github.com/mackorone/spotify-playlist-archive) is an open-source project that has been automatically snapshotting public Spotify playlists every day since 2019. It tracks **9,195 playlists** across two repos:

| Repo | Size | Status |
|------|------|--------|
| [spotify-playlist-archive](https://github.com/mackorone/spotify-playlist-archive) | ~105 GB | Last run: Jan 2026 |
| [spotify-playlist-archive-2](https://github.com/mackorone/spotify-playlist-archive-2) | ~12 GB | Active — runs daily |

Each daily run commits file changes for every playlist whose tracks changed. This gives us a ground truth: **if a playlist's file was committed, it changed that day.**

### The Verification Method

Rather than guessing by playlist name (e.g. assuming "Daily Mix" updates daily), we used the GitHub compare API to diff 4 consecutive daily runs:

```
Run 109  Apr 30, 2026
Run 110  May 1,  2026
Run 111  May 2,  2026
Run 112  May 3,  2026
Run 113  May 4,  2026
```

We compared each consecutive pair and extracted the playlist IDs whose `playlists/cumulative/*.md` files changed. Only playlists that appeared in **all 4 diffs** were kept — meaning they changed every single day without exception.

```
e.g. compare Run 112 → Run 113:
  gh api repos/mackorone/spotify-playlist-archive-2/compare/{old}...{new}
  → 300 files changed (API cap)
  → 150 unique playlist IDs extracted
```

### Why the Numbers Are Approximate

GitHub's compare API returns a maximum of **300 files per diff**. Each playlist produces 2 files per change (`cumulative/*.md` + `cumulative/*.json`), so we see at most **150 playlists per diff**. The true daily count is higher — playlists like Today's Top Hits are confirmed daily by their own git log but fell outside the cap in our sample window.

---

## What Updates Daily

### Verified via git diff (89 playlists)

These playlists changed in all 4 consecutive diffs. See [`playlists/daily_playlists.json`](playlists/daily_playlists.json) for the full machine-readable list.

#### Top 50 — Country Charts (63 playlists)

Spotify's official daily Top 50 chart for each country. Every country's chart turns over tracks daily based on streaming counts.

| Name | Spotify ID |
|------|------------|
| Top 50 - Argentina | 37i9dQZEVXbMMy2roB9myp |
| Top 50 - Australia | 37i9dQZEVXbJPcfkRz0wJ0 |
| Top 50 - Austria | 37i9dQZEVXbKNHh6NIXu36 |
| Top 50 - Belarus | 37i9dQZEVXbIYfjSLbWr4V |
| Top 50 - Belgium | 37i9dQZEVXbJNSeeHswcKB |
| Top 50 - Bolivia | 37i9dQZEVXbJqfMFK4d691 |
| Top 50 - Brazil | 37i9dQZEVXbMXbN3EUUhlg |
| Top 50 - Bulgaria | 37i9dQZEVXbNfM2w2mq1B8 |
| Top 50 - Canada | 37i9dQZEVXbKj23U1GF4IR |
| Top 50 - Chile | 37i9dQZEVXbL0GavIqMTeb |
| Top 50 - Colombia | 37i9dQZEVXbOa2lmxNORXQ |
| Top 50 - Costa Rica | 37i9dQZEVXbMZAjGMynsQX |
| Top 50 - Czech Republic | 37i9dQZEVXbIP3c3fqVrJY |
| Top 50 - Denmark | 37i9dQZEVXbL3J0k32lWnN |
| Top 50 - Dominican Republic | 37i9dQZEVXbKAbrMR8uuf7 |
| Top 50 - Ecuador | 37i9dQZEVXbJlM6nvL1nD1 |
| Top 50 - Egypt | 37i9dQZEVXbLn7RQmT5Xv2 |
| Top 50 - El Salvador | 37i9dQZEVXbLxoIml4MYkT |
| Top 50 - Estonia | 37i9dQZEVXbLesry2Qw2xS |
| Top 50 - Finland | 37i9dQZEVXbMxcczTSoGwZ |
| Top 50 - Germany | 37i9dQZEVXbJiZcmkrIHGU |
| Top 50 - Global | 37i9dQZEVXbMDoHDwVN2tF |
| Top 50 - Greece | 37i9dQZEVXbJqdarpmTJDL |
| Top 50 - Guatemala | 37i9dQZEVXbLy5tBFyQvd4 |
| Top 50 - Honduras | 37i9dQZEVXbJp9wcIM9Eo5 |
| Top 50 - Hong Kong | 37i9dQZEVXbLwpL8TjsxOG |
| Top 50 - Hungary | 37i9dQZEVXbNHwMxAkvmF8 |
| Top 50 - Iceland | 37i9dQZEVXbKMzVsSGQ49S |
| Top 50 - India | 37i9dQZEVXbLZ52XmnySJg |
| Top 50 - Ireland | 37i9dQZEVXbKM896FDX8L1 |
| Top 50 - Israel | 37i9dQZEVXbJ6IpvItkve3 |
| Top 50 - Japan | 37i9dQZEVXbKXQ4mDTEBXq |
| Top 50 - Latvia | 37i9dQZEVXbJWuzDrTxbKS |
| Top 50 - Lithuania | 37i9dQZEVXbMx56Rdq5lwc |
| Top 50 - Luxembourg | 37i9dQZEVXbKGcyg6TFGx6 |
| Top 50 - Malaysia | 37i9dQZEVXbJlfUljuZExa |
| Top 50 - Morocco | 37i9dQZEVXbJU9eQpX8gPT |
| Top 50 - Netherlands | 37i9dQZEVXbKCF6dqVpDkS |
| Top 50 - New Zealand | 37i9dQZEVXbM8SIrkERIYl |
| Top 50 - Nicaragua | 37i9dQZEVXbISk8kxnzfCq |
| Top 50 - Norway | 37i9dQZEVXbJvfa0Yxg7E7 |
| Top 50 - Panama | 37i9dQZEVXbKypXHVwk1f0 |
| Top 50 - Paraguay | 37i9dQZEVXbNOUPGj7tW6T |
| Top 50 - Peru | 37i9dQZEVXbJfdy5b0KP7W |
| Top 50 - Poland | 37i9dQZEVXbN6itCcaL3Tt |
| Top 50 - Portugal | 37i9dQZEVXbKyJS56d1pgi |
| Top 50 - Romania | 37i9dQZEVXbNZbJ6TZelCq |
| Top 50 - Saudi Arabia | 37i9dQZEVXbLrQBcXqUtaC |
| Top 50 - Singapore | 37i9dQZEVXbK4gjvS1FjPY |
| Top 50 - Slovakia | 37i9dQZEVXbKIVTPX9a2Sb |
| Top 50 - South Africa | 37i9dQZEVXbMH2jvi6jvjk |
| Top 50 - South Korea | 37i9dQZEVXbNxXF4SkHj9F |
| Top 50 - Spain | 37i9dQZEVXbNFJfN1Vw8d9 |
| Top 50 - Sweden | 37i9dQZEVXbLoATJ81JYXz |
| Top 50 - Switzerland | 37i9dQZEVXbJiyhoAPEfMK |
| Top 50 - Taiwan | 37i9dQZEVXbMnZEatlMSiu |
| Top 50 - Thailand | 37i9dQZEVXbMnz8KIWsvf9 |
| Top 50 - Turkey | 37i9dQZEVXbIVYVBNw9D5K |
| Top 50 - UAE | 37i9dQZEVXbM4UZuIrvHvA |
| Top 50 - Ukraine | 37i9dQZEVXbKkidEfWYRuD |
| Top 50 - United Kingdom | 37i9dQZEVXbLnolsZ8PSNw |
| Top 50 - USA | 37i9dQZEVXbLRQDuF5jeBp |
| Top 50 - Vietnam | 37i9dQZEVXbLdGSmz6xilI |

#### Viral 50 — Country Charts (19 playlists)

Spotify's official daily Viral 50 chart per country — tracks ranked by number of unique listeners relative to total streams.

| Name | Spotify ID |
|------|------------|
| Viral 50 - Andorra | 37i9dQZEVXbMxjQJh4Um8T |
| Viral 50 - Argentina | 37i9dQZEVXbJajpaXyaKll |
| Viral 50 - Australia | 37i9dQZEVXbO5MSE9RdfN2 |
| Viral 50 - Austria | 37i9dQZEVXbKxYYIUIgn7V |
| Viral 50 - Belarus | 37i9dQZEVXbK2SUzp56yYx |
| Viral 50 - Belgium | 37i9dQZEVXbJx9hUtTN0Sj |
| Viral 50 - Bolivia | 37i9dQZEVXbMTKZuy8ORFV |
| Viral 50 - Brazil | 37i9dQZEVXbMOkSwG072hV |
| Viral 50 - Bulgaria | 37i9dQZEVXbJcpVBLdFV7m |
| Viral 50 - Canada | 37i9dQZEVXbKfIuOAZrk7G |
| Viral 50 - Chile | 37i9dQZEVXbJs8e2vk15a8 |
| Viral 50 - Costa Rica | 37i9dQZEVXbKOefHPXPMyf |
| Viral 50 - Global | 37i9dQZEVXbLiRSasKsNU9 |
| Viral 50 - Honduras | 37i9dQZEVXbNpKdqfZ9Upp |
| Viral 50 - Mexico | 37i9dQZEVXbLuUZrygauiA |
| Viral 50 - Netherlands | 37i9dQZEVXbMQaPQjt027d |
| Viral 50 - Slovakia | 37i9dQZEVXbK3Iy2zvpfp4 |
| Viral 50 - United Kingdom | 37i9dQZEVXbL3DLHfQeDmV |
| Viral 50 - USA | 37i9dQZEVXbKuaTI1Z1Afx |

#### Top Songs (4 playlists)

| Name | Spotify ID |
|------|------------|
| Top Songs - Bolivia | 37i9dQZEVXbJgjCMawPquO |
| Top Songs - Colombia | 37i9dQZEVXbL1Fl8vdBUba |
| Top Songs - Global | 37i9dQZEVXbNG2KDcFcKOF |
| Top Songs - United Kingdom | 37i9dQZEVXbMwmF30ppw50 |

#### Other Confirmed Daily (3 playlists)

| Name | Spotify ID |
|------|------------|
| 30 Days of New Unsigned Music | 1c66mgdrPmio97QsJHNN2M |
| Release Radar (@ajcooke94) | 37i9dQZEVXbh0ciM216Os7 |
| Rock Music Hits | 0HYrV7yGRYO79oVRILcrqr |

---

### Also Daily — Confirmed by Individual Git Log

These playlists update every day per their own commit history in archive-2, but fell outside the 300-file API cap during our 4-day diff window:

| Name | Spotify ID | Verification |
|------|------------|-------------|
| Today's Top Hits | 37i9dQZF1DXcBWIGoYBM5M | 10/10 consecutive daily commits |
| Viral 50 - Global (confirmed twice) | 37i9dQZEVXbLiRSasKsNU9 | same |
| New Music Daily | 40iAGsoglYqgoY3UsDOciO | 3/3 recent commits |

---

## Project Structure

```
spotify-playlist-archive/
├── README.md                        ← this file
├── archive.py                       ← script to fetch & snapshot playlists locally
├── requirements.txt
├── .env.example                     ← Spotify API credentials template
└── playlists/
    ├── README.md                    ← full table of verified daily playlists
    ├── daily_playlists.json         ← machine-readable, categorized by type
    └── snapshots/                   ← created by archive.py on local runs
        └── {playlist_name}/
            └── {YYYY-MM-DD}.json
```

---

## Daily Monitoring Routine

A remote Claude Code agent runs every day at **7:00 AM Nairobi time (4:00 AM UTC)**.

- **Routine ID:** `trig_01LTWAadBiqg1T2zPhdL7ddr`
- **Manage:** https://claude.ai/code/routines/trig_01LTWAadBiqg1T2zPhdL7ddr
- **Source:** `github.com/mackorone/spotify-playlist-archive-2`
- **What it does:** Shallow-clones the archive, diffs the latest commit against the previous day, and reports new/removed tracks per playlist.

---

## Running Locally

### Prerequisites

1. Create a Spotify app at https://developer.spotify.com/dashboard
2. Copy `.env.example` to `.env` and fill in your credentials:
   ```
   SPOTIPY_CLIENT_ID=your_client_id
   SPOTIPY_CLIENT_SECRET=your_client_secret
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Run

```bash
python3 archive.py
```

Snapshots are saved to `playlists/snapshots/`. Each run diffs against the previous day and prints new and removed tracks per playlist.

---

## Re-verifying the List

To re-run the verification yourself and update the list with fresh data:

```bash
# Get last 5 run SHAs from archive-2
gh api "repos/mackorone/spotify-playlist-archive-2/commits?per_page=6" \
  | python3 -c "import json,sys; [print(c['sha'], c['commit']['committer']['date'][:10]) for c in json.load(sys.stdin)]"

# Compare two consecutive runs
gh api "repos/mackorone/spotify-playlist-archive-2/compare/{OLD_SHA}...{NEW_SHA}" \
  | python3 -c "
import json, sys, re
data = json.load(sys.stdin)
ids = set()
for f in data.get('files', []):
    m = re.search(r'playlists/cumulative/([A-Za-z0-9]+)\.md', f['filename'])
    if m: ids.add(m.group(1))
print(len(ids), 'playlists changed')
for pid in sorted(ids): print(pid)
"
```

Playlists that appear in 4+ consecutive diffs are genuinely daily.

---

## Data Freshness

| Item | Last Updated |
|------|-------------|
| Verified playlist list | 2026-05-04 |
| Verification window | Apr 30 – May 4, 2026 (4 diffs) |
| Archive-2 last run | 2026-05-04 (Run 113) |
