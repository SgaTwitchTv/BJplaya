"""Exact (to floating precision) infinite-deck blackjack engine.
Rules: S17, US peek, 3:2 naturals, DAS, no surrender, no resplit, split aces draw one.
Policy maximizes expected net return per original stake, not chance of a profitable round.
"""
from functools import lru_cache
from collections import defaultdict

CARDS = tuple(range(1,11))
PROBS = {c:(4/13 if c==10 else 1/13) for c in CARDS}
OUTCOMES = (17,18,19,20,21,22) # 22 dealer bust

def add_card(total, soft, card):
    v = 1 if card == 1 else card
    t = total + v
    s = soft
    if card == 1 and t+10 <= 21:
        t += 10
        s += 1
    while t > 21 and s:
        t -= 10
        s -= 1
    return t, s

def two_cards(a,b):
    t,s=add_card(0,0,a)
    return add_card(t,s,b)

@lru_cache(None)
def dealer_from(total, soft):
    if total>21: return {22:1.0}
    if total>=17: return {total:1.0}
    out=defaultdict(float)
    for c,p in PROBS.items():
        t,s=add_card(total,soft,c)
        for z,q in dealer_from(t,s).items():out[z]+=p*q
    return dict(out)

@lru_cache(None)
def dealer_info(up):
    """Returns BJ probability and conditioned dealer endpoint distribution after US peek."""
    bj = 0.0
    dist=defaultdict(float)
    for hole,p in PROBS.items():
        if (up==1 and hole==10) or (up==10 and hole==1):
            bj+=p
            continue
        total,soft=two_cards(up,hole)
        for k,q in dealer_from(total,soft).items():dist[k]+=p*q
    norm=1-bj
    return bj,{k:dist[k]/norm for k in OUTCOMES}

def reward(player, dealer):
    if player>21:return -1.0
    if dealer==22 or player>dealer:return 1.0
    if player==dealer:return 0.0
    return -1.0

def net_dist_for_stand(total, up, is_natural=False):
    _,d=dealer_info(up)
    out=defaultdict(float)
    for k,p in d.items():
        outcome=1.5 if is_natural else reward(total,k)
        out[outcome]+=p
    return dict(out)

def mean(dist):return sum(k*v for k,v in dist.items())
def conv(a,b):
    o=defaultdict(float)
    for x,p in a.items():
        for y,q in b.items():o[round(x+y,6)]+=p*q
    return dict(o)

