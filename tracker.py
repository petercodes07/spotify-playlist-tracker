#!/usr/bin/env python3
"""
Spotify Daily Playlist Tracker
Reads from mackorone/spotify-playlist-archive-2 via GitHub.
No credentials required.
"""

import os
import json
import sys
import re
import urllib.request
import urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
except ImportError:
    print("Missing dependencies. Run: pip install -r requirements.txt")
    sys.exit(1)

ROOT = Path(__file__).parent
PLAYLISTS_FILE = ROOT / "playlists" / "daily_playlists.json"
ARCHIVE_REPO = "mackorone/spotify-playlist-archive-2"
RAW_BASE = f"https://raw.githubusercontent.com/{ARCHIVE_REPO}/main"
GH_API = "https://api.github.com"

console = Console()


def gh_headers():
    token = os.getenv("GITHUB_TOKEN", "")
    h = {"Accept": "application/vnd.github+json", "User-Agent": "spotify-playlist-tracker"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def gh_get(path, params=""):
    url = f"{GH_API}{path}" + (f"?{params}" if params else "")
    with urllib.request.urlopen(urllib.request.Request(url, headers=gh_headers())) as r:
        return json.loads(r.read())


def fetch_plain(pid, sha="main"):
    base = RAW_BASE if sha == "main" else f"https://raw.githubusercontent.com/{ARCHIVE_REPO}/{sha}"
    url = f"{base}/playlists/plain/{pid}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spotify-playlist-tracker"})) as r:
        return r.read().decode()


def parse_plain(content):
    tracks = []
    for line in content.splitlines()[3:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split(" -- ")
        tracks.append({"name": parts[0], "artist": parts[1] if len(parts) > 1 else ""})
    return tracks


def load_playlists():
    with open(PLAYLISTS_FILE) as f:
        return json.load(f)


def all_playlists(data):
    return [p for items in data.values() for p in items]


def latest_commits(n=2):
    data = gh_get(f"/repos/{ARCHIVE_REPO}/commits", f"per_page={n}")
    return [(c["sha"], c["commit"]["committer"]["date"][:10]) for c in data]


def changed_playlist_ids(old_sha, new_sha):
    data = gh_get(f"/repos/{ARCHIVE_REPO}/compare/{old_sha}...{new_sha}")
    ids = set()
    for f in data.get("files", []):
        m = re.search(r"playlists/plain/([A-Za-z0-9]+)$", f["filename"])
        if m:
            ids.add(m.group(1))
    return ids


# --- commands ---

def cmd_list(_args):
    data = load_playlists()
    labels = {
        "top_50": "Top 50 — Country Charts",
        "viral_50": "Viral 50 — Country Charts",
        "top_songs": "Top Songs",
        "other": "Other Confirmed Daily",
    }
    for key, items in data.items():
        table = Table(title=f"{labels.get(key, key)} ({len(items)} playlists)", show_lines=False)
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("Spotify ID", style="dim")
        for p in items:
            table.add_row(p["name"], p["id"])
        console.print(table)
        console.print()


def cmd_search(args):
    if not args:
        console.print("[red]Usage:[/] tracker.py search <query>")
        sys.exit(1)
    query = " ".join(args).lower()
    matches = [p for p in all_playlists(load_playlists()) if query in p["name"].lower()]
    if not matches:
        console.print(f"[yellow]No playlists matching '{query}'[/]")
        return
    table = Table(title=f"Matches for '{query}'")
    table.add_column("Name", style="cyan")
    table.add_column("Spotify ID", style="dim")
    for p in matches:
        table.add_row(p["name"], p["id"])
    console.print(table)


def cmd_view(args):
    if not args:
        console.print("[red]Usage:[/] tracker.py view <playlist_id_or_name>")
        sys.exit(1)
    query = " ".join(args).lower()
    match = next(
        (p for p in all_playlists(load_playlists()) if p["id"].lower() == query or query in p["name"].lower()),
        {"id": args[0], "name": args[0]}
    )
    try:
        tracks = parse_plain(fetch_plain(match["id"]))
    except urllib.error.HTTPError as e:
        console.print(f"[red]Not found in archive (HTTP {e.code}).[/]")
        sys.exit(1)

    console.print(Panel(f"[bold]{match['name']}[/bold]\n[dim]{match['id']}[/dim]  •  {len(tracks)} tracks", style="green"))
    table = Table()
    table.add_column("#", style="dim", width=4, justify="right")
    table.add_column("Track", style="cyan")
    table.add_column("Artist")
    for i, t in enumerate(tracks, 1):
        table.add_row(str(i), t["name"], t["artist"])
    console.print(table)


def cmd_diff(_args):
    console.print("Fetching latest archive commits…")
    try:
        commits = latest_commits(2)
    except Exception as e:
        console.print(f"[red]GitHub API error:[/] {e}")
        sys.exit(1)

    new_sha, new_date = commits[0]
    old_sha, old_date = commits[1]
    console.print(f"Comparing [cyan]{old_date}[/] → [cyan]{new_date}[/]\n")

    ids = changed_playlist_ids(old_sha, new_sha)
    tracked = {p["id"]: p["name"] for p in all_playlists(load_playlists())}

    def fetch_pair(pid):
        return pid, parse_plain(fetch_plain(pid, old_sha)), parse_plain(fetch_plain(pid, new_sha))

    results = {}
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(),
                  TextColumn("{task.completed}/{task.total}"), TimeElapsedColumn(), console=console) as progress:
        task = progress.add_task("Fetching changes…", total=len(ids))
        with ThreadPoolExecutor(max_workers=20) as ex:
            for future in as_completed({ex.submit(fetch_pair, pid): pid for pid in ids}):
                try:
                    pid, old, new = future.result()
                    results[pid] = (old, new)
                except Exception:
                    pass
                progress.advance(task)

    console.print()
    changes_found = False
    for pid in sorted(ids, key=lambda x: tracked.get(x, x)):
        if pid not in results:
            continue
        old_names = {t["name"] for t in results[pid][0]}
        new_names = {t["name"] for t in results[pid][1]}
        added, removed = new_names - old_names, old_names - new_names
        if not added and not removed:
            continue
        changes_found = True
        console.print(Panel(f"[bold]{tracked.get(pid, pid)}[/bold]  [dim]+{len(added)} / -{len(removed)}[/dim]", style="blue"))
        for t in sorted(added):
            console.print(f"  [green]+[/] {t}")
        for t in sorted(removed):
            console.print(f"  [red]-[/] {t}")
        console.print()

    if not changes_found:
        console.print("[yellow]No track changes in the latest archive commit.[/]")


COMMANDS = {
    "list":   (cmd_list,   "List all 89 tracked playlists by category"),
    "search": (cmd_search, "Search playlists by name — tracker.py search <query>"),
    "view":   (cmd_view,   "View current tracks — tracker.py view <id|name>"),
    "diff":   (cmd_diff,   "Show track changes from the latest archive commit"),
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        console.print(Panel(
            "[bold green]Spotify Daily Playlist Tracker[/bold green]\n"
            "Powered by mackorone/spotify-playlist-archive-2 · No credentials required.",
            subtitle="Usage: tracker.py <command> [args]"
        ))
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Command", style="cyan bold")
        table.add_column("Description")
        for cmd, (_, desc) in COMMANDS.items():
            table.add_row(cmd, desc)
        console.print(table)
        sys.exit(0)

    COMMANDS[sys.argv[1]][0](sys.argv[2:])


if __name__ == "__main__":
    main()
