#!/usr/bin/env python3
"""Check skills adapted from websites against the versions recorded in upstream-sites.json.

Some upstreams publish skills only on a web page, with no repository, commit, or
modification date. This compares a hash of each published SKILL.md with the
hash recorded when it was last reviewed, and reports skills the site added.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# Next.js streams page data as `self.__next_f.push([1, "<json string>"])`;
# long strings inside it are framed as `<id>:T<hex length>,<text>`.
PUSH_PATTERN = re.compile(r"self\.__next_f\.push\(\[1,(\".*?\")\]\)</script>", re.S)
FRAME_PATTERN = re.compile(r"(?m)^[0-9a-f]+:T[0-9a-f]+,")
SKILL_PATTERN = re.compile(r"---\nname: ([a-z0-9-]+)\n")


class CheckError(RuntimeError):
    pass


def extract_skills(page: str) -> dict[str, str]:
    skills: dict[str, str] = {}
    for push in PUSH_PATTERN.finditer(page):
        for part in FRAME_PATTERN.split(json.loads(push.group(1))):
            match = SKILL_PATTERN.match(part)
            if match:
                skills[match.group(1)] = part.rstrip() + "\n"
    return skills


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "agent-skills-upstream-check"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--page", type=Path, help="read the site from this saved HTML file instead of fetching it")
    parser.add_argument("--record", action="store_true", help="record the current hashes as reviewed")
    args = parser.parse_args()

    manifest_path = args.root / "upstream-sites.json"
    manifest = json.loads(manifest_path.read_text())
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    artifacts = args.root / ".scratch" / "upstream-sites" / stamp
    review = False

    for site in manifest["sites"]:
        page = args.page.read_text() if args.page else fetch(site["url"])
        published = extract_skills(page)
        if not published:
            raise CheckError(f"{site['url']}: no skills found; the page format may have changed")

        tracked = {entry["name"] for entry in site["skills"]}
        for entry in site["skills"]:
            name = entry["name"]
            text = published.get(name)
            if text is None:
                print(f"REVIEW  {name}: no longer published at {site['url']}")
                review = True
                continue
            current = digest(text)
            if current == entry["reviewedSha256"]:
                print(f"CURRENT {name}")
                continue
            if args.record:
                entry["reviewedSha256"] = current
                print(f"RECORD  {name}")
                continue
            output = artifacts / name
            output.mkdir(parents=True, exist_ok=True)
            (output / "latest.md").write_text(text)
            print(f"REVIEW  {name}: published text changed; compare {output / 'latest.md'} with {entry['local']}")
            review = True

        for name in sorted(set(published) - tracked - set(site.get("ignored", []))):
            output = artifacts / name
            output.mkdir(parents=True, exist_ok=True)
            (output / "latest.md").write_text(published[name])
            print(f"NEW     {name}: published but not tracked; read {output / 'latest.md'}")
            review = True

    if args.record:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    elif review:
        print(f"Artifacts: {artifacts}")
    return 1 if review and not args.record else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (CheckError, OSError, ValueError, KeyError) as error:
        print(f"ERROR   {error}", file=sys.stderr)
        sys.exit(2)
