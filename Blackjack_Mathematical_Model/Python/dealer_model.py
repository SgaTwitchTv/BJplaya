"""Dealer final-state distributions including US peek filtering."""
from blackjack_engine import dealer_info, OUTCOMES

if __name__ == '__main__':
    for u in list(range(2,11))+[1]:
        bj,d = dealer_info(u)
        print('A' if u==1 else u, 'dealer natural:',round(bj,6),{k:round(d[k],6) for k in OUTCOMES})
