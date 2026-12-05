"""Generate hit-transition and exact forced-hit depth distributions."""
from blackjack_engine import CARDS,PROBS,add_card,forced_hit_depth

def transitions(total,soft=0):
    return [(card,*add_card(total,soft,card),PROBS[card]) for card in CARDS]

if __name__=='__main__':
    print('Transitions from hard 12:',transitions(12))
    print('Forced draw depth from hard 16:',forced_hit_depth(16,0,7))
