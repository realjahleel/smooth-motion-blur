"""Push modrinth/description.md as the Modrinth project body (PATCH /project/{id}).

  python3 scripts/ci/sync_description.py [--dry-run]

Skips the request when the body on Modrinth is already identical.
Needs MODRINTH_TOKEN with the PROJECT_WRITE scope unless --dry-run.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from publish_modrinth import API, PROJECT_ID  # noqa: E402

DESCRIPTION = common.ROOT / "modrinth" / "description.md"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    body = DESCRIPTION.read_text(encoding="utf-8")
    current = common.get_json(f"{API}/project/{PROJECT_ID}").get("body", "")
    if current.strip() == body.strip():
        print("Modrinth description is already up to date.")
        return
    if args.dry_run:
        print(f"Would update the Modrinth description ({len(current)} -> {len(body)} chars).")
        return
    tok = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not tok:
        raise SystemExit("ERROR: MODRINTH_TOKEN is not set.")
    status, _ = common.http(
        "PATCH", f"{API}/project/{PROJECT_ID}",
        data=json.dumps({"body": body}).encode("utf-8"),
        headers={"Authorization": tok, "Content-Type": "application/json"})
    print(f"Modrinth description updated (HTTP {status}).")


if __name__ == "__main__":
    main()
