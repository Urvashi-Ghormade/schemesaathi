"""Rule-based eligibility engine (deterministic: the LLM never decides eligibility)."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

# rule key -> (profile field, comparison)
FIELD_MAP = {"min_age": "age", "max_age": "age"}


def load_json(name):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


def _check_condition(profile, key, value):
    """Return True / False, or None if the profile does not have this info yet."""
    field = FIELD_MAP.get(key, key)
    actual = profile.get(field)
    if actual is None:
        return None
    if key == "min_age":
        return actual >= value
    if key == "max_age":
        return actual <= value
    return actual == value


def _check_rule(profile, rule):
    """One rule = AND of conditions. Returns (status, missing_fields)."""
    missing, failed = [], False
    for key, value in rule.items():
        result = _check_condition(profile, key, value)
        if result is None:
            missing.append(FIELD_MAP.get(key, key))
        elif result is False:
            failed = True
    if failed:
        return "no", []
    if missing:
        return "unknown", missing
    return "yes", []


def check_scheme(profile, rules):
    """Rules of a scheme are OR-ed. Status: eligible / maybe / not_eligible."""
    maybe_missing = []
    for rule in rules:
        status, missing = _check_rule(profile, rule)
        if status == "yes":
            return {"status": "eligible", "missing": []}
        if status == "unknown":
            maybe_missing.extend(m for m in missing if m not in maybe_missing)
    if maybe_missing:
        return {"status": "maybe", "missing": maybe_missing}
    return {"status": "not_eligible", "missing": []}


def check_all(profile):
    rules = load_json("rules.json")
    results = []
    for s in load_json("schemes.json"):
        res = check_scheme(profile, rules.get(s["name"], []))
        results.append({
            "scheme": s["name"],
            "display": s.get("display"),
            "status": res["status"],
            "missing_info": res["missing"],
            "benefits": s["benefits"],
            "documents": s["documents"],
            "official_link": s["official_link"],
        })
    return results


if __name__ == "__main__":
    def ask_bool(q):
        return input(q + " (y/n): ").strip().lower() == "y"

    p = {
        "age": int(input("Umar: ")),
        "gender": input("Gender (male/female): ").strip().lower(),
        "occupation": input("Kaam (kisan/student/other): ").strip().lower(),
        "has_land": ask_bool("Kheti ki zameen hai?"),
        "is_poor": ask_bool("Gareeb/BPL parivar se hain?"),
        "has_lpg": ask_bool("Ghar me LPG connection hai?"),
        "has_bank": ask_bool("Bank account hai?"),
        "taxpayer": ask_bool("Income tax dete hain?"),
        "has_business": ask_bool("Chhota business hai ya shuru karna hai?"),
    }
    for r in check_all(p):
        if r["status"] == "eligible":
            print("-", r["scheme"], "->", r["official_link"])
