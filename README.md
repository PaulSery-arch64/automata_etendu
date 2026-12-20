# automata-etendu (`automata_extensions`)

Extension pédagogique et non intrusive de [**automata-lib**](https://pypi.org/project/automata-lib/) (version figée **9.2.0**) reposant sur l'héritage multiple et des mixins (`ExtendedFA`, `ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA`), sans modifier les fichiers sources d'origine.

## Architecture
- `automata_extensions/fa/mixins/` : `analyse.py`, `conversions.py`, `grammaire.py`, `visualisation.py`.
- `automata_extensions/fa/` : `base.py`, `dfa.py`, `nfa.py`, `gnfa.py`.
- `tests/` : `test_mixins_analyse.py`, `test_analyse_complement_scc.py`, `test_relations_minimize.py`.
- `pyproject.toml`, `requirements.txt`, `LICENSE`.

Les opérations retournent de nouveaux automates (immutabilité respectée) et prennent en charge `allow_partial=True` lorsque nécessaire après élagage.

## Fonctionnalités
- **Analyse (`AnalyseMixin`)** : parcours DFS/BFS, `accessible_states`, `coaccessible_states`, `useful_states`, `trim`, `is_trim`, `is_empty`, `is_complete`, `complete`, `complement`, `strongly_connected_components`, `has_cycle`.
- **Relations & minimisation** : `product`, `intersection`, `language_subset`, `is_equivalent`, `minimize_hopcroft`.
- **Conversions (`ConversionsMixin`)** : `reverse`.
- **Visualisation (`VisualisationMixin`)** : `dot`, `graph`, `svg` (validé avec Graphviz 16.1.2).

## Installation
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"
```