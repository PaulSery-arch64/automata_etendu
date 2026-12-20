# automata-etendu (`automata_extensions`)

Extension pédagogique et non intrusive de [**automata-lib**](https://pypi.org/project/automata-lib/) (version figée **9.2.0**) développée dans le cadre de l'UE **INF352** (L2 MIN, Université Grenoble Alpes — DSDA Valence). Elle repose sur l'héritage multiple et des mixins (`ExtendedFA`, `ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA`), sans modifier les fichiers sources d'origine.

## Architecture
- `automata_extensions/fa/` : `base.py` (`ExtendedFA`), `dfa.py` (`ExtendedDFA`), `nfa.py` (`ExtendedNFA`), `gnfa.py` (`ExtendedGNFA`).
- `automata_extensions/fa/mixins/` : `analyse.py` (`AnalyseMixin`), `conversions.py` (`ConversionsMixin`), `grammaire.py` (`GrammaireMixin`), `visualisation.py` (`VisualisationMixin`).
- `automata_extensions/{pda,regex,tm}/mixins/` : arborescence préparée pour les extensions futures.
- `tests/` : `test_mixins_analyse.py`, `test_analyse_complement_scc.py`, `test_relations_minimize.py`.
- `docs/documentation.pdf` : documentation exhaustive avec exemples minimaux fonctionnels.
- `pyproject.toml`, `requirements.txt`, `LICENSE`.

Les opérations retournent de nouveaux automates (immutabilité respectée) et prennent en charge `allow_partial=True` lorsque nécessaire après élagage.

## Fonctionnalités
- **Analyse (`AnalyseMixin`)** : `dfs_states`, `bfs_states`, `accessible_states`, `is_accessible`, `coaccessible_states`, `is_coaccessible`, `useful_states`, `is_trim`, `trim`, `is_empty`, `is_complete`, `complete`, `complement`, `strongly_connected_components`, `has_cycle`.
- **Relations & minimisation** : `product`, `intersection`, `language_subset`, `is_equivalent`, `minimize_hopcroft`.
- **Conversions (`ConversionsMixin`)** : `reverse`.
- **Grammaires (`GrammaireMixin`)** : `to_right_linear_grammar`.
- **Visualisation (`VisualisationMixin`)** : `dot`, `graph`, `svg` (validé avec Graphviz 16.1.2).

## Installation
- **Python** : 3.10+ (environnement virtuel recommandé)
- **Dépendances** : `automata-lib==9.2.0`, `pytest>=8.0`, `graphviz>=0.20` (voir `requirements.txt`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"
pytest -q
```

## Documentation et vidéo
- Documentation exhaustive (PDF) : `docs/documentation.pdf` *(à générer puis ajouter)*
- Vidéo de présentation (`SERY_Paul`) : `URL_YOUTUBE_A_AJOUTER` *(à remplacer une fois publiée, puis copier en Release GitHub)*

## Licence et attribution
Basé sur **automata-lib** (licence MIT, auteur original : Caleb Evans — https://github.com/caleb531/automata). Licence conservée dans `LICENSE`.