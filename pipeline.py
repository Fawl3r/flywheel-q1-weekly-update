#!/usr/bin/env python3
"""Generate -> validate -> publish. No email is sent."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).parent
OUTBOX = ROOT / "outbox"


def load_sources() -> dict:
    return json.loads((ROOT / "source_pack.json").read_text())


def generate(pack: dict, allow_invented: bool) -> dict:
    facts = pack["approved_facts"]
    claims = [
        {"text": facts[0]["text"], "source_id": "s1"},
        {"text": facts[1]["text"], "source_id": "s2"},
        {"text": facts[4]["text"], "source_id": "s5"},
    ]
    if allow_invented:
        claims.append(
            {
                "text": "Andi Cross won a 2026 Pulitzer for climate reporting.",
                "source_id": "s99",
            }
        )
    draft = {
        "subject": f"This week: {pack['member']}",
        "intro": f"A weekly discoverability note for {pack['member']}, {pack['role']}.",
        "claims": claims,
    }
    return draft


def validate(draft: dict, pack: dict) -> dict:
    allowed = {f["id"] for f in pack["approved_facts"]}
    blocked = []
    kept = []
    for claim in draft["claims"]:
        sid = claim.get("source_id")
        if sid not in allowed:
            blocked.append({"claim": claim["text"], "reason": f"unknown source_id {sid!r}"})
        else:
            kept.append(claim)
    return {
        "ok": len(blocked) == 0,
        "kept": kept,
        "blocked": blocked,
        "subject": draft["subject"],
        "intro": draft["intro"],
    }


def publish(result: dict) -> str:
    OUTBOX.mkdir(exist_ok=True)
    dest = OUTBOX / "weekly-update.md"
    if not result["ok"]:
        dest = OUTBOX / "blocked.md"
        lines = ["# Publish blocked", "", "Unapproved claims:"]
        for b in result["blocked"]:
            lines.append(f"- {b['claim']} ({b['reason']})")
        dest.write_text("\n".join(lines) + "\n")
        return str(dest)
    lines = [f"# {result['subject']}", "", result["intro"], "", "## Updates"]
    for c in result["kept"]:
        lines.append(f"- {c['text']} (source {c['source_id']})")
    dest.write_text("\n".join(lines) + "\n")
    return str(dest)


def main() -> None:
    pack = load_sources()
    print("RUN 1 — generate allowed to invent (should block)")
    broken = validate(generate(pack, allow_invented=True), pack)
    print("blocked:", broken["blocked"])
    print("wrote", publish(broken))

    print("\nRUN 2 — generate only from source pack (should publish)")
    fixed = validate(generate(pack, allow_invented=False), pack)
    print("ok:", fixed["ok"])
    print("wrote", publish(fixed))


if __name__ == "__main__":
    main()
