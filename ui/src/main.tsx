import { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './table.css'

type Action = 'Hit' | 'Stand' | 'Split' | 'Double'
type Phase = 'opening' | 'upcard' | 'peek' | 'decision' | 'hitCard' | 'doubleCard' | 'splitCard' | 'dealer' | 'done'
type Hand = { cards: string[], total: number, soft: boolean, stake: number }
type Option = { action: Action, ev: number, win: number, zero: number, loss: number }
type Round = { phase: Phase, active: number, dealer: string[], dealerTotal: number, result: number | null, hands: Hand[], options: Option[] }
const ranks = 'A 2 3 4 5 6 7 8 9 10 J Q K'.split(' ')
const names: Record<Action, string> = { Hit: 'Dobierz', Stand: 'Stój', Split: 'Rozdziel', Double: 'Podwój' }
const signed = (n: number, digits = 3) => n.toLocaleString('pl-PL', { signDisplay: 'exceptZero', minimumFractionDigits: digits, maximumFractionDigits: digits })
const percent = (n: number) => (100 * n).toLocaleString('pl-PL', { maximumFractionDigits: 1 }) + '%'
const prompts: Record<Phase, string> = {
  opening: 'Wprowadź kartę gracza', upcard: 'Wprowadź odkrytą kartę krupiera',
  peek: 'Czy krupier ma blackjacka?', decision: 'Wybierz ruch',
  hitCard: 'Wprowadź dobraną kartę', doubleCard: 'Wprowadź kartę po podwojeniu',
  splitCard: 'Wprowadź kartę po rozdzieleniu', dealer: 'Wprowadź kolejną kartę krupiera',
  done: 'Rozdanie zakończone'
}

function Cards({ cards, hidden = false }: { cards: string[], hidden?: boolean }) {
  return <div className="cards">{cards.map((rank, index) =>
    <span className="card face" key={index}><small>{rank}</small>{rank}</span>)}
    {Array.from({ length: Math.max(0, 2 - cards.length) }, (_, index) =>
      <span key={'slot' + index} className={'card ' + (hidden && cards.length + index === 1 ? 'back' : 'slot')}
        aria-label={hidden && cards.length + index === 1 ? 'Zakryta karta' : 'Miejsce na kartę'}>{hidden && cards.length + index === 1 ? '♠' : '+'}</span>)}
  </div>
}

function App() {
  const [round, setRound] = useState<Round | null>(null)
  const [history, setHistory] = useState<string[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const lock = useRef(false)
  async function load(events: string[]) {
    if (lock.current) return
    lock.current = true
    setBusy(true)
    setError('')
    try {
      const response = await fetch('/api/round', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(events) })
      if (!response.headers.get('content-type')?.includes('application/json')) throw new Error('Sprawdź połączenie z lokalnym serwerem Pythona.')
      const data = await response.json()
      if (!response.ok) throw new Error(data.error)
      setRound(data)
      setHistory(events)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Błąd połączenia.')
    } finally { lock.current = false; setBusy(false) }
  }
  useEffect(() => { void load([]) }, [])
  const send = (event: string) => void load([...history, event])
  const phase = round?.phase
  const best = round?.options[0]
  const split = round?.hands.length === 2
  const cardEntry = phase && !['done', 'decision', 'peek'].includes(phase)
  const playerTurn = phase && !['dealer', 'done', 'upcard', 'peek'].includes(phase)

  return <><header><div className="wrap mast"><div className="brand"><i>♠</i> BJplaya</div><span>Laboratorium blackjacka</span></div></header>
    <main className="wrap">
      <div className="title"><h1>Stół analityczny<span>.</span></h1>
        <button className="secondary" disabled={busy || !history.length} onClick={() => load([])}>↻  Nowe rozdanie</button></div>
      {error && <div role="alert" className="error">{error} <button onClick={() => load(history)}>Połącz ponownie</button></div>}
      <div className="layout"><section className="left">
        <div className="felt">
          <div className="tabletop"><span>♠　 BJPLAYA</span><span>BLACKJACK  3:2</span></div>
          <div className="seat"><div className="caption">Krupier {round?.dealer.length ? <b>{round.dealerTotal}</b> : null}</div>
            <Cards cards={round?.dealer ?? []} hidden={phase !== 'done'}/></div>
          <div className="divider"><span>♦</span></div>
          <div className="hands">{(round?.hands ?? [{ cards: [], total: 0, stake: 1, soft: false }]).map((hand, i) =>
            <div className={'seat ' + (split && playerTurn && i === round?.active ? 'activeHand' : '')} key={i}>
              <div className="caption">{split ? 'Ręka ' + (i + 1) : 'Twoja ręka'} {hand.cards.length > 0 && <b>{hand.total}{hand.soft ? ' · soft' : ''}</b>}</div>
              <Cards cards={hand.cards}/>{(split || hand.stake > 1) && <small>Stawka ×{hand.stake}</small>}
            </div>)}</div>
        </div>
        <section className="controls panel"><div className="controlHead"><h2 aria-live="polite">{phase ? prompts[phase] : 'Łączenie ze stołem…'}{split && playerTurn ? ' · ręka ' + (round.active + 1) : ''}</h2>
          <button className="undo" disabled={!history.length || busy} onClick={() => load(history.slice(0, -1))}>↶ Cofnij</button></div>
          {cardEntry && <div className="ranks">{ranks.map(rank => <button key={rank} disabled={busy} onClick={() => send(rank)}>{rank}</button>)}</div>}
          {round?.phase === 'decision' && <div className="actions">{round.options.map(o => <button key={o.action} className={o === best ? 'primary' : ''} disabled={busy} onClick={() => send(o.action)}>{names[o.action]}</button>)}</div>}
          {phase === 'peek' && <div className="actions"><button disabled={busy} onClick={() => send('clear')}>Brak blackjacka</button><button disabled={busy} onClick={() => send('blackjack')}>Blackjack krupiera</button></div>}
          {round?.phase === 'done' && <p className="result">Wynik netto <strong>{signed(round.result!, 1)} j.</strong></p>}
        </section></section>
        <aside className="panel analysis"><div className="sectionHead"><span className="icon">∑</span><h2>Analiza decyzji</h2></div>
          {best ? <><div className="recommend"><small>Najwyższe EV</small><h3>{names[best.action]}</h3><span>{signed(best.ev)} j. na jednostkę stawki</span></div>
            <div className="tableScroll"><table><caption>{split ? 'Wyniki aktywnej ręki' : 'Porównanie ruchów'}</caption><thead><tr>{['Ruch', 'EV', 'Zysk', 'Zero', 'Strata'].map(s => <th key={s}>{s}</th>)}</tr></thead>
            <tbody>{round.options.map(o => <tr key={o.action}><th>{names[o.action]}</th><td>{signed(o.ev)}</td><td>{percent(o.win)}</td><td>{percent(o.zero)}</td><td>{percent(o.loss)}</td></tr>)}</tbody></table></div>
            <p className="note">EV to średni wynik netto w jednostkach początkowej stawki. Dla ruchu „Rozdziel” procenty dotyczą sumy obu rąk.</p></> :
            <div className="waiting"><div className="miniCards" aria-hidden="true"><i>♦</i><i>♠</i></div><h3>{phase === 'done' ? 'Rozdanie rozliczone' : 'Oczekiwanie na karty'}</h3>
              <p>{phase === 'done' ? 'Rozpocznij kolejne rozdanie lub cofnij ostatni wpis.' : phase === 'peek' ? 'Potwierdź wynik sprawdzenia blackjacka przez krupiera.' : phase === 'dealer' ? 'Decyzje gracza zakończone. Wpisuj odkrywane karty krupiera.' : 'Gdy przyjdzie czas na ruch, zobaczysz tu jego wartość i szansę na zysk.'}</p>
              {!history.length && round && <button className="example" disabled={busy} onClick={() => load(['8', '8', '6'])}>Wczytaj przykład  8 + 8 vs 6 →</button>}</div>}
          <details><summary>Zasady stołu</summary><p>Nieskończona talia. Krupier stoi na miękkim 17 i sprawdza blackjacka przy asie lub dziesiątce. Blackjack płaci 3:2. Można podwoić po splicie. Jedno rozdzielenie, po jednej karcie do rozdzielonych asów.</p></details>
        </aside></div>
    </main></>
}

createRoot(document.getElementById('root')!).render(<App/>)
