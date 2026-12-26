"""Check a career-data folder against references/kb-format.md. Standard library only."""
import json
import re
import sys
from pathlib import Path

ITEM_TYPES = {"role", "project", "education", "certification", "award", "volunteer", "other"}
STATUSES = {"pending", "confirmed", "declined"}
KINDS = {"action", "result", "scope", "skill"}
OWNERSHIP = {"solo", "lead", "contributor", "team"}
SOURCES = {"user", "file", "link"}
MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def load(path, errors):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        errors.append(f"{path.name}: cannot read JSON ({exc})")
        return None
    if not isinstance(data, dict):
        errors.append(f"{path.name}: top level must be an object")
        return None
    return data


def one_of(value, allowed):
    return isinstance(value, str) and value in allowed


def check(root):
    errors, seen, counts = [], set(), dict.fromkeys(STATUSES, 0)
    profile = load(root / "profile.json", errors)
    if profile is not None:
        if not isinstance(profile.get("name"), str) or not profile["name"].strip():
            errors.append("profile.json: name is required")
        contact = profile.get("contact")
        if not isinstance(contact, dict):
            errors.append("profile.json: contact must be an object")
        else:
            links = contact.get("links", [])
            if not (isinstance(links, list) and all(isinstance(v, str) for v in links)):
                errors.append("profile.json: contact.links must be a list of text")
            if not all(isinstance(contact.get(k) or "", str) for k in ("email", "phone", "location")):
                errors.append("profile.json: email, phone and location must be text")

    for path in sorted((root / "items").glob("*.json")):
        item = load(path, errors)
        if item is None:
            continue
        where = path.name
        if item.get("id") != path.stem:
            errors.append(f"{where}: id must be '{path.stem}'")
        if not one_of(item.get("type"), ITEM_TYPES):
            errors.append(f"{where}: unknown type {item.get('type')!r}")
        if not item.get("title"):
            errors.append(f"{where}: title is required")
        start, end = item.get("start"), item.get("end")
        for key, value in (("start", start), ("end", end)):
            if value is None or (key == "end" and value == "present"):
                continue
            if not (isinstance(value, str) and MONTH.fullmatch(value)):
                errors.append(f"{where}: {key} must be YYYY-MM, got {value!r}")
        if all(isinstance(v, str) and MONTH.fullmatch(v) for v in (start, end)) and end < start:
            errors.append(f"{where}: end is before start")

        facts = item.get("facts")
        if not isinstance(facts, list):
            errors.append(f"{where}: facts must be a list")
            continue
        for number, fact in enumerate(facts, 1):
            if not isinstance(fact, dict):
                errors.append(f"{where}: fact {number} must be an object")
                continue
            fid = fact.get("id")
            label = f"{where}: fact {fid or number}"
            if not isinstance(fid, str) or not fid:
                errors.append(f"{label}: id is required")
            elif fid in seen:
                errors.append(f"{label}: duplicate id")
            else:
                seen.add(fid)
            if not str(fact.get("text") or "").strip():
                errors.append(f"{label}: text is required")
            status = fact.get("status")
            if not one_of(status, STATUSES):
                errors.append(f"{label}: status must be pending, confirmed or declined")
            else:
                counts[status] += 1
            if status == "confirmed" and not DAY.fullmatch(str(fact.get("confirmed_on", ""))):
                errors.append(f"{label}: confirmed facts need confirmed_on (YYYY-MM-DD)")
            source = fact.get("source")
            if not (isinstance(source, dict) and one_of(source.get("type"), SOURCES) and source.get("ref")):
                errors.append(f"{label}: source needs a type (user, file, link) and a ref")
            for key, allowed in (("kind", KINDS), ("ownership", OWNERSHIP)):
                if key in fact and not one_of(fact[key], allowed):
                    errors.append(f"{label}: unknown {key} {fact[key]!r}")
    return errors, counts


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        print("usage: check_kb.py <career-data folder>")
        return 2
    errors, counts = check(Path(sys.argv[1]))
    for error in errors:
        print("ERROR", error)
    print(f"{len(errors)} error(s); facts: " + ", ".join(f"{counts[s]} {s}" for s in sorted(counts)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
