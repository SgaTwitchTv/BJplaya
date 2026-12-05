"""Card probabilities and state update function (infinite-deck model)."""
from blackjack_engine import CARDS, PROBS, add_card, two_cards

def verify_probabilities():
    return abs(sum(PROBS.values()) - 1) < 1e-12

if __name__ == '__main__':
    for c in CARDS: print('A' if c==1 else c, f'{PROBS[c]:.8f}')
