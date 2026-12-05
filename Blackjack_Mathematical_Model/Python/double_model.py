"""Double-down action distributions: one card and compulsory stand, stake ×2."""
from blackjack_engine import Model

def evaluate_double(a,b,up):
    return Model(up).initial_options(a,b).get('Double')

if __name__=='__main__':
    print(evaluate_double(5,6,6))