class Model:
    def __init__(self, dealer_up, double_allowed=True, double_after_split=True):
        self.up=dealer_up; self.double_allowed=double_allowed;self.das=double_after_split
        self.bj, self.d=dealer_info(dealer_up)

    @lru_cache(None)
    def action_values(self,total,soft,can_double=False,natural=False):
        if total>21: return {'Stand':-1.0}
        stand=mean(net_dist_for_stand(total,self.up,natural))
        if natural or total==21:return {'Stand':stand}
        opts={'Stand':stand}
        hit_ev=0.0
        for c,p in PROBS.items():
            t,s=add_card(total,soft,c)
            if t>21:v=-1
            else:v=max(self.action_values(t,s,False,False).values())
            hit_ev+=p*v
        opts['Hit']=hit_ev
        if can_double and self.double_allowed:
            dev=0.0
            for c,p in PROBS.items():
                t,s=add_card(total,soft,c)
                dev+=p * (2*mean(net_dist_for_stand(t,self.up,False)) if t<=21 else -2)
            opts['Double']=dev
        return opts

    def choice(self,total,soft,can_double=False,natural=False):
        acts=self.action_values(total,soft,can_double,natural)
        # Never choose double/hit on exact tie; prefer stand.
        return max(acts,key=acts.get)

    @lru_cache(None)
    def conditional_action_dist(self,total,soft,can_double,natural,action,dealer_end):
        """Distribution under a *fixed* dealer endpoint and EV-optimal future decisions."""
        if action=='Stand':
            return {1.5 if natural else reward(total,dealer_end):1.0}
        o=defaultdict(float)
        for c,p in PROBS.items():
            t,s=add_card(total,soft,c)
            if t>21:sub={-2.0 if action=='Double' else -1.0:1.0}
            elif action=='Double':sub={2*reward(t,dealer_end):1.0}
            else:
                next_action=self.choice(t,s,False,False)
                sub=self.conditional_action_dist(t,s,False,False,next_action,dealer_end)
            for k,q in sub.items():o[k]+=p*q
        return dict(o)

    def action_dist(self,total,soft,can_double,natural,action):
        out=defaultdict(float)
        for d,p in self.d.items():
            for k,q in self.conditional_action_dist(total,soft,can_double,natural,action,d).items():out[k]+=p*q
        return dict(out)

    def split_values(self,pair_card,allow_double=True,split_aces_one_card=True):
        if pair_card==1 and split_aces_one_card:
            one={d:dict(self.one_card_split_ace(d)) for d in self.d}
            out=defaultdict(float)
            for d,p in self.d.items():
                for k,v in conv(one[d],one[d]).items():out[k]+=p*v
            return dict(out)
        out=defaultdict(float)
        for d,pd in self.d.items():
            one=defaultdict(float)
            for c,pc in PROBS.items():
                t,s=two_cards(pair_card,c)
                a=self.choice(t,s,allow_double and self.das,False)
                for r,pr in self.conditional_action_dist(t,s,allow_double and self.das,False,a,d).items():one[r]+=pc*pr
            for k,q in conv(one,one).items():out[k]+=pd*q
        return dict(out)

    def one_card_split_ace(self,dealer_end):
        out=defaultdict(float)
        for c,p in PROBS.items():
            t,s=two_cards(1,c)
            out[reward(t,dealer_end)]+=p
        return dict(out.items())

    def initial_option_distributions(self,a,b):
        t,s=two_cards(a,b)
        natural=(a==1 and b==10) or (a==10 and b==1)
        actions=self.action_values(t,s,True,natural)
        results={act:self.action_dist(t,s,True,natural,act) for act in actions}
        if a==b:
            results['Split']=self.split_values(a)
        # Dealer blackjack resolved before any action. For naturals both push.
        return {act: self.with_peek(raw, natural) for act,raw in results.items()}

    def with_peek(self,raw,natural=False):
        out=defaultdict(float)
        for k,p in raw.items():out[k]+=(1-self.bj)*p
        out[0.0 if natural else -1.0]+=self.bj
        return dict(out)

    def initial_options(self,a,b):
        dist=self.initial_option_distributions(a,b)
        return {k:{'dist':v,'EV':mean(v),'Pprofit':sum(p for x,p in v.items() if x>0),'Ploss':sum(p for x,p in v.items() if x<0),'Pzero':v.get(0.,0.),'variance':sum((x-mean(v))**2*p for x,p in v.items())} for k,v in dist.items()}

def forced_hit_depth(total,soft,n=7):
    """Forced draw until bust, without stopping; survival at exactly n draws."""
    live={(total,soft):1.0}; records=[]; cumulative=0.0
    for i in range(1,n+1):
        nxt=defaultdict(float);new_bust=0.0
        for (t,s),q in live.items():
            for c,p in PROBS.items():
                nt,ns=add_card(t,s,c)
                if nt>21:new_bust+=q*p
                else:nxt[(nt,ns)]+=q*p
        cumulative+=new_bust
        records.append((i,new_bust,cumulative,1-cumulative))
        live=dict(nxt)
    return records

if __name__=='__main__':
    for up in (1,2,6,10):
        bj,d=dealer_info(up)
        assert abs(bj+sum(d.values())*(1-bj)-1)<1e-10
        m=Model(up)
        print('dealer',up,'BJ',round(bj,6),'dealer', {k:round(v,5) for k,v in d.items()})
        for cards in ((8,8),(10,6),(1,7),(1,1),(10,10)):
            data=m.initial_options(*cards)
            print(cards, {k:round(v['EV'],5) for k,v in data.items()})
            assert all(abs(sum(v['dist'].values())-1)<1e-9 for v in data.values())
