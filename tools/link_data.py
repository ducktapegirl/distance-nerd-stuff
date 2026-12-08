"""Put the private Strava data where the builds expect it: strava-data/data/.

The raw data lives in the PRIVATE repo ducktapegirl/distance-nerd-data, not in
this public one. Locally you clone it once:

    git clone git@github.com:ducktapegirl/distance-nerd-data strava-data/data

In a Claude cloud session, attach distance-nerd-data alongside this repo (the
Claude GitHub App must be installed on it) and run:

    uv run python tools/link_data.py

It does nothing if strava-data/data/ already holds the data. Otherwise it tries,
in order:
  1. a checkout of distance-nerd-data next to this repo (where a session's extra
     repos usually land) -- linked as a directory junction / symlink;
  2. `git clone https://github.com/ducktapegirl/distance-nerd-data`, which goes
     through the session's GitHub credentials if the repo is attached.
If neither works it says so and exits 0: code edits and PRs still work, and the
same-repo PR checks build with the real data in CI. Only local builds, previews
and data analysis need it here.

Stdlib only.
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "strava-data", "data")
REPO = "distance-nerd-data"
URL = "https://github.com/ducktapegirl/%s" % REPO


def has_data(path):
    return os.path.exists(os.path.join(path, "activities.csv"))


def candidates():
    parent = os.path.dirname(ROOT)
    yield os.path.join(parent, REPO)
    home = os.path.expanduser("~")
    yield os.path.join(home, REPO)
    yield os.path.join(home, "repos", REPO)


def link(src):
    if os.path.lexists(DEST):
        if os.listdir(DEST):
            return False
        os.rmdir(DEST)
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", DEST, src], check=True,
                       stdout=subprocess.DEVNULL)
    else:
        os.symlink(src, DEST)
    return True


def main():
    if has_data(DEST):
        print("strava-data/data: present")
        return 0
    for src in candidates():
        if has_data(src) and link(src):
            print("strava-data/data -> %s" % src)
            return 0
    if not os.path.exists(DEST) or not os.listdir(DEST):
        # No credential prompt: a session without access should fall through
        # to the message below, not hang on a login dialog.
        r = subprocess.run(["git", "clone", "--quiet", URL, DEST],
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        if r.returncode == 0 and has_data(DEST):
            print("strava-data/data: cloned %s" % URL)
            return 0
    print("strava-data/data: NOT available. Attach %s to this session (or clone it "
          "locally). Strava builds and previews will not run; code edits and PRs "
          "still work, and PR checks build with the real data in CI." % REPO)
    return 0


if __name__ == "__main__":
    sys.exit(main())
