"""Measure retrieval accuracy. Run: python evaluate.py  (put the numbers in your README/resume)."""
from retriever import Retriever

CASES = [
    ("kisan ko saal me 6000 rupaye kaise milte hain", "PM-KISAN"),
    ("farmer income support scheme", "PM-KISAN"),
    ("fasal kharab hone par bima", "PM Fasal Bima Yojana"),
    ("crop insurance for farmers", "PM Fasal Bima Yojana"),
    ("health insurance 5 lakh", "Ayushman Bharat PM-JAY"),
    ("ilaj ke liye bima yojana", "Ayushman Bharat PM-JAY"),
    ("free LPG gas connection for poor women", "PM Ujjwala Yojana"),
    ("muft gas cylinder connection", "PM Ujjwala Yojana"),
    ("savings scheme for daughter", "Sukanya Samriddhi Yojana"),
    ("beti ke naam khata", "Sukanya Samriddhi Yojana"),
    ("pension after 60 years", "Atal Pension Yojana"),
    ("budhape me monthly pension", "Atal Pension Yojana"),
    ("zero balance bank account kaise khole", "PM Jan Dhan Yojana"),
    ("sasta accident insurance", "PM Suraksha Bima Yojana"),
    ("life insurance 2 lakh maut cover", "PM Jeevan Jyoti Bima Yojana"),
    ("business loan bina guarantee", "PM Mudra Yojana"),
    ("dukaan kholne ke liye loan", "PM Mudra Yojana"),
    # Hindi (Devanagari)
    ("किसान को सालाना 6000 रुपये कैसे मिलते हैं", "PM-KISAN"),
    ("फसल खराब होने पर बीमा", "PM Fasal Bima Yojana"),
    ("इलाज के लिए 5 लाख का स्वास्थ्य बीमा", "Ayushman Bharat PM-JAY"),
    ("मुफ्त गैस कनेक्शन", "PM Ujjwala Yojana"),
    ("बेटी के लिए बचत खाता", "Sukanya Samriddhi Yojana"),
    ("बुढ़ापे में हर महीने पेंशन", "Atal Pension Yojana"),
    ("ज़ीरो बैलेंस बैंक खाता", "PM Jan Dhan Yojana"),
    ("दुकान खोलने के लिए बिना गारंटी लोन", "PM Mudra Yojana"),
]

r = Retriever()
top1 = top3 = 0
for query, expected in CASES:
    names = [s["name"] for s, _ in r.search(query, k=3)]
    top1 += names[0] == expected
    top3 += expected in names
    print(("OK  " if names[0] == expected else "MISS"), query, "->", names[0])
n = len(CASES)
print(f"\nMode: {r.mode} | Top-1 accuracy: {top1}/{n} ({100*top1//n}%) | Top-3: {top3}/{n} ({100*top3//n}%)")
