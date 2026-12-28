# MCTS Connect Four: stadiul proiectului

Un joc de Connect Four (4 în linie) în care un om joacă împotriva calculatorului. Calculatorul își alege mutările cu unul dintre cei doi algoritmi implementați, Monte Carlo Tree Search (MCTS) sau minimax, ale căror rezultate vor fi comparate. Proiectul este realizat de Vlad și Marian.

## Privire de ansamblu

| Săptămâna | Temă | Stadiu |
|---|---|---|
| 1 | Setup și proiectare | Finalizată |
| 2 | Motorul jocului și arborele MCTS | Finalizată |
| 3 | MCTS complet | Finalizată, cu un bug de corectat |
| 4 | Interfața grafică | Finalizată |
| 5 | Minimax și compararea algoritmilor | **În lucru** |
| 6 | Documentația | Neîncepută |
| 7 | Ultimele corecturi și prezentarea | Neîncepută |

✅ = finalizat, ⬜ = de făcut

## Săptămâna 1: Setup și proiectare

| Vlad | Marian |
|---|---|
| ✅ README | ✅ Repository-ul și structura de foldere |
| | ✅ Interfața jocului: `get_legal_moves`, `play`, `clone`, `is_terminal`, `winner`, `current_player` |
| | ✅ Reprezentarea tablei, o matrice 6×7 |

## Săptămâna 2: Motorul jocului și arborele MCTS

| Vlad | Marian |
|---|---|
| ✅ `src/model/mcts/node.py`: clasa `Node`, selecția UCT și expansiunea, cu teste | ✅ `src/model/connect4.py`: motorul jocului, cu teste |

## Săptămâna 3: MCTS complet

| Vlad | Marian |
|---|---|
| ✅ `src/model/mcts/tree.py`: funcția `search(state, n_simulations)`, care alege mutarea AI-ului, cu teste | ✅ `src/model/mcts/random_playout.py` și `backpropagation.py`: simularea aleatoare și actualizarea arborelui, cu teste |
| | ⬜ Corectarea bug-ului din backpropagation, descris mai jos |

**Bug-ul:** după o mutare câștigătoare, `play()` nu schimbă jucătorul curent, dar `backpropagate()` presupune că l-a schimbat, așa că nodul câștigător primește 0 puncte în loc de 1. AI-ul nu este afectat, deoarece `search()` îi transmite lui `backpropagate()` cine a făcut fiecare mutare. Pentru corectare, `play()` trebuie să schimbe jucătorul de fiecare dată și trebuie adăugat un test care pornește backpropagation dintr-o poziție câștigată.

## Săptămâna 4: Interfața grafică

| Vlad | Marian |
|---|---|
| ✅ Tabla, plasarea pieselor prin click, animația de cădere, mesajul de victorie/remiză | |
| ✅ Câmpul pentru numărul de simulări, alegerea jucătorului care începe, restart | |
| ✅ Rularea AI-ului într-un fir de execuție separat, ca fereastra să nu se blocheze | |

## Săptămâna 5: Minimax și compararea algoritmilor

Pașii pentru minimax sunt descriși în [MINIMAX_PLAN.md](MINIMAX_PLAN.md).

| Vlad | Marian |
|---|---|
| ✅ `src/view/tree_view.py`: panou cu arborele căutării MCTS, cu vizitele și rata de victorie pentru fiecare coloană | ⬜ `src/experiments.py`: script pentru meciuri AI vs AI |
| ✅ `src/model/minimax/`: algoritmul minimax cu retezare alfa-beta, cu teste | ⬜ Experimentele MCTS cu 50 / 200 / 1000 / 5000 de simulări |
| ✅ Integrarea minimax în interfață: alegerea algoritmului și a adâncimii de căutare | ⬜ Experimentele MCTS vs minimax: ratele de victorie și timpul pe mutare, exportate în tabele |
| ⬜ Corectarea bug-urilor (comun) | ⬜ Corectarea bug-urilor (comun) |

## Săptămâna 6: Documentația (8–10 pagini)

| Vlad | Marian |
|---|---|
| ⬜ Aspectele teoretice despre MCTS, modalitatea de rezolvare, listările de cod MCTS | ⬜ Descrierea problemei, aspectele teoretice despre minimax, listările de cod pentru minimax și motorul jocului |
| ⬜ Listările de cod pentru interfața grafică | ⬜ Rezultatele experimentelor MCTS cu numere diferite de simulări |
| ⬜ Compararea MCTS cu minimax: tabele și comentarii (comun) | ⬜ Compararea MCTS cu minimax: tabele și comentarii (comun) |
| ⬜ Capturi de ecran din joc (comun) | ⬜ Capturi de ecran din joc (comun) |
| ⬜ Concluzii, bibliografie, lista cu ce a lucrat fiecare (comun) | ⬜ Concluzii, bibliografie, lista cu ce a lucrat fiecare (comun) |
| ⬜ Încărcarea pe Moodle (comun) | ⬜ Încărcarea pe Moodle (comun) |

## Săptămâna 7: Ultimele corecturi și prezentarea

| Vlad | Marian |
|---|---|
| ⬜ Ultimele corecturi și un README curat (comun) | ⬜ Ultimele corecturi și un README curat (comun) |
| ⬜ Repetarea demo-ului: joc live împotriva MCTS și împotriva minimax (comun) | ⬜ Repetarea demo-ului: joc live împotriva MCTS și împotriva minimax (comun) |
| ⬜ Să poată explica ambii algoritmi | ⬜ Să poată explica ambii algoritmi |
