# DataScience Agentic RAG

Assistant intelligent multi-agent specialise
en Machine Learning et Data Science.

## Equipe

- Manar Lhouel
- Oumayma Bayar

## Contexte

Ce projet constitue une evolution de notre
assistant documentaire RAG classique vers
une architecture Agentic RAG Multi-Agent.

## Fonctionnalites

- Recherche documentaire dans des PDF.
- Recherche vectorielle avec FAISS.
- Interrogation dynamique de SQLite.
- Recherche Web avec Tavily.
- Orchestration dynamique avec LangGraph.
- Memoire conversationnelle.
- Reflection et correction automatique.
- Validation des citations.
- Guardrails et securite SQL.
- Interface Streamlit.
- Benchmark comparatif des architectures.

## Architecture

```mermaid
flowchart TD

    U[Utilisateur] --> UI[Streamlit]

    UI --> G[Guardrails et Memoire]

    G --> O[Orchestrateur LangGraph]

    O --> D[Document Agent]
    O --> S[SQL Agent]
    O --> W[Web Agent]

    D --> F[FAISS et PDF]

    S --> DB[(SQLite)]

    W --> T[Tavily API]

    D --> SYN[Synthese]
    S --> SYN
    W --> SYN

    SYN --> R[Reflection]

    R -->|Correction| SYN

    R -->|Validation| A[Reponse finale]
```

Voir [Architecture complete](docs/architecture_final.md).

## Technologies

- Python
- LangChain
- LangGraph
- Groq
- FAISS
- Sentence Transformers
- SQLite
- Tavily
- Streamlit
- Pytest
- Pandas
- Matplotlib

## Installation

Cloner le depot :

```powershell
git clone https://github.com/projetRaag/DataScience-Agentic-RAG.git

cd DataScience-Agentic-RAG
```

Creer un environnement virtuel avec une version
de Python compatible avec les dependances :

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

Installer les dependances :

```powershell
python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

## Configuration

Copier le fichier exemple :

```powershell
Copy-Item .env.example .env
```

Renseigner les cles API Groq et Tavily
dans le fichier .env.

Ne jamais publier les cles API sur GitHub.

## Corpus documentaire

Le projet utilise trois documents universitaires :

- concordia.pdf
- fermin.pdf
- jku.pdf

Les fichiers doivent etre presents dans data/.

Le fichier data/sources.json conserve
les references documentaires.

## Base de donnees

Pour initialiser une nouvelle base SQLite :

```powershell
python -m database.init_db
```

Le catalogue de formations est fictif.

Il contient des formations, des sessions
et des inscriptions.

L'integration SQL est limitee aux requetes
en lecture seule.

## Execution

### RAG classique

```powershell
python -m streamlit run app.py
```

### Agentic RAG

```powershell
python -m streamlit run app_agentic.py
```

## Tests unitaires

```powershell
python -m pytest -v
```

## Tests d'integration

Ces tests utilisent les API externes.

```powershell
python -m tests.demo_final
```

## Benchmark

### RAG classique

```powershell
python -m evaluation.benchmark_classic
```

### Agentic RAG documentaire

```powershell
python -m evaluation.benchmark_agentic --mode document
```

### Agentic RAG multi-source

```powershell
python -m evaluation.benchmark_agentic --mode full
```

### Evaluation

```powershell
python -m evaluation.analyze_results prepare
```

Completer manuellement le fichier
evaluation/results/manual_evaluation.csv.

```powershell
python -m evaluation.analyze_results analyze

python -m evaluation.final_report
```

## Documentation

- [Architecture](docs/architecture_final.md)
- [Benchmark](docs/benchmark_j4.md)
- [Interface](docs/interface_j4.md)
- [Resultats](docs/results_summary.md)
- [Rapport final](docs/rapport_final.md)

## Limites

- Dependances aux API externes.
- Latence variable.
- Risque d'hallucinations.
- Cout supplementaire des appels LLM.
- Validation du perimetre non infaillible.

## Projet academique

Architecture 2 : Multi-Agent RAG.