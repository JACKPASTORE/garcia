# Assistant IA Garcia Ingénierie (Prototype RAG)

Ce projet est un prototype d'assistant IA pour le bureau d'études Garcia Ingénierie. Il utilise une architecture RAG (Retrieval-Augmented Generation) pour répondre aux questions techniques en se basant sur la documentation interne (PDF, CCTP, Normes).

## Architecture

*   **Frontend :** Next.js 14, Tailwind CSS, TypeScript.
*   **Backend :** Flask (Python 3.12).
*   **Intelligence :** Mistral AI (API) + Embeddings locaux (FAISS).
*   **Ingestion :** Script Python (`ingest.py`) pour indexer les documents.

## Installation

### Prérequis
*   Node.js 18+
*   Python 3.12+
*   Clé API Mistral

### 1. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Créer un fichier `.env` avec :
```
MISTRAL_API_KEY=votre_cle_ici
```

Lancer l'ingestion des documents (création de l'index) :
```bash
python3 ingest.py
```

Lancer le serveur :
```bash
python3 app.py
```
Le serveur écoute sur `http://localhost:5001`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```
L'application est accessible sur `http://localhost:3000`.

## Fonctionnalités

*   **Chat Technique :** Posez des questions sur les normes (NFC 15-100), les CCTP, etc.
*   **Sources :** L'IA cite les documents utilisés pour répondre.
*   **Interface Premium :** Design sombre/clair adapté aux professionnels.

## Structure du Projet

*   `backend/` : API Flask et scripts d'ingestion.
*   `frontend/` : Application Next.js.
*   `garcia/` : (Dossier parent) Contient les documents sources.
