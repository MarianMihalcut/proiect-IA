# Connect Four cu Monte Carlo Tree Search

Proiect pentru disciplina Inteligență Artificială: un joc de Connect Four (4 în linie) în care un om joacă împotriva calculatorului. Calculatorul își alege mutările cu algoritmul Monte Carlo Tree Search (MCTS).

> **Stadiu:** în lucru. Se poate juca împotriva calculatorului în interfața grafică. Urmează experimentele AI vs AI. Detalii în [PROGRESS.md](PROGRESS.md).

## Jocul

Doi jucători plasează pe rând câte o piesă într-o tablă cu 7 coloane și 6 rânduri. Piesa cade pe cea mai de jos poziție liberă din coloana aleasă. Câștigă primul jucător care aliniază 4 piese pe orizontală, verticală sau diagonală. Dacă tabla se umple fără câștigător, jocul se termină la egalitate.

## Algoritmul

Pentru fiecare mutare, MCTS construiește un arbore de căutare repetând patru pași:

1. **Selecție:** coboară în arbore cu formula UCT, care echilibrează explorarea mutărilor noi și exploatarea celor promițătoare.
2. **Expansiune:** adaugă în arbore o mutare neîncercată.
3. **Simulare:** joacă aleatoriu până la finalul partidei.
4. **Backpropagation:** actualizează vizitele și victoriile pe drumul înapoi spre rădăcină; o remiză valorează 0,5.

La final se alege mutarea cu cele mai multe vizite. Utilizatorul poate seta numărul de simulări: în general, mai multe simulări înseamnă un joc mai bun, dar un timp de gândire mai lung.

## Structura proiectului

Codul este organizat după modelul MVC (Model–View–Controller):

- **Model:** regulile jocului și algoritmul MCTS, fără nicio legătură cu interfața grafică.
- **View:** tot ce se vede pe ecran; citește modelul, dar nu îl modifică.
- **Controller:** leagă acțiunile utilizatorului de model și de interfață.

| Fișier | Conținut |
|---|---|
| `src/main.py` | Punctul de pornire și bucla principală |
| `src/model/connect4.py` | Motorul jocului: mutări, detectarea victoriei și a remizei, clonarea stării |
| `src/model/mcts.py` | Clasa `Node`, selecția UCT, expansiunea, construirea arborelui și funcția `search()` |
| `src/model/mcts_helpers.py` | Simularea aleatoare și backpropagation |
| `src/model/session.py` | Partida om vs AI: setările, rândul la mutare, rularea AI-ului în fundal |
| `src/view/game_view.py` | Tabla, panoul de setări și animația pieselor |
| `src/view/tree_view.py` | Arborele căutării MCTS |
| `src/view/canvas.py`, `src/view/theme.py` | Desenarea la orice rezoluție; dimensiuni și culori |
| `src/controller/game_controller.py` | Transformă click-urile și tastele în acțiuni și decide când mută AI-ul |
| `tests/` | Teste unitare |

## Instalare

Este necesar Python 3.10 sau mai nou. Din rădăcina proiectului:

```bash
python3 -m venv .venv
source .venv/bin/activate        # pe Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Rularea jocului

```bash
python src/main.py
```

Jocul se deschide pe tot ecranul; pentru ieșire, apasă Esc sau butonul „Ieșire”. Apasă pe o coloană pentru a plasa o piesă. În panoul din dreapta poți seta numărul de simulări, poți alege cine începe și poți porni un joc nou. După fiecare mutare a AI-ului, în dreapta apare arborele căutării, cu rata de victorie și vizitele pentru fiecare coloană.

## Rularea testelor

```bash
python -m pytest
```
