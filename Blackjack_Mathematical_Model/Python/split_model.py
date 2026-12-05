"""Two-hand split calculation including common dealer and DAS (no resplit)."""
from blackjack_engine import Model

def evaluate_split(pair,up):
    return Model(up).initial_options(pair,pair)['Split']

if __name__ == '__main__':
    for pair,up in [(8,6),(8,10),(1,6),(10,6)]:
        r=evaluate_split(pair,up)
        print(pair,up,'EV',round(r['EV'],6),'P profit',round(r['Pprofit'],6))
