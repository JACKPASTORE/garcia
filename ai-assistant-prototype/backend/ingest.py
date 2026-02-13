import os
import json
import faiss
import numpy as np
import pdfplumber
import pandas as pd
import extract_msg
import patoolib
import shutil
import tempfile
from pptx import Presentation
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

def extract_text_from_xlsx(path):
    text = ""
    try:
        xls = pd.ExcelFile(path)
        for sheet_name in xls.sheet_names:
            text += f"\n--- Sheet: {sheet_name} ---\n"
            df = xls.parse(sheet_name)
            text += df.to_string() + "\n"
    except Exception as e:
        print(f"Error reading XLSX {path}: {e}")
    return text

def extract_text_from_msg(path):
    text = ""
    try:
        msg = extract_msg.Message(path)
        text += f"Subject: {msg.subject}\n"
        text += f"Sender: {msg.sender}\n"
        text += f"Date: {msg.date}\n"
        text += f"Body:\n{msg.body}\n"
        msg.close()
    except Exception as e:
        print(f"Error reading MSG {path}: {e}")
    return text

def extract_text_from_pptx(path):
    text = ""
    try:
        prs = Presentation(path)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
    except Exception as e:
        print(f"Error reading PPTX {path}: {e}")
    return text

def chunk_text(text, size=CHUNK_SIZE):
    chunks = []
    # Simple chunking for now
    for i in range(0, len(text), size):
        chunks.append(text[i:i+size])
    return chunks

import time

def get_embeddings(texts):
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            resp = client.embeddings.create(
                model="mistral-embed",
                inputs=texts
            )
            return [data.embedding for data in resp.data]
        except Exception as e:
            if "429" in str(e) or "Too Many Requests" in str(e):
                print(f"Rate limit hit. Retrying in {retry_delay}s... (Attempt {attempt+1}/{max_retries})")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print(f"Embedding error: {e}")
                return []
    print("Max retries exceeded for embedding.")
    return []

def process_file(file_path, original_filename=None):
    """
    Processes a single file and returns a list of document chunks.
    original_filename: name to store in metadata (useful for extracted files)
    """
    if original_filename is None:
        original_filename = os.path.basename(file_path)

    ext = file_path.lower().split('.')[-1]
    content = ""
    
    # Text Extraction
    if ext == 'pdf':
        print(f"Processing PDF: {original_filename}")
        content = extract_text_from_pdf(file_path)
    elif ext == 'docx':
        print(f"Processing DOCX: {original_filename}")
        content = extract_text_from_docx(file_path)
    elif ext == 'xlsx':
        print(f"Processing XLSX: {original_filename}")
        content = extract_text_from_xlsx(file_path)
    elif ext == 'msg':
        print(f"Processing MSG: {original_filename}")
        content = extract_text_from_msg(file_path)
    elif ext == 'pptx':
        print(f"Processing PPTX: {original_filename}")
        content = extract_text_from_pptx(file_path)
    elif ext == 'txt':
         print(f"Processing TXT: {original_filename}")
         try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
         except: pass
    
    docs = []
    if content.strip():
        chunks = chunk_text(content)
        for chunk in chunks:
            docs.append({
                "text": chunk,
                "source": original_filename,
                "path": file_path
            })
    return docs

def process_recursive(root_dir):
    documents = []
    for root, dirs, files in os.walk(root_dir):
        if "ai-assistant-prototype" in root or ".git" in root or "__macosx" in root.lower():
            continue
            
        for file in files:
            file_path = os.path.join(root, file)
            ext = file.lower().split('.')[-1]
            
            if ext == 'rar':
                print(f"Processing Archive: {file}")
                # Create temp directory for extraction
                with tempfile.TemporaryDirectory() as temp_dir:
                    try:
                        patoolib.extract_archive(file_path, outdir=temp_dir, verbosity=-1)
                        # Process extracted files recursively
                        extracted_docs = process_recursive(temp_dir)
                        # Update metadata source to point to original RAR
                        for doc in extracted_docs:
                             # Keep trace of origin: "archive.rar > extracted_file.pdf"
                             doc["source"] = f"{file} > {doc['source']}"
                             doc["path"] = file_path # Point to archive path as generic ref
                             documents.append(doc)
                    except Exception as e:
                        print(f"Error processing RAR {file}: {e}")
            else:
                documents.extend(process_file(file_path))
                
    return documents

def main():
    print("Starting ingestion...")
    
    # 1. Scanning and Extraction (Recursive)
    documents = process_recursive(SOURCE_DIR)
    
    # Assign IDs
    for i, doc in enumerate(documents):
        doc["id"] = i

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
