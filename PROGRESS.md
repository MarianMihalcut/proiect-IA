# MCTS Connect Four: stadiul proiectului

Un joc de Connect Four (4 în linie) în care un om joacă împotriva calculatorului. Calculatorul își alege mutările cu algoritmul Monte Carlo Tree Search (MCTS). Proiectul este realizat de Vlad și Marian.

## Privire de ansamblu

| Săptămâna | Temă | Stadiu |
|---|---|---|
| 1 | Setup și proiectare | Finalizată |
| 2 | Motorul jocului și arborele MCTS | Finalizată |
| 3 | MCTS complet | Finalizată, cu un bug de corectat |
| 4 | Interfața grafică | Finalizată |
| 5 | Statistici și experimente | **În lucru** |
| 6 | Documentația | Neîncepută |
| 7 | Ultimele corecturi și prezentarea | Neîncepută |

✅ = finalizat, ⬜ = de făcut

## Săptămâna 1: Setup și proiectare

| Vlad | Marian |
|---|---|
| ✅ README | ✅ Repository-ul și structura de foldere (planificat pentru Vlad) |
| ✅ Proiectarea modulului MCTS | ✅ Interfața jocului: `get_legal_moves`, `play`, `clone`, `is_terminal`, `winner`, `current_player` (planificat ca sarcină comună) |
| | ✅ Reprezentarea tablei, o matrice 6×7 |

## Săptămâna 2: Motorul jocului și arborele MCTS

| Vlad | Marian |
|---|---|
| ✅ Clasa `Node`, selecția UCT și expansiunea (`src/mcts.py`) | ✅ Motorul jocului și testele unitare (`src/connect4.py`) |

## Săptămâna 3: MCTS complet

| Vlad | Marian |
|---|---|
| ✅ `search(state, n_simulations)`, cu teste: câștigă imediat când poate, blochează o pierdere imediată | ✅ Simularea aleatoare (rollout) și backpropagation, cu teste (`src/mcts_helpers.py`) |
| | ⬜ Corectarea bug-ului din backpropagation, descris mai jos |

**Bug-ul:** după o mutare câștigătoare, `play()` nu schimbă jucătorul curent, dar `backpropagate()` presupune că l-a schimbat, așa că nodul câștigător primește 0 puncte în loc de 1. AI-ul nu este afectat, deoarece `search()` îi transmite lui `backpropagate()` cine a făcut fiecare mutare. Pentru corectare, `play()` trebuie să schimbe jucătorul de fiecare dată și trebuie adăugat un test care pornește backpropagation dintr-o poziție câștigată.

## Săptămâna 4: Interfața grafică

| Vlad | Marian |
|---|---|
| ✅ Tabla, plasarea pieselor prin click, animația de cădere, mesajul de victorie/remiză (planificat pentru Marian) | |
| ✅ Câmpul pentru numărul de simulări, alegerea jucătorului care începe, restart | |
| ✅ Rularea AI-ului într-un fir de execuție separat, ca fereastra să nu se blocheze | |

## Săptămâna 5: Statistici și experimente

| Vlad | Marian |
|---|---|
| ✅ Panou cu arborele căutării: vizitele și rata de victorie pentru fiecare coloană, la fiecare mutare a AI-ului (`src/gui.py`) | ⬜ Experimente AI vs AI cu 50 / 200 / 1000 / 5000 de simulări: ratele de victorie și timpul pe mutare, exportate în tabele |
| ⬜ Corectarea bug-urilor și capturi de ecran (comun) | ⬜ Corectarea bug-urilor și capturi de ecran (comun) |

## Săptămâna 6: Documentația (8–10 pagini)

| Vlad | Marian |
|---|---|
| ⬜ Aspectele teoretice despre MCTS, modalitatea de rezolvare, listările de cod MCTS | ⬜ Descrierea problemei, rezultatele, listările de cod pentru GUI și motorul jocului |
| ⬜ Concluzii, bibliografie, lista cu ce a lucrat fiecare (comun) | ⬜ Concluzii, bibliografie, lista cu ce a lucrat fiecare (comun) |
| ⬜ Încărcarea pe Moodle (comun) | ⬜ Încărcarea pe Moodle (comun) |

## Săptămâna 7: Ultimele corecturi și prezentarea

| Vlad | Marian |
|---|---|
| ⬜ Ultimele corecturi și un README curat (comun) | ⬜ Ultimele corecturi și un README curat (comun) |
| ⬜ Repetarea demo-ului: joc live cu un număr mic și unul mare de simulări (comun) | ⬜ Repetarea demo-ului: joc live cu un număr mic și unul mare de simulări (comun) |
| ⬜ Să poată explica tot algoritmul | ⬜ Să poată explica tot algoritmul |
