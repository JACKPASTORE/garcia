import os
import json
import faiss
import numpy as np
import pdfplumber
from docx import Document
from mistralai import Mistral
from dotenv import load_dotenv

load_dotenv()

# Configuration
API_KEY = os.getenv("MISTRAL_API_KEY")
SOURCE_DIR = "../../" 
INDEX_FILE = "faiss_index.bin"
METADATA_FILE = "metadata.json"
CHUNK_SIZE = 1024  # Characters roughly
BATCH_SIZE = 10   # Batch size for embedding requests

if not API_KEY:
    raise ValueError("MISTRAL_API_KEY not found in .env")

client = Mistral(api_key=API_KEY)

def extract_text_from_pdf(path):
    text = ""
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF {path}: {e}")
    return text

def extract_text_from_docx(path):
    text = ""
    try:
        doc = Document(path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX {path}: {e}")
    return text

def chunk_text(text, size=CHUNK_SIZE):
    chunks = []
    # Simple chunking for now
    for i in range(0, len(text), size):
        chunks.append(text[i:i+size])
    return chunks

def get_embeddings(texts):
    try:
        resp = client.embeddings.create(
            model="mistral-embed",
            inputs=texts
        )
        return [data.embedding for data in resp.data]
    except Exception as e:
        print(f"Embedding error: {e}")
        return []

def main():
    print("Starting ingestion...")
    documents = [] # List of {text, source, chunk_id}
    
    # 1. Scanning and Extraction
    for root, dirs, files in os.walk(SOURCE_DIR):
        if "ai-assistant-prototype" in root or ".git" in root:
            continue
            
        for file in files:
            file_path = os.path.join(root, file)
            ext = file.lower().split('.')[-1]
            
            content = ""
            if ext == 'pdf':
                print(f"Processing PDF: {file}")
                content = extract_text_from_pdf(file_path)
            elif ext == 'docx':
                print(f"Processing DOCX: {file}")
                content = extract_text_from_docx(file_path)
            elif ext == 'txt':
                 print(f"Processing TXT: {file}")
                 try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                 except: pass
            
            if content.strip():
                chunks = chunk_text(content)
                for i, chunk in enumerate(chunks):
                    documents.append({
                        "id": len(documents),
                        "text": chunk,
                        "source": file,
                        "path": file_path
                    })

    print(f"Total chunks extracted: {len(documents)}")
    
    if not documents:
        print("No documents found to ingest.")
        return

    # 2. Embedding creation (Batched)
    all_embeddings = []
    for i in range(0, len(documents), BATCH_SIZE):
        batch_docs = documents[i:i+BATCH_SIZE]
        batch_texts = [d["text"] for d in batch_docs]
        print(f"Embedding batch {i} to {i+len(batch_texts)}...")
        
        embeddings = get_embeddings(batch_texts)
        if embeddings:
            all_embeddings.extend(embeddings)
        else:
            # Handle empty/failed embeddings by adding zeros or skipping
            # Ideally we skip, but for index sync we keep alignment
            # For prototype: simple skip logic might break alignment. 
            # Adding zero vector to keep index valid
            all_embeddings.extend([ [0.0]*1024 ] * len(batch_texts)) 
            
    # 3. FAISS Indexing
    if all_embeddings:
        dimension = len(all_embeddings[0]) 
        index = faiss.IndexFlatL2(dimension)
        
        # Convert to numpy float32
        embeddings_np = np.array(all_embeddings).astype('float32')
        index.add(embeddings_np)
        
        # Save Index
        faiss.write_index(index, INDEX_FILE)
        print(f"Saved FAISS index with {index.ntotal} vectors.")
        
        # Save Metadata
        with open(METADATA_FILE, 'w') as f:
            json.dump(documents, f)
        print("Saved metadata.json.")
        
    print("Ingestion complete.")

if __name__ == "__main__":
    main()
