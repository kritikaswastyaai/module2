import unittest

from sort_handover import sort_handover


class TicketCases(unittest.TestCase):
    CASES = [
        ("User wants to book a CBC test.", "booking", False),
        ("User wants to speak with a doctor before booking a test.", "doctor", True),
        ("Inquiry about liver test pricing", "price", False),
        ("User requested a diet plan.", "other", False),
        ("Mujhe ghar pe sample dena hai", "home_collection", False),
        ("Seene mein dard hai, emergency", "other", True),
    ]

    def test_ticket_cases(self):
        for reason, expected_type, expected_urgent in self.CASES:
            with self.subTest(reason=reason):
                result = sort_handover(reason, "919876543214", "Sunita Sharma")
                self.assertEqual(result["type"], expected_type)
                self.assertEqual(result["urgent"], expected_urgent)

    def test_full_example(self):
        result = sort_handover(
            "Inquiry about home sample collection charges and slots for liver test in Kanpur.",
            "919876543214",
            "Sunita Sharma",
        )
        self.assertEqual(
            result,
            {"type": "home_collection", "urgent": False,
             "phone": "+91 98xxx xx214", "name": "Sunita S."},
        )


class TypeOrder(unittest.TestCase):
    def test_doctor_beats_everything(self):
        self.assertEqual(sort_handover("doctor home visit price", "9876543214", "A")["type"], "doctor")

    def test_home_beats_booking_and_price(self):
        self.assertEqual(sort_handover("book home pickup, what cost", "9876543214", "A")["type"], "home_collection")

    def test_booking_beats_price(self):
        self.assertEqual(sort_handover("book a slot, kitna rate", "9876543214", "A")["type"], "booking")

    def test_hinglish_doctor(self):
        r = sort_handover("Doctor se baat karni hai", "9876543214", "A")
        self.assertEqual((r["type"], r["urgent"]), ("doctor", True))

    def test_case_insensitive(self):
        self.assertEqual(sort_handover("DR. Gupta consult", "9876543214", "A")["type"], "doctor")

    def test_no_match_inside_longer_words(self):
        # "dr" in "address", "rate" in "accurate" must not trigger a type
        self.assertEqual(sort_handover("Please confirm my address, is it accurate", "9876543214", "A")["type"], "other")


class Urgency(unittest.TestCase):
    def test_urgent_keywords(self):
        for reason in ["chest pain since morning", "severe breathlessness", "she fainted",
                       "fainting spells", "heavy bleeding", "this is an emergency"]:
            with self.subTest(reason=reason):
                self.assertTrue(sort_handover(reason, "9876543214", "A")["urgent"])

    def test_not_urgent(self):
        self.assertFalse(sort_handover("User wants a CBC test", "9876543214", "A")["urgent"])

    def test_breathing_and_hindi_keywords_urgent(self):
        for reason in ["I have difficulty in breathing", "trouble breathing at night",
                       "shortness of breath", "she can't breathe", "hard to breathe",
                       "Seene mein dard hai", "seene me dard", "saans lene mein takleef",
                       "saans phool rahi hai", "woh behosh ho gaya", "khoon beh raha hai"]:
            with self.subTest(reason=reason):
                self.assertTrue(sort_handover(reason, "9876543214", "A")["urgent"])

    def test_similar_words_not_urgent(self):
        for reason in ["Khoon ki jaanch ka price", "breathing exercise class",
                       "breathe easy offer on CBC"]:
            with self.subTest(reason=reason):
                self.assertFalse(sort_handover(reason, "9876543214", "A")["urgent"])


class Phone(unittest.TestCase):
    def test_formats(self):
        for raw in ["919876543214", "+91 98765 43214", "9876543214", "+919876543214"]:
            with self.subTest(raw=raw):
                self.assertEqual(sort_handover("x", raw, "A")["phone"], "+91 98xxx xx214")

    def test_invalid_phone_is_none_not_leaked(self):
        self.assertIsNone(sort_handover("x", "12345", "A")["phone"])
        self.assertIsNone(sort_handover("x", "", "A")["phone"])
        self.assertIsNone(sort_handover("x", None, "A")["phone"])


class Name(unittest.TestCase):
    def test_names(self):
        cases = [
            ("Sunita Sharma", "Sunita S."),
            ("Ravi Kumar Singh", "Ravi S."),
            ("  amit   verma ", "amit V."),
            ("Madonna", "Madonna"),
            ("", "Patient"),
            ("   ", "Patient"),
            (None, "Patient"),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(sort_handover("x", "9876543214", raw)["name"], expected)


if __name__ == "__main__":
    unittest.main()
