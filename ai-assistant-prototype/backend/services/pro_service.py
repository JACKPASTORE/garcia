import os
from mistralai import Mistral

class PROService:
    def __init__(self):
        api_key = os.getenv("MISTRAL_API_KEY")
        self.client = Mistral(api_key=api_key) if api_key else None

    def generate_pro_dossier(self, building_data, apd_data):
        """
        Generates PRO dossier (CCTP + DPGF) based on APD decisions.
        """
        if not self.client:
            return {"error": "Clé API Mistral manquante."}

        # Extract APD key info (simplified logic for prototype)
        # In a real app, we would parse the APD struct. Here we pass the full text for context.
        apd_context = apd_data.get("report", "Pas de données APD disponibles.")

        system_prompt = """
Tu es un économiste de la construction et ingénieur CVC expérimenté.
Ton rôle : Rédiger le Dossier de Consultation des Entreprises (DCE / Phase PRO).
Tu dois produire deux documents distincts basés sur l'Avant-Projet Définitif (APD).

1.  **CCTP (Cahier des Clauses Techniques Particulières) - Lot CVC** :
    *   Rédiger les articles techniques précis pour le lot Chauffage / Ventilation.
    *   Inclure : Prescriptions générales, Provenance des matériaux, Descriptif des ouvrages (PAC, Réseaux, Émetteurs).
    *   Ton : Contractuel, impératif ("L'entrepreneur devra...").

2.  **DPGF (Décomposition du Prix Global et Forfaitaire)** :
    *   Un tableau (format Markdown) listant les postes.
    *   Colonnes : N° Prix, Désignation, Unité, Quantité (estimée), Prix Unitaire (est.), Montant Total (est.).
    *   Inclure une ligne de total HT.

Base-toi strictement sur les choix techniques validés en APD.
"""

        user_content = f"""
Informations Projet :
- Adresse : {building_data.get('address')}
- Bâtiment : {building_data.get('construction_year')}, {building_data.get('floors')} niveaux.

Contexte Technique (Issu de l'APD) :
{apd_context}

Génère le dossier PRO comprenant CCTP et DPGF.
"""

        try:
            response = self.client.chat.complete(
                model="mistral-large-latest",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ]
            )
            content = response.choices[0].message.content
            # Clean up potential markdown fences
            content = content.replace("```markdown", "").replace("```", "").strip()
            return {"report": content}
        except Exception as e:
            print(f"PRO Generation Error: {e}")
            return {"error": str(e)}

pro_service = PROService()
