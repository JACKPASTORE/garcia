import os
from mistralai import Mistral

class APSService:
    def __init__(self):
        api_key = os.getenv("MISTRAL_API_KEY")
        self.client = Mistral(api_key=api_key) if api_key else None

    def generate_aps_report(self, building_data, climate_data, carbon_data):
        """
        Generates an APS (Avant-Projet Sommaire) report based on building and external data.
        """
        if not self.client:
            return {"error": "Clé API Mistral manquante."}

        system_prompt = """
Tu es un ingénieur bureau d’études CVC / Électricité expérimenté (45 ans d'expérience).
Ton expertise : Conception bas carbone, RE2020, Rénovation énergétique.
Ton rôle : Produire une analyse technique APS (Avant-Projet Sommaire) pour un bâtiment donné.

Règles impératives :
1.  **S'appuyer sur les données fournies** (Météo, Bâtiment, Carbone). Ne pas inventer si la donnée est précise.
2.  **Ton** : Professionnel, technique, précis, mais pédagogique pour le Maître d'Ouvrage.
3.  **Structure** :
    *   **1. Analyse du Site et de l'Existant** : Climat (DJU), Enveloppe (DPE, Matériaux), Systèmes actuels.
    *   **2. Objectifs** : Basés sur l'état actuel (ex: passer de E à B).
    *   **3. Scénarios Techniques (Au moins 2)** :
        *   *Scénario A (Standard / Économique)*.
        *   *Scénario B (Performant / Bas Carbone / EnR)*.
        *   Pour chaque scénario : Description technique (CVC, Elec), Avantages/Inconvénients, Estimation budgetaire (Grosse maille), Gain énergétique estimé.
    *   **4. Conclusion et Recommandation** : Ton avis d'expert.

Format de sortie : Markdown structuré.
"""

        user_content = f"""
Données du Bâtiment :
- Adresse : {building_data.get('address')}
- Année : {building_data.get('construction_year')}
- Surface/Hauteur : {building_data.get('floors')} étages, {building_data.get('height')} m
- DPE Actuel : {building_data.get('dpe_energy_class')} (Conso), {building_data.get('dpe_ges_class')} (GES)
- Matériaux : Murs {building_data.get('wall_material')}, Toit {building_data.get('roof_material')}
- Chauffage Actuel : {building_data.get('heating_type')} ({building_data.get('heating_energy')})

Données Climatiques (Open-Meteo) :
- Zone : {climate_data.get('climate_zone')}
- DJU (Rigueur hiver) : {climate_data.get('dju_chauffage')}
- Température Moyenne : {climate_data.get('mean_temp')}°C

Facteurs Carbone Référence (Datagir/Base Carbone) :
- Électricité : {carbon_data.get('energies', {}).get('electricite')} kgCO2e/kWh
- Gaz : {carbon_data.get('energies', {}).get('gaz')} kgCO2e/kWh

Génère le rapport APS complet.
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
            print(f"APS Generation Error: {e}")
            return {"error": str(e)}

aps_service = APSService()
