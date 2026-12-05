import unittest
from itertools import combinations_with_replacement

from blackjack_engine import CARDS
from table import RANKS, model, replay


class TableTests(unittest.TestCase):
    def test_all_openings_match_engine(self):
        for up in CARDS:
            for a, b in combinations_with_replacement(CARDS, 2):
                initial = model(up).initial_options(a, b)
                events = [RANKS[c - 1] for c in (a, b, up)]
                bj = model(up).bj
                if bj:
                    events.append("clear")
                state = replay(events)
                if state["phase"] == "done":
                    self.assertEqual(state["result"], 1.5)
                    continue
                rows = state["options"]
                self.assertEqual({r["action"] for r in rows}, set(initial))
                for row in rows:
                    expected = initial[row["action"]]
                    self.assertAlmostEqual((1-bj)*row["ev"] - bj, expected["EV"])
                    self.assertAlmostEqual((1-bj)*row["win"], expected["Pprofit"])
                    self.assertAlmostEqual(row["zero"]+row["win"]+row["loss"], 1)

    def test_settlements(self):
        for events, result in [
            ("A K 10 blackjack", 0), ("A K A clear", 1.5), ("9 9 A blackjack", -1),
            ("8 8 6 Split 3 Double K K Stand 10 5", -1),
            ("A A 6 Split K 9 A", 2), ("5 6 6 Double K 10 8", 2),
            ("K 5 9 Hit K", -1), ("A 6 6 Hit 10 Stand A", 0),
        ]:
            with self.subTest(events=events):
                state = replay(events.split())
                self.assertEqual(state["phase"], "done")
                self.assertEqual(state["result"], result)

    def test_illegal_events_and_undo(self):
        for events in ["9 7 6 Split", "8 8 6 Split 8 Split", "2 4 6 Hit 3 Double",
                       "K 7 A clear Stand Q", "A A 6 Split 9 Hit"]:
            with self.subTest(events=events), self.assertRaises(ValueError):
                replay(events.split())
        events = "8 8 6 Split 3 Double".split()
        self.assertEqual(replay(events)["hands"][0]["stake"], 2)
        prior = replay(events[:-1])
        self.assertEqual(prior["phase"], "decision")
        self.assertEqual(prior["hands"][0]["stake"], 1)


if __name__ == "__main__":
    unittest.main()
