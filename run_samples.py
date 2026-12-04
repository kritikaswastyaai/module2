"""Run 12 made-up handover reasons through sort_handover and compare with what we expect.

These are stand-ins until Aditya shares the real 12. "Expected" is my own reading of
the ticket rules, so a mismatch means either the code or my expectation needs a look.
"""

from sort_handover import sort_handover

# (reason, expected type, expected urgent)
SAMPLES = [
    ("User wants to book a full body checkup for tomorrow morning.", "booking", False),
    ("Mujhe ghar par blood sample dena hai, kal subah ke liye.", "home_collection", False),
    ("Customer asking kitna lagega for thyroid profile.", "price", False),
    ("User wants to speak with a doctor about abnormal HbA1c report.", "doctor", True),
    ("Patient reports chest pain and wants urgent help.", "other", True),
    ("Inquiry about home sample collection charges and slots for liver test in Kanpur.", "home_collection", False),
    ("Report kab tak aayegi, mera address bhi update karna hai.", "other", False),
    ("User wants to reschedule appointment from Friday to Monday.", "booking", False),
    ("Saans lene mein takleef ho rahi hai, kya test karwana chahiye.", "other", True),
    ("Does the diabetes package include vitamin D? Asking about cost difference.", "price", False),
    ("User wants a refund for a cancelled test.", "other", False),
    ("Dr se consult karna hai fever ke baare mein.", "doctor", True),
]


def main():
    mismatches = 0
    for i, (reason, want_type, want_urgent) in enumerate(SAMPLES, 1):
        got = sort_handover(reason, "919876543214", "")
        ok = got["type"] == want_type and got["urgent"] == want_urgent
        mismatches += not ok
        flag = "OK  " if ok else "DIFF"
        print(f"{i:2}. {flag} got={got['type']:<16} urgent={got['urgent']!s:<5} | {reason}")
        if not ok:
            print(f"        expected={want_type:<16} urgent={want_urgent}")
    print(f"\n{len(SAMPLES) - mismatches}/{len(SAMPLES)} match expectations")


if __name__ == "__main__":
    main()
