"""Generate a reproducible 16-sheet XLSX with the artifact_tool API."""
import sys, os, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from blackjack_engine import Model,CARDS,PROBS,OUTCOMES,add_card,two_cards,dealer_info,forced_hit_depth
from artifact_tool import Workbook,SpreadsheetFile

DEST=Path(__file__).resolve().parents[1]/'Blackjack_Model.xlsx'
UP=list(range(2,11))+[1]
ALL_PAIRS=[(a,b) for a in range(1,11) for b in range(a,11)]
models={u:Model(u) for u in UP}
rows=[]
for a,b in ALL_PAIRS:
    t,s=two_cards(a,b)
    family=('Pair' if a==b else 'Soft' if s else 'Hard')
    for up in UP:
        opts=models[up].initial_options(a,b)
        best=max(opts,key=lambda act:opts[act]['EV'])
        rows.append(dict(a=a,b=b,t=t,s=s,up=up,kind=family,key=f'{a}-{b}-{up}',vals=opts,best=best,ev=opts[best]['EV']))
rowmap={(r['a'],r['b'],r['up']):r for r in rows}

wb=Workbook.create()
names=['01_Parameters','02_Card_Probability','03_Transition_Matrix','04_Dealer_Distribution',
       '05_Hard_Hands','06_Soft_Hands','07_Pairs','08_Stand','09_Hit','10_Split',
       '11_Double','12_EV_Comparison','13_Optimal_Strategy','14_Draw_Depth',
       '15_Hand_Calculator','16_Methodology']
sheets={name:wb.worksheets.add(name) for name in names}
navy='#14253D'; teal='#126C77'; ice='#EAF4F6'; muted='#E9EEF4'

def make(name,title,subtitle,headers,data,perc_cols=(),dec_cols=(),wide=()):
    sh=sheets[name];width=max(len(headers),6)
    sh.merge_cells(f'A1:{col(width)}1');sh.get_range('A1').values=[[title]]
    sh.merge_cells(f'A2:{col(width)}2');sh.get_range('A2').values=[[subtitle]]
    sh.get_range(f'A4:{col(len(headers))}4').values=[headers]
    if data:sh.get_range_by_indexes(4,0,len(data),len(headers)).values=data
    sh.get_range(f'A1:{col(width)}1').format={'fill':navy,'font':{'bold':True,'color':'#FFFFFF','size':17},'row_height':33}
    sh.get_range(f'A2:{col(width)}2').format={'fill':ice,'font':{'color':'#334155','size':10},'row_height':28}
    sh.get_range(f'A4:{col(len(headers))}4').format={'fill':teal,'font':{'bold':True,'color':'#FFFFFF'},'row_height':27,'wrap_text':True}
    sh.get_range(f'A:{col(len(headers))}').format.column_width=15
    sh.get_range('A:A').format.column_width=19
    for i in wide:sh.get_range(f'{col(i)}:{col(i)}').format.column_width=26
    for i in perc_cols:
        if data:sh.get_range(f'{col(i)}5:{col(i)}{len(data)+4}').set_number_format('0.00%')
    for i in dec_cols:
        if data:sh.get_range(f'{col(i)}5:{col(i)}{len(data)+4}').set_number_format('0.0000')
    sh.freeze_panes.freeze_rows(4)
    return sh

def col(n):
    s=''
    while n:n,r=divmod(n-1,26);s=chr(65+r)+s
    return s

params=[['Model','Exact infinite-deck / independent draws','Fixed version 1.0'],
        ['Dealer rule','S17','Stands on all 17'],['Dealer peek','American peek','Dealer natural resolved before action'],
        ['Natural blackjack payout',1.5,'Only original A+10, not after split'],
        ['Double','Two cards only','Allowed initially and after split'],
        ['Double after split','Yes','DAS'],['Split','Pairs of equal rank/value','One split only, two final hands'],
        ['Resplit','No','NOT implemented, intentionally'],['Split aces','One card each','No hit or double thereafter'],
        ['Surrender / insurance','No','Excluded'],['Bankroll constraint','No','Unrestricted; EV per original wager'],
        ['Decision objective','Max EV','Future decisions optimize EV'],
        ['Important','Snapshot, not live recalculation','Run Python/build_workbook.py after altering engine'],
        ['Interpretation','P(profit), P(zero), P(loss)','Split returns may range −4 to +4 with DAS']]
