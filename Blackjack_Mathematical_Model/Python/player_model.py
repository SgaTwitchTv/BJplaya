"""EV-optimal Hit/Stand policies, optionally Double, for one player hand."""
from blackjack_engine import Model,two_cards

def evaluate(a,b,up):
    m=Model(up); t,s=two_cards(a,b)
    opts=m.initial_options(a,b)
    return {action:metrics for action,metrics in opts.items() if action!='Split'}

if __name__ == '__main__':
    for a,b,u in [(10,6,10),(1,7,6),(10,2,4)]:
        print((a,b,u),{k:round(v['EV'],5) for k,v in evaluate(a,b,u).items()})
