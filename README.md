# Connect Four cu MCTS și minimax

Proiect pentru disciplina Inteligență Artificială: un joc de Connect Four (4 în linie) în care un om joacă împotriva calculatorului. Calculatorul își alege mutările cu unul dintre doi algoritmi, la alegerea utilizatorului: Monte Carlo Tree Search (MCTS) sau minimax.

> **Stadiu:** în lucru. Jocul și experimentele care compară cei doi algoritmi sunt gata. Urmează documentația. Detalii în [PROGRESS.md](PROGRESS.md).

## Jocul

Doi jucători plasează pe rând câte o piesă într-o tablă cu 7 coloane și 6 rânduri. Piesa cade pe cea mai de jos poziție liberă din coloana aleasă. Câștigă primul jucător care aliniază 4 piese pe orizontală, verticală sau diagonală. Dacă tabla se umple fără câștigător, jocul se termină la egalitate.

## Algoritmii

### MCTS

Pentru fiecare mutare, MCTS construiește un arbore de căutare repetând patru pași:

1. **Selecție:** coboară în arbore cu formula UCT, care echilibrează explorarea mutărilor noi și exploatarea celor promițătoare.
2. **Expansiune:** adaugă în arbore o mutare neîncercată.
3. **Simulare:** joacă aleatoriu până la finalul partidei.
4. **Backpropagation:** actualizează vizitele și victoriile pe drumul înapoi spre rădăcină; o remiză valorează 0,5.

La final se alege mutarea cu cele mai multe vizite. Utilizatorul poate seta numărul de simulări: în general, mai multe simulări înseamnă un joc mai bun, dar un timp de gândire mai lung.

### Minimax

Minimax calculează toate variantele cu un anumit număr de mutări înainte, presupunând că ambii jucători joacă optim: AI-ul alege scorul maxim, iar adversarul scorul minim. Pozițiile neterminate primesc un scor estimat, în funcție de grupurile de 4 celule care mai pot fi câștigate și de piesele din centru. Retezarea alfa-beta sare peste variantele care nu mai pot schimba rezultatul.

Utilizatorul poate seta adâncimea de căutare, între 1 și 8 mutări înainte.

## Compararea algoritmilor

Fiecare pereche a jucat 30 de partide, câte 15 cu fiecare algoritm la prima mutare:

| MCTS | Minimax | Victorii MCTS – minimax | Timp pe mutare MCTS / minimax |
|---|---|---|---|
| 200 de simulări | adâncime 3 | 8 – 22 | 0,004 s / 0,002 s |
| 1000 de simulări | adâncime 4 | 11 – 19 | 0,019 s / 0,007 s |
| 1000 de simulări | adâncime 5 | 13 – 17 | 0,019 s / 0,018 s |
| 5000 de simulări | adâncime 5 | 20 – 10 | 0,092 s / 0,017 s |

Minimax a câștigat mai des în primele trei perechi, dar la 1000 de simulări și adâncime 5 diferența este prea mică pentru a spune care algoritm este mai bun, iar timpii sunt aproape egali. Cu 5000 de simulări, MCTS a câștigat mai des, dar a avut nevoie de aproximativ 5 ori mai mult timp pe mutare. La 30 de partide pe pereche, rezultatele rămân orientative.

Toate rezultatele, inclusiv cele dintre variante de MCTS cu numere diferite de simulări, sunt în [results/REZULTATE.md](results/REZULTATE.md).

## Structura proiectului

Codul este organizat după modelul MVC (Model–View–Controller):

- **Model:** regulile jocului și cei doi algoritmi, fără nicio legătură cu interfața grafică.
- **View:** tot ce se vede pe ecran; citește modelul, dar nu îl modifică.
- **Controller:** leagă acțiunile utilizatorului de model și de interfață.

| Fișier | Conținut |
|---|---|
| `src/main.py` | Punctul de pornire și bucla principală |
| `src/model/connect4.py` | Motorul jocului: mutări, detectarea victoriei și a remizei, clonarea stării |
| `src/model/mcts/node.py` | Clasa `Node`: selecția UCT și expansiunea |
| `src/model/mcts/random_playout.py` | Simularea aleatoare |
| `src/model/mcts/backpropagation.py` | Actualizarea vizitelor și a victoriilor |
| `src/model/mcts/tree.py` | Bucla MCTS: construirea arborelui și funcția `search()` |
| `src/model/minimax/evaluation.py` | Scorul estimat al unei poziții neterminate |
| `src/model/minimax/search.py` | Algoritmul minimax cu retezare alfa-beta |
| `src/model/minimax/path.py` | Drumul anticipat și scorurile afișate în interfață |
| `src/model/session.py` | Partida om vs AI: setările, rândul la mutare, rularea AI-ului în fundal |
| `src/view/game_view.py` | Tabla, panoul de setări și animația pieselor |
| `src/view/tree_view.py` | Arborele căutării MCTS |
| `src/view/minimax_view.py` | Arborele minimax, de-a lungul drumului anticipat |
| `src/view/canvas.py`, `src/view/theme.py` | Desenarea la orice rezoluție; dimensiuni și culori |
| `src/controller/game_controller.py` | Transformă click-urile și tastele în acțiuni și decide când mută AI-ul |
| `src/experiments.py` | Partide AI vs AI pentru compararea algoritmilor |
| `results/` | Rezultatele experimentelor, în format Markdown și CSV |
| `tests/` | Teste unitare |

### Diagrama arhitecturii

![Diagrama arhitecturii proiectului](MarianMihalcut-proiect-IA-diagram.png)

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

Jocul se deschide pe tot ecranul; pentru ieșire, apasă Esc sau butonul „Ieșire”. Apasă pe o coloană pentru a plasa o piesă. În panoul din dreapta poți alege algoritmul, poți seta numărul de simulări sau adâncimea, poți alege cine începe și poți porni un joc nou. După fiecare mutare a AI-ului, în dreapta apare analiza lui: arborele căutării pentru MCTS sau, pentru minimax, scorurile de pe fiecare nivel al drumului anticipat.

## Rularea experimentelor

```bash
python src/experiments.py
```

Comanda se rulează din rădăcina proiectului și suprascrie fișierele din `results/`.

## Rularea testelor

```bash
python -m pytest
```
