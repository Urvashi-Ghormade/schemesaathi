import json

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def matches(user, rule):
    for key, value in rule.items():
        if key == "min_age":
            ok = user["age"] >= value
        elif key == "max_age":
            ok = user["age"] <= value
        else:
            ok = user.get(key) == value
        if not ok:
            return False
    return True

def ask_age():
    while True:
        text = input("Umar: ").strip()
        if text.isdecimal() and int(text) <= 120:
            return int(text)
        print("Sirf number likhein, jaise 21")

def ask_choice(question, choices):
    while True:
        text = input(f"{question} ({'/'.join(choices)}): ").strip().lower()
        if text in choices:
            return text
        print("Inme se ek likhein:", ", ".join(choices))

def ask(question):
    return ask_choice(question, ["y", "n"]) == "y"

def main():
    user = {
        "age": ask_age(),
        "gender": ask_choice("Gender", ["male", "female"]),
        "occupation": ask_choice("Kaam", ["kisan", "student", "other"]),
        "has_land": ask("Kheti ki zameen hai?"),
        "is_poor": ask("Gareeb/BPL parivar se hain?"),
        "has_lpg": ask("Ghar me LPG connection hai?"),
        "has_bank": ask("Bank account hai?"),
        "taxpayer": ask("Income tax dete hain?"),
    }

    rules = load("data/rules.json")
    found = [s for s in load("data/schemes.json")
             if any(matches(user, r) for r in rules.get(s["name"], []))]

    if not found:
        print("\nIs data me aapke liye koi scheme nahi mili.")
        return

    print("\nAap in schemes ke liye eligible ho sakte hain:")
    for s in found:
        print(f"\n{s['name']}")
        print("  Fayda:", s["benefits"])
        print("  Documents:", ", ".join(s["documents"]))
        print("  Link:", s["official_link"])

if __name__ == "__main__":
    main()