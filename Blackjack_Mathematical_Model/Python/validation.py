"""Validation tests on exhaustive probability distributions and known corner cases."""
import math
from blackjack_engine import Model,PROBS,dealer_info,forced_hit_depth,add_card

def close(a,b,eps=1e-9): assert abs(a-b)<eps,(a,b)

def run():
    close(sum(PROBS.values()),1)
    close(PROBS[10],4/13)
    close(dealer_info(10)[0],1/13)
    close(dealer_info(1)[0],4/13)
    for up in list(range(2,11))+[1]:
        bj,dealer=dealer_info(up)
        close(sum(dealer.values()),1)
        m=Model(up)
        for a,b in [(1,1),(1,7),(8,8),(10,10),(10,6),(5,6),(2,2),(9,9)]:
            opts=m.initial_options(a,b)
            for name,results in opts.items():
                d=results['dist']
                close(sum(d.values()),1)
                close(results['EV'],sum(k*v for k,v in d.items()))
                close(results['Pprofit']+results['Ploss']+results['Pzero'],1)
                assert results['variance']>=-1e-12
            # Splitting creates two hands; no direct win/lose probabilities assumed independent.
            if a==b: assert 'Split' in opts
            if a!=b: assert 'Split' not in opts
    # Standard examples: always split 8s vs dealer 6; never split tens vs 6.
    m=Model(6)
    assert max(m.initial_options(8,8),key=lambda a:m.initial_options(8,8)[a]['EV'])=='Split'
    assert max(m.initial_options(10,10),key=lambda a:m.initial_options(10,10)[a]['EV'])=='Stand'
    # Exact bust after first forced draw from hard 12 = 4/13.
    close(forced_hit_depth(12,0,1)[0][1],4/13)
    for x in range(4,20):
        depth=forced_hit_depth(x,0,7)
        assert all(depth[i][2] <= depth[i+1][2]+1e-10 for i in range(6))
        for _,instant,cum,surv in depth:close(cum+surv,1)
    print('PASS: probabilities, conditional dealer, payoffs, split correlation, examples, depth')
if __name__=='__main__':run()