make('01_Parameters','BLACKJACK | MODEL PARAMETRÓW','Wersja 1.0 · określony zestaw reguł; zmiany opisowe nie przeliczają silnika.', ['Parametr','Wartość','Interpretacja'],params,wide=(2,3))

carddata=[[('A' if c==1 else c),PROBS[c],('4 / 13' if c==10 else '1 / 13'),('As: 1 lub 11' if c==1 else '10/J/Q/K' if c==10 else '')] for c in CARDS]
make('02_Card_Probability','ROZKŁAD RANG','Nieskończona talia; 10,J,Q,K jako jedna grupa wartości 10.', ['Karta','P(karta)','Ułamek','Uwagi'],carddata,(2,),wide=(4,))

trans=[]
for total in range(4,22):
    for c in CARDS:
        nextt,nexts=add_card(total,0,c)
        trans.append([total,('A' if c==1 else c),PROBS[c],nextt if nextt<=21 else 'BUST','Soft' if nexts else 'Hard' if nextt<=21 else 'Bust'])
make('03_Transition_Matrix','MACIERZ PRZEJŚĆ','Każdy wiersz to T(s,karta) dla twardych sum 4–21; soft obsługuje silnik Python.', ['Suma','Karta','P','Nowa suma','Stan'],trans,(3,))

ddata=[]
for u in UP:
    bj,d=dealer_info(u)
    ddata.append([('A' if u==1 else u),bj]+[d.get(k,0) for k in OUTCOMES]+[(1-bj)*d.get(22,0)])
make('04_Dealer_Distribution','KRUPIER | ROZKŁAD KOŃCOWY','P(17..Bust) warunkowe na brak naturalnego blackjacka krupiera (po peek).', ['Odkryta','P(BJ)','P(17|nie BJ)','P(18|nie BJ)','P(19|nie BJ)','P(20|nie BJ)','P(21|nie BJ)','P(Bust|nie BJ)','P(Bust) całk.'],ddata,tuple(range(2,10)))

# matrices: selected representative initial hands where hand is not a pair whenever possible
hard_reps={}
soft_reps={}
for a,b in ALL_PAIRS:
    t,s=two_cards(a,b)
    if not s and a!=b and t not in hard_reps:hard_reps[t]=(a,b)
    if s and a!=b and t not in soft_reps:soft_reps[t]=(a,b)
# hard 4 and 20 only paired initial 2-card hands; choose available and explicitly suppress splitting in the matrix
hard_reps[4]=(2,2)
hard_reps[20]=(10,10)
soft_reps[12]=(1,1)

def rows_matrix(reps,kind):
    data=[]
    for t in sorted(reps):
        a,b=reps[t]
        vals=[]
        for u in UP:
            r=rowmap[(a,b,u)]
            acts={k:v for k,v in r['vals'].items() if k!='Split'}
            vals.append(max(acts,key=lambda x:acts[x]['EV'])+' ('+f"{max(v['EV'] for v in acts.values()):.3f}"+')')
        data.append([t,f'{a}+{b}']+vals)
    return data
for key,title,reps in [('05_Hard_Hands','HARD HANDS',hard_reps),('06_Soft_Hands','SOFT HANDS',soft_reps)]:
    make(key,title+' | OPTYMALNE DECYZJE','Decyzja oraz EV; bez splitu. Dla par sprawdź osobny arkusz 07.', ['Suma','Przykład']+[('A' if u==1 else str(u)) for u in UP],rows_matrix(reps,key),wide=(2,))

p_rows=[]
for a in CARDS:
    for u in UP:
        r=rowmap[(a,a,u)]
        opts=r['vals'];best=r['best']
        p_rows.append([f'{a}+{a}','A' if u==1 else u,best]+[opts[k]['EV'] if k in opts else None for k in ['Stand','Hit','Double','Split']]+[opts[best]['Pprofit'],opts[best]['Ploss']])
make('07_Pairs','PARY I SPLITY','Split tylko raz; DAS tak; splity asów: dokładnie jedna dodatkowa karta na rękę.', ['Para','Krupier','Optymalna','EV Stand','EV Hit','EV Double','EV Split','P(zysku)','P(straty)'],p_rows,(8,9),tuple(range(4,8)))

headers=['Karty','Suma','Soft?','Krupier','EV','P(zysku)','P(zera)','P(straty)','Wariancja','Rozkład P(X)']
for name,act in [('08_Stand','Stand'),('09_Hit','Hit'),('10_Split','Split'),('11_Double','Double')]:
    table=[]
    for r in rows:
        if act not in r['vals']:continue
        z=r['vals'][act]
        compact='; '.join(f'{k:+g}:{v:.4f}' for k,v in sorted(z['dist'].items()))
        table.append([f"{r['a']}+{r['b']}",r['t'],'Tak' if r['s'] else 'Nie','A' if r['up']==1 else r['up'],z['EV'],z['Pprofit'],z['Pzero'],z['Ploss'],z['variance'],compact])
    make(name,act.upper()+' | ROZKŁAD WYNIKÓW','P(plus), P(zero), P(minus), EV i pełny rozkład wypłaty w jednostkach pierwszego zakładu.',headers,table,(6,7,8),(5,9),wide=(10,))

compare=[]
for r in rows:
    opt=r['vals']
    compare.append([r['key'],r['a'],r['b'],r['t'],'Tak' if r['s'] else 'Nie',('A' if r['up']==1 else r['up']),r['kind'],
        opt['Stand']['EV'],opt.get('Hit',{}).get('EV',-99),opt.get('Double',{}).get('EV',-99),opt.get('Split',{}).get('EV',-99),
        None,None, opt[r['best']]['Pprofit'], opt[r['best']]['Pzero'],opt[r['best']]['Ploss'],opt[r['best']]['variance']])
sh=make('12_EV_Comparison','550 STANÓW | PORÓWNANIE EV','Wszystkie 55 nieuporządkowanych dwukartowych układów × 10 kart krupiera. −99 = akcja niedostępna.',
        ['Klucz','Karta 1','Karta 2','Suma','Soft?','Krupier','Rodzina','EV Stand','EV Hit','EV Double','EV Split','Najlepsza EV','EV optimum','P(plus)','P(zero)','P(minus)','Var optimum'],compare,(14,15,16),(8,9,10,11,13,17),wide=(1,))
# spreadsheet-calculated best from action EVs; all inputs sourced from exhaustive exact engine
for i in range(len(rows)):
    rr=i+5
    sh.get_range(f'L{rr}:M{rr}').formulas=[[f'=IF(H{rr}=MAX(H{rr}:K{rr}),"Stand",IF(I{rr}=MAX(H{rr}:K{rr}),"Hit",IF(J{rr}=MAX(H{rr}:K{rr}),"Double","Split")))',f'=MAX(H{rr}:K{rr})']]
sh.get_range(f'L5:L{len(rows)+4}').format.column_width=19

strategy_data=[]
for r in rows:
    strategy_data.append([r['key'],f"{r['a']}+{r['b']}",'A' if r['up']==1 else r['up'],r['kind'],r['best'],r['ev'],
     r['vals'][r['best']]['Pprofit'],r['vals'][r['best']]['Pzero'],r['vals'][r['best']]['Ploss']])
make('13_Optimal_Strategy','OPTYMALNA STRATEGIA','Dla każdej konkretnej ręki startowej; decyduje maksymalizacja EV, nie maksymalizacja P(plus).',
     ['Klucz','Karty','Krupier','Typ','Decyzja','EV','P(zysku)','P(zera)','P(straty)'],strategy_data,(7,8,9),(6,))

depth=[]
for total in range(4,20):
    for n,new,cum,surv in forced_hit_depth(total,0,7):
        depth.append([total,n,new,cum,surv])
make('14_Draw_Depth','DOBIERANIE | GŁĘBOKOŚĆ 1–7','Eksperyment pomocniczy: wymuszone dobieranie kolejnych kart aż do bustu; NIE jest to polityka optymalna.',
     ['Hard suma','Dobranie nr','P(bust dokładnie tu)','P(bust do tego kroku)','P(przetrwania)'],depth,(3,4,5))

