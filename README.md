# automata-etendu (`automata_extensions`)

Extension pédagogique et non intrusive de `automata-lib==9.2.0` (UE **INF352**, L2 MIN, UGA — DSDA Valence).

## Modules inclus
- `automata_extensions/fa/` : `ExtendedFA`, `ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA` + mixins (`analyse`, `conversions`, `grammaire`, `visualisation`).
- `automata_extensions/regex/` : AST immuable, parseur, dérivées de Brzozowski, Thompson (`to_nfa`, `to_dfa`).
- `automata_extensions/grammar/` : `Grammar`, `RegularGrammar`, `ContextFreeGrammar`, `DerivationTree`.
- `automata_extensions/algebra/` : `TransitionMonoid`, `SyntacticMonoid`, `myhill_nerode_partition`, `is_morphism`.
- `automata_extensions/equations.py` & `automata_extensions/traces.py` : Arden, systèmes linéaires, traces DFA/NFA.
- `.github/workflows/ci.yml` : exécution automatique de `pytest -q`.

## Lancement rapide
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```
