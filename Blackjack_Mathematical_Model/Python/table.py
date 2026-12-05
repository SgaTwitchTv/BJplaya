"""Replay manually observed cards and decisions using the reference table rules."""
from functools import lru_cache, reduce

from blackjack_engine import Model, add_card, mean, reward

RANKS = "A 2 3 4 5 6 7 8 9 10 J Q K".split()


def value(rank):
    return min(RANKS.index(rank) + 1, 10)


def score(cards):
    return reduce(lambda state, card: add_card(*state, value(card)), cards, (0, 0))


@lru_cache(maxsize=10)
def model(up):
    return Model(up)


class Table:
    def __init__(self):
        self.dealer = []
        self.hands = [[]]
        self.stakes = [1]
        self.active = 0
        self.phase = "opening"
        self.result = None

    @property
    def hand(self):
        return self.hands[self.active]

    def actions(self):
        actions = ["Stand", "Hit"]
        if len(self.hand) == 2:
            actions.append("Double")
            if len(self.hands) == 1 and value(self.hand[0]) == value(self.hand[1]):
                actions.append("Split")
        return actions

    def advance(self):
        if self.active + 1 < len(self.hands):
            self.active += 1
            self.phase = "splitCard"
        elif all(score(hand)[0] > 21 for hand in self.hands):
            self.finish(-sum(self.stakes))
        else:
            self.phase = "dealer"

    def finish(self, result):
        self.phase = "done"
        self.result = result

    def begin_play(self):
        if score(self.hand)[0] == 21:
            self.finish(1.5)
        else:
            self.phase = "decision"

    def apply(self, event):
        if self.phase == "decision" and event in self.actions():
            if event == "Stand":
                self.advance()
            elif event == "Split":
                self.hands = [[rank] for rank in self.hand]
                self.stakes = [1, 1]
                self.phase = "splitCard"
            else:
                self.phase = "hitCard" if event == "Hit" else "doubleCard"
                if event == "Double":
                    self.stakes[self.active] = 2
            return
        if self.phase == "peek" and event in ("blackjack", "clear"):
            if event == "clear":
                self.begin_play()
            else:
                self.dealer.append("10" if self.dealer[0] == "A" else "A")
                self.finish(0 if score(self.hand)[0] == 21 else -1)
            return
        if event not in RANKS:
            raise ValueError("Ten ruch jest niedostępny.")
        if self.phase == "opening":
            self.hand.append(event)
            if len(self.hand) == 2:
                self.phase = "upcard"
        elif self.phase == "upcard":
            self.dealer.append(event)
            if value(event) in (1, 10):
                self.phase = "peek"
            else:
                self.begin_play()
        elif self.phase in ("hitCard", "doubleCard", "splitCard"):
            self.hand.append(event)
            if (self.phase == "doubleCard" or score(self.hand)[0] >= 21
                    or (self.phase == "splitCard" and self.hand[0] == "A")):
                self.advance()
            else:
                self.phase = "decision"
        elif self.phase == "dealer":
            if len(self.dealer) == 1 and score(self.dealer + [event])[0] == 21:
                raise ValueError("Ta karta przeczy wcześniejszemu sprawdzeniu blackjacka. Cofnij wpis.")
            self.dealer.append(event)
            total, _ = score(self.dealer)
            if total >= 17:
                endpoint = min(total, 22)
                self.finish(sum(stake * reward(score(hand)[0], endpoint)
                                for hand, stake in zip(self.hands, self.stakes)))
        else:
            raise ValueError("W tym momencie nie można dodać karty.")

    def options(self):
        if self.phase != "decision":
            return []
        total, soft = score(self.hand)
        engine = model(value(self.dealer[0]))
        rows = []
        for action in self.actions():
            dist = (engine.split_values(value(self.hand[0])) if action == "Split" else
                    engine.action_dist(total, soft, len(self.hand) == 2, False, action))
            rows.append(dict(action=action, ev=mean(dist), zero=dist.get(0, 0),
                             win=sum(p for x, p in dist.items() if x > 0),
                             loss=sum(p for x, p in dist.items() if x < 0)))
        return sorted(rows, key=lambda row: -row["ev"])

    def view(self):
        return dict(phase=self.phase, active=self.active, dealer=self.dealer,
                    dealerTotal=score(self.dealer)[0], result=self.result,
                    hands=[dict(cards=h, total=score(h)[0], soft=bool(score(h)[1]), stake=s)
                           for h, s in zip(self.hands, self.stakes)], options=self.options())


def replay(events):
    if not isinstance(events, list) or len(events) > 160:
        raise ValueError("Nieprawidłowa historia rozdania.")
    table = Table()
    for event in events:
        if not isinstance(event, str):
            raise ValueError("Nieprawidłowy wpis.")
        table.apply(event)
    return table.view()
