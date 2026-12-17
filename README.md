# DataScience Assistant

## Description

DataScience Assistant est un assistant documentaire intelligent basé sur l'architecture Retrieval-Augmented Generation (RAG), spécialisé dans le Machine Learning.

Il permet de poser des questions, de récupérer les passages documentaires pertinents et de générer des réponses accompagnées de citations vérifiables.

## Membres du projet

- Manar Lhouel : corpus documentaire, preprocessing, chunking, embeddings et indexation FAISS.
- Oumayma Bayar : retrieval, prompt engineering, génération avec Groq et interface Streamlit.
- Travail commun : intégration, tests, évaluation et documentation.

## Technologies

Python, PyMuPDF, LangChain Text Splitters, Sentence Transformers, FAISS, Groq API et Streamlit.

## Installation

1. Cloner le dépôt GitHub.
2. Créer un environnement virtuel avec `py -3.11 -m venv .venv`.
3. Activer l'environnement avec `source .venv/Scripts/activate` dans Git Bash sous Windows.
4. Installer les dépendances avec `pip install -r requirements.txt`.
5. Télécharger le corpus avec `python download_corpus.py`.
6. Copier `.env.example` vers `.env`.
7. Renseigner la clé API Groq et un modèle disponible.

## Lancement

Exécuter `streamlit run app.py`.

L'application est accessible sur http://localhost:8501.

## Corpus documentaire

Les documents proviennent de supports publics de Machine Learning. Leurs URL, noms de fichiers et pages sélectionnées sont disponibles dans `data/sources.json`.

Les PDF et l'index vectoriel ne sont pas inclus dans le dépôt. Ils sont récupérés ou générés localement.

## Pipeline RAG

Loading → Parsing → Preprocessing → Chunking → Embeddings → Indexing → Retrieval → Context Augmentation → Answer Generation.

## Fonctionnalités

- Questions et réponses documentaires.
- Citations et sources avec numéros de pages.
- Historique des échanges pendant la session.
- Mode diagnostic.
- Affichage des chunks et des scores de similarité.
- Refus lorsque les informations documentaires sont insuffisantes.

## Tests

Tests unitaires : `python -m pytest -q`.

Évaluation du RAG : `python -m tests.evaluate_rag`.

Les résultats sont sauvegardés dans le fichier local `results.json`.

## Sécurité

Les clés API sont configurées dans un fichier `.env` exclu du dépôt GitHub.