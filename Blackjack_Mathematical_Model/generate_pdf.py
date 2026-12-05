from pathlib import Path
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
OUT=Path(__file__).parent/'Mathematical_Methodology.pdf'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
fontbold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DejaVu',font))
pdfmetrics.registerFont(TTFont('DejaVuBold',fontbold))
s=getSampleStyleSheet()
s.add(ParagraphStyle(name='CoverX',fontName='DejaVuBold',fontSize=22,leading=29,textColor=colors.HexColor('#14253D'),spaceAfter=18))
s.add(ParagraphStyle(name='HeadingX',fontName='DejaVuBold',fontSize=13,leading=19,textColor=colors.HexColor('#126C77'),spaceBefore=12,spaceAfter=6))
s.add(ParagraphStyle(name='BodyX',fontName='DejaVu',fontSize=9.1,leading=14.1,spaceAfter=7.5))
s.add(ParagraphStyle(name='CodeX',fontName='DejaVu',fontSize=8.2,leading=12.8,leftIndent=12,textColor=colors.HexColor('#334155'),spaceAfter=9))
doc=SimpleDocTemplate(str(OUT),pagesize=(210*mm,297*mm),rightMargin=18*mm,leftMargin=18*mm,topMargin=18*mm,bottomMargin=18*mm)
story=[]
def P(t,style='BodyX'):story.append(Paragraph(t,s[style]))
def H(t):P(t,'HeadingX')
P('Blackjack: matematyczny model decyzji','CoverX')
P('Metodologia · model nieskończonej talii · S17 · blackjack 3:2 · Double · Split (bez resplitu)')
P('Cel: wyznaczyć na podstawie rachunku prawdopodobieństwa rozkład zysku i optymalną akcję w danym stanie, porównując Stand, Hit, Double i Split. Obliczenia są deterministyczne (rekurencja / programowanie dynamiczne), nie Monte Carlo.')
H('1. Założenia i przestrzeń stanów')
P('Każda wartość A,2,...,9 ma prawdopodobieństwo 1/13; 10 (łącznie 10,J,Q,K) ma 4/13. Krupier stoi na wszystkich 17 (S17), sprawdza blackjacka przed turą gracza (amerykański peek); naturalny blackjack gracza otrzymuje 3:2, chyba że krupier też ma naturalnego blackjacka. Double wolno użyć na pierwszych dwóch kartach i po splicie. Jedna operacja splitu tworzy dokładnie dwie ręce, bez ponownych splitów. Splity asów otrzymują po jednej karcie na rękę.')
P('Stan pojedynczej ręki: (t, a, d, z), gdzie t to suma, a liczba asów aktualnie liczonych jako 11, d odkryta karta krupiera, z znacznik dostępności Double. Przy splicie dochodzi liczba rąk i reguły splitowanych asów. Stan 16 może oznaczać m.in. 10+6, 8+8 i A+5: sama suma jest niewystarczająca.')
H('2. Aktualizacja wartości ręki')
P('Po dobraniu c dodajemy bazową wartość c (as=1). Jeśli c jest asem i suma+10 ≤ 21, as początkowo liczy się jako 11. Gdy suma przekracza 21, obniżamy tyle miękkich asów o 10, ile potrzeba. Jeśli nadal suma >21, następuje bust.')
H('3. Model krupiera')
P('Niech D(t,a;z) oznacza prawdopodobieństwo wyniku końcowego z ∈ {17,18,19,20,21,Bust} przy bieżącym stanie krupiera. Dla t>21 cała masa trafia do Bust; dla t≥17 cała masa trafia do wyniku t. Dla t<17:')
P('D(t,a;z) = suma po c z [ p(c) × D(aktualizuj(t,a,c);z) ]','CodeX')
P('Dla odkrytej karty u sumujemy po zakrytej karcie h. Przy u=A albo u=10 usuwamy z rozkładu zakrytych kart przypadki dające naturalnego blackjacka krupiera. Otrzymujemy warunkowy rozkład D_u(z | brak BJ) oraz osobne P(BJ krupiera): 4/13 przy u=A, 1/13 przy u=10, 0 w pozostałych przypadkach.')
H('4. Wygrana, remis i wartość oczekiwana')
P('Zysk netto x wyrażamy w jednostkach pierwotnej stawki. Dla zwykłej ręki: u(t,z) = +1, jeśli krupier bustuje lub jego wynik jest niższy niż t; 0 przy remisie; −1 w innym przypadku (również przy buście gracza). Naturalne A+10 płaci +1,5, gdy krupier nie ma naturalnego blackjacka.')
P('EV(akcja) = suma po x z [ x × P(X=x | akcja) ]','CodeX')
P('P(zysku) = suma po x>0 z P(X=x); P(straty) = suma po x<0 z P(X=x); wariancja = E[X²] − E[X]². Maksymalizacja P(zysku) nie jest tym samym zadaniem co maksymalizacja EV.')
H('5. Równania Bellmana i wybór akcji')
P('Dla stania EV_S = suma po z z [ D_u(z | brak BJ) × u(t,z) ]. Dla dobrania EV_H = suma po c z [ p(c) × V(następny stan) ]; V to maksimum dozwolonych akcji w stanie. Double wymaga jednego dobrania i obowiązkowego stand, z wypłatą dwukrotnej stawki.')
P('V(s,u) = max{EV_Stand(s,u), EV_Hit(s,u), EV_Double(s,u), EV_Split(s,u)}','CodeX')
P('Przy obliczeniach przed amerykańskim peek dla nienaturalnej ręki: EV_start = −P(BJ krupiera) + (1−P(BJ krupiera)) × EV_warunkowe. Dzięki temu naturalny blackjack krupiera jest rozliczany przed split/double, bez błędnego podwajania straty.')
H('6. Split: ważna zależność wyników obu rąk')
P('Split tworzy dwa wyniki X1 i X2; X = X1+X2, a EV_split = E[X1]+E[X2]. To wynika z liniowości wartości oczekiwanej i nie wymaga niezależności. Jednak prawdopodobieństwa łącznej wypłaty wymagają uwzględnienia wspólnej końcowej ręki krupiera.')
P('P(X=x) = suma po z z D_u(z) × suma po x1+x2=x z P(X1=x1|z) P(X2=x2|z)','CodeX')
P('Przy modelu nieskończonej talii karty obu splitowanych rąk są niezależne po warunkowaniu na wynik krupiera. Wybrana polityka dla każdej ręki maksymalizuje bezwarunkowe (względem nieznanego wyniku krupiera) EV; nie pozwalamy graczowi podglądać końcowego wyniku krupiera. Po splicie każda ręka gra po kolei z identycznym rozkładem kart.')
H('7. Liczba dobranych kart: od 1 do 7')
P('W arkuszu Draw_Depth badamy osobny eksperyment: gracz dobiera wymuszenie, dopóki nie przekroczy 21, bez optymalnej decyzji Stand. Rozkład żywych stanów po n dobraniach spełnia p(n+1)=p(n)M, a masa przechodząca do Bust w kroku n jest prawdopodobieństwem pierwszego bustu dokładnie przy n-tym dobraniu. P(bust do n) jest sumą tych mas.')
H('8. Co znajduje się w skoroszycie?')
P('16 arkuszy: Parameters, Card Probability, Transition Matrix, Dealer Distribution, Hard Hands, Soft Hands, Pairs, Stand, Hit, Split, Double, EV Comparison, Optimal Strategy, Draw Depth, Hand Calculator i Methodology. Najdokładniejsza tabela zawiera 550 stanów wejściowych: 55 nieuporządkowanych zestawów dwóch kart × 10 odkrytych kart krupiera.')
H('9. Kontrola jakości i ograniczenia')
P('Silnik zawiera automatyczne testy sumowania rozkładów do 1, identyczności EV i średniej z rozkładu, walidacji stanu naturalnego blackjacka, ograniczeń splitu oraz przykładowych decyzji (8+8 przeciwko 6 → Split; 10+10 przeciwko 6 → Stand). Plik Excel zawiera wyniki policzone w Pythonie; nie jest całkowicie niezależnym silnikiem rekurencyjnym.')
P('Nie uwzględniono: skończonej talii, liczenia kart, resplitów, surrender, insurance, ENHC, H17, limitu bankrolla i swobodnej zmiany reguł poprzez edycję parametrów w Excelu. W szczególności model nie powinien być stosowany bez zmian do stołu dopuszczającego maksymalnie 4 ręce po splitach.')
P('Dokładna implementacja: Python/blackjack_engine.py; testy: Python/validation.py; instrukcja: README.md.')

def footer(canvas,document):
    canvas.setFont('DejaVu',8)
    canvas.setFillColor(colors.HexColor('#64748B'))
    canvas.drawString(18*mm,12*mm,'Blackjack Mathematical Model  ·  wersja 1.0')
    canvas.drawRightString(192*mm,12*mm,str(document.page))
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print('PDF',OUT,OUT.stat().st_size)
