from flask import Flask, jsonify, request
from flask_cors import CORS
# import os
import os
from dotenv import load_dotenv
from mistralai import Mistral

load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize Mistral Client
api_key = os.getenv("MISTRAL_API_KEY")
client = Mistral(api_key=api_key) if api_key else None

import json
import faiss
import numpy as np

# Load Knowledge Base
try:
    index = faiss.read_index("faiss_index.bin")
    with open("metadata.json", "r") as f:
        metadata = json.load(f)
    print("Knowledge Base Loaded.")
except Exception as e:
    print(f"Error loading knowledge base: {e}")
    index = None
    metadata = []

def retrieve_context(query, k=3):
    if not index or not client:
        return []
    
    try:
        # Generate embedding for query
        resp = client.embeddings.create(
            model="mistral-embed",
            inputs=[query]
        )
        query_embedding = np.array([resp.data[0].embedding]).astype('float32')
        
        # Search index
        distances, indices = index.search(query_embedding, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(metadata):
                item = metadata[idx]
                results.append({
                    "text": item["text"],
                    "source": item["source"],
                    "score": float(distances[0][i])
                })
        return results
    except Exception as e:
        print(f"Retrieval error: {e}")
        return []

@app.route('/api/query', methods=['POST'])
def query_knowledge_base():
    data = request.json
    query = data.get('query', '')
    
    if not client:
        return jsonify({"response": "Erreur: Clé API Mistral non configurée."}), 500

    try:
        # 1. Retrieve relevant documents
        sources = retrieve_context(query)
        
        # 2. Construct Prompt
        context_text = "\n\n".join([f"Source ({s['source']}): {s['text']}" for s in sources])
        
        if not context_text:
            context_text = "Aucun document pertinent trouvé dans la base de connaissances."

        system_prompt = (
            "Tu es l'assistant IA expert de Garcia Ingénierie. Tu aides les ingénieurs. "
            "Utilise le CONTEXTE suivant pour répondre à la question de l'utilisateur. "
            "Cite tes sources (nom du fichier) quand c'est possible. "
            "Si la réponse n'est pas dans le contexte, dis-le clairement, puis utilise tes connaissances générales."
        )

        user_message = f"CONTEXTE:\n{context_text}\n\nQUESTION:\n{query}"

        # 3. Call Mistral
        chat_response = client.chat.complete(
            model="mistral-large-latest",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )
        
        response_text = chat_response.choices[0].message.content
        
        # Extract unique source names for UI
        source_names = list(set([s['source'] for s in sources]))
        
        return jsonify({
            "response": response_text,
            "sources": source_names
        })
    except Exception as e:
        print(f"Mistral API Error: {e}")
        return jsonify({"response": "Désolé, une erreur est survenue lors de l'appel à l'IA."}), 500

from services.building_service import get_building_data

@app.route('/api/building/search', methods=['POST'])
def search_building():
    data = request.json
    address = data.get('address')
    
    if not address:
        return jsonify({"error": "Adresse manquante"}), 400
        
    result = get_building_data(address)
    
    if "error" in result:
        return jsonify(result), 404
        
    return jsonify(result)

from services.aps_service import aps_service

@app.route('/api/project/aps', methods=['POST'])
def generate_aps():
    data = request.json
    # data is the full object returned by /building/search
    
    if not data:
        return jsonify({"error": "Données manquantes"}), 400
        
    # Extract sub-objects if needed, or pass full dict
    building_data = data
    climate_data = data.get("climate_info", {})
    carbon_data = data.get("carbon_ref", {})
    
    report = aps_service.generate_aps_report(building_data, climate_data, carbon_data)
    
    if "error" in report:
        return jsonify(report), 500
        
    return jsonify(report)

from services.apd_service import apd_service

@app.route('/api/project/apd', methods=['POST'])
def generate_apd():
    data = request.json
    
    if not data:
        return jsonify({"error": "Données manquantes"}), 400
        
    building_data = data
    climate_data = data.get("climate_info", {})
    # For now, default scenario or extract from request if UI supports selection
    selected_scenario = data.get("selected_scenario", "Pompe à Chaleur Air/Eau")
    
    report = apd_service.generate_apd_dossier(building_data, climate_data, selected_scenario)
    
    if "error" in report:
        return jsonify(report), 500
        
    return jsonify(report)

from services.pro_service import pro_service

@app.route('/api/project/pro', methods=['POST'])
def generate_pro():
    data = request.json
    
    if not data:
        return jsonify({"error": "Données manquantes"}), 400
    
    # Needs APD output
    building_data = data.get("building_data")
    apd_data = data.get("apd_data")

    if not building_data or not apd_data:
        # Fallback if called with flat structure
        building_data = data
        apd_data = {"report": data.get("apd_report", "")}

    report = pro_service.generate_pro_dossier(building_data, apd_data)
    
    if "error" in report:
        return jsonify(report), 500
        
    return jsonify(report)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
