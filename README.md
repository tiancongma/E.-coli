# E.-coli

Production-ready Python scaffold for reproducible data, document parsing, and future LLM pipeline work.

## Project layout

```text
src/                 Application code
configs/             Versioned configuration
scripts/             Utility and pipeline entrypoints
docs/                Documentation
data/raw/            Ignored raw inputs
data/intermediate/   Ignored pipeline intermediates
data/results/        Ignored outputs and run artifacts
```

## Setup

1. Create or reuse the local virtual environment:

   ```bash
   python3 -m venv .venv
   ```

2. Activate it:

   ```bash
   source .venv/bin/activate
   ```

3. Install dependencies when you are ready:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy environment defaults if needed:

   ```bash
   cp .env.example .env
   ```

## Data hygiene

- Keep datasets, parsed documents, experiment outputs, and run-specific artifacts out of Git.
- Store sensitive keys only in `.env`, never in committed config files.
- Treat `data/raw/`, `data/intermediate/`, and `data/results/` as local working directories.