calc=sheets['15_Hand_Calculator']
calc.merge_cells('A1:H1');calc.get_range('A1').values=[['KALKULATOR | 2 KARTY + KRUPIER']]
calc.get_range('A1:H1').format={'fill':navy,'font':{'bold':True,'color':'#FFFFFF','size':15},'row_height':35}
calc.get_range('A3:B6').values=[['Karta gracza 1 (1=A)',8],['Karta gracza 2 (1=A)',8],['Karta krupiera (1=A)',6],['Klucz wyszukiwania',None]]
calc.get_range('B6').formulas=[['=MIN(B3,B4)&"-"&MAX(B3,B4)&"-"&B5']]
calc.get_range('A8:A16').values=[['Decyzja'],['EV Stand'],['EV Hit'],['EV Double'],['EV Split'],['EV optimum'],['P(zysku | opt)'],['P(zera | opt)'],['P(straty | opt)']]
refs=['L','H','I','J','K','M','N','O','P']
for row_num,src in zip(range(8,17),refs):
    calc.get_range(f'B{row_num}').formulas=[[f'=IFERROR(INDEX(\'12_EV_Comparison\'!${src}$5:${src}${len(rows)+4},MATCH($B$6,\'12_EV_Comparison\'!$A$5:$A${len(rows)+4},0)),"Brak dopasowania")']]
calc.get_range('B3:B5').data_validation={'rule':{'type':'list','values':[str(i) for i in range(1,11)]}}
calc.get_range('A:A').format.column_width=26;calc.get_range('B:B').format.column_width=25
calc.get_range('A3:A16').format.font={'bold':True,'color':'#334155'}
calc.get_range('B3:B5').format.fill='#FFF0CC';calc.get_range('B9:B13').set_number_format('0.0000');calc.get_range('B14:B16').set_number_format('0.00%')
calc.get_range('D3:H7').values=[['JAK UŻYWAĆ',None,None,None,None],['1. Wpisz wartości 1–10',None,None,None,None],['2. 1 = as, 10 = 10/J/Q/K',None,None,None,None],['3. Sprawdź EV i strategię',None,None,None,None],['4. Wyniki to snapshot, nie reopt.',None,None,None,None]]

method=[['Zagadnienie','Definicja / równanie'],
['Przestrzeń stanów','(total, soft_aces, dealer_up, eligibility_to_double, split context)'],
['Karty','P(A)=P(2)=…=P(9)=1/13; P(10)=4/13'],
['Dealer','D_u(z) = Σ_h P(h | no BJ) D(total(u,h),soft(u,h),z)'],
['Warunek peek','P(BJ dealer) = 4/13 przy A; 1/13 przy 10; 0 inaczej'],
['Stand','EV_S = Σ_d P(d | no BJ) u(player,d)'],
['Hit','EV_H = Σ_c P(c) max_a EV_a(next_state(c))'],
['Double','EV_D = Σ_c P(c) · 2u(next_total(c),dealer)'],
['Split','EV_SPLIT = E[X_1+X_2] = E[X_1]+E[X_2]'],
['Split joint law','P(X=x)=Σ_d P(d) Σ_(x1+x2=x) P(X1=x1|d)P(X2=x2|d)'],
['Peeking','EV_initial = −P(BJdealer) + (1−P(BJdealer))EV_after_peek (non-natural hand)'],
['Decision','argmax {EV_Stand,EV_Hit,EV_Double,EV_Split}'],
['Risk','P(profit) = Σ_{x>0} P(X=x); Var(X)=E[X²]−E[X]²'],
['Hit depth','M^n dla przejść wymuszonego hit; bust jako stan absorbujący'],
['Uwaga','Nieskończona talia ≠ skończona talia i liczenie kart'],
['Uwaga','Nie ma ponownych splitów; dokładnie dwie ręce po splicie'],
['Uwaga','Dane tabelaryczne z silnika Python; Excel zmienia tylko prezentację/wybór'],
['Uwaga','P(plus) i P(minus) dotyczą strategii maksymalizującej EV, nie niezależnej optymalizacji prawdopodobieństw']]
make('16_Methodology','METODOLOGIA | DEFINICJE','Równania użyte w Python/blackjack_engine.py; więcej szczegółów w Mathematical_Methodology.pdf.',method[0],method[1:],wide=(1,2))
sheets['16_Methodology'].get_range('B:B').format.column_width=90

DEST.parent.mkdir(parents=True,exist_ok=True)
SpreadsheetFile.export_xlsx(wb).save(str(DEST))
print('Workbook',DEST,'bytes',DEST.stat().st_size,'states',len(rows))
print('Best policies:',{x:sum(r['best']==x for r in rows) for x in ('Stand','Hit','Double','Split')})
