# Scout · E-commerce product search

Scout is a local catalogue and an interactive guide to information retrieval. A shopper can misspell a model, combine several words and narrow a large result set by price or brand. A student can inspect which postings matched, how a score was calculated and how much retrieval cost.

Search 10,000 synthetic products, navigate frequency-ranked suggestions by keyboard, reject corrections, combine filters, sort six ways and revisit results via URL. Each product links to six or fewer cosine neighbours. Search Lab exposes the index, Trie, edit matrix, weighted scores and heap. Analytics tracks local search requests. Benchmarks loads saved measurements.

```mermaid
flowchart LR
  React[React + Vite] -->|GET /api| API[FastAPI + Pydantic]
  API --> Engine[Python search engine]
  API -->|SQLAlchemy| SQL[(SQLite)]
  SQL -->|startup snapshot| Engine
  Engine --> Trie[Trie + spelling buckets]
  Engine --> Index[Postings + sparse TF-IDF]
  Index --> Heap[Top-K heap]
  API --> Report[Benchmark JSON]
```

## Run on Windows with existing dependencies

From the repository root in PowerShell, use the existing Python 3.11+ environment with the packages listed in backend/requirements-dev.txt. These commands do not install packages. The virtual environment inherits the host libraries.

```powershell
python -m venv --without-pip --system-site-packages .venv
.\.venv\Scripts\python -m backend.database seed
.\.venv\Scripts\python -m uvicorn backend.main:app --port 8017
```

In a second PowerShell terminal, point SCOUT_MODULES at an existing node_modules containing React 19, React DOM, Lucide React and Vite 8. Use Node 22.12+ or 24.

```powershell
Set-Location frontend
$env:SCOUT_MODULES = (Resolve-Path 'D:\existing-project\frontend\node_modules').Path
$env:Path = "$env:SCOUT_MODULES\.bin;$env:Path"
npm.cmd run dev -- --host 127.0.0.1
```

The shared mode uses built-in hash navigation, local CSS and SVG charts. The standard mode uses React Router, Tailwind CSS utilities and Recharts. Both use native Fetch and the same API. Vite forwards /api to 127.0.0.1:8017. Use [Explore](http://127.0.0.1:5173/) and [Swagger](http://127.0.0.1:8017/docs). Set environment variables in the shell before startup. The root .env.example is a reference.

## Optional fresh environment

These installation commands are for a fresh machine with permission to install dependencies. Use a new terminal without SCOUT_MODULES.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r backend/requirements-dev.txt
.\.venv\Scripts\python -m backend.database seed
.\.venv\Scripts\python -m uvicorn backend.main:app --port 8017
# Second terminal
Set-Location frontend
npm.cmd install
npm.cmd run dev
```

On macOS or Linux use the equivalent commands below.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
python -m backend.database seed
python -m uvicorn backend.main:app --port 8017
# Second terminal
cd frontend && npm install && npm run dev
```

## Verify and explore

Run Python commands from the root using the configured interpreter. The benchmark command rewrites tracked reports and needs more memory for 50,000 products.

```powershell
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m backend.scripts.benchmark
# In the configured frontend terminal
npm.cmd run build
```

On Python 3.13.2 with 10,000 products, postings construction took 674.12 ms. For “wireless headphones” the median pre-tokenized scan took 1.6279 ms and indexed retrieval took 0.0508 ms for the same 314 IDs. The median of seven paired speedups was 46.64×. These are candidate timings. See [measurements and limitations](docs/BENCHMARKS.md).

## Reading map

- [Data source, generation and import](backend/data/DATASET.md) and [SQLite design](docs/DATABASE.md)
- [Architecture](docs/ARCHITECTURE.md), [API](docs/API.md), [code walkthrough](docs/CODE_WALKTHROUGH.md) and [algorithms](docs/ALGORITHMS.md)
- [Learning plan](docs/LEARNING_GUIDE.md), [interview practice](docs/INTERVIEW_PREPARATION.md) and [progress](PROJECT_PROGRESS.md)

The in-memory catalogue is rebuilt on restart, local history is shared by users of this instance, and the ranker matches words without semantic understanding. Measure the Trie before scaling. A compact prefix structure, better labels and snapshot persistence are possible next steps. See [limitations](docs/LIMITATIONS.md).
