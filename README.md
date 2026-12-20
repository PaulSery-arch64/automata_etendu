# automata_etendu

Extension modulaire autour de **automata-lib** (version 9.2.0) par héritage multiple et mixins, sans modifier la bibliothèque d'origine ni casser l'immuabilité des automates.

## Fonctionnalités
- Algorithmes sur automates finis (parcours, accessibilité/coaccessibilité, émondage, complétion, complément, minimisation, relations).
- Opérations sur les langages, expressions régulières (dérivées/conversions), grammaires et exports (`DOT`, `SVG`, `PDF`, `TikZ`).
- API composable retournant de nouveaux objets sans muter `self`.

## Installation
- Python `3.11+` (testé localement sous Python `3.14.7`)
- `automata-lib==9.2.0` (et dépendances de `pyproject.toml` / `requirements.txt`)

    pip install -e ".[dev]"

## Exemples d'usage

    pytest -q && python -m automata_extensions.demo

## Licence et attribution
Projet basé sur [automata-lib](https://pypi.org/project/automata-lib/) (licence MIT conservée dans `LICENSE`).

> Note CI : GitHub Actions peut échouer sur `actions/checkout@v4` (`fatal: mismatched algorithms: client sha1; server sha256`, incompatibilité runner/dépôt SHA-256), sans impact sur les 32 tests locaux (`HEAD` : `e40bd285...`).
