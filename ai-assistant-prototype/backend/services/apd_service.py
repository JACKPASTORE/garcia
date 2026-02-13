import os
from mistralai import Mistral

class APDService:
    def __init__(self):
        api_key = os.getenv("MISTRAL_API_KEY")
        self.client = Mistral(api_key=api_key) if api_key else None

    def generate_apd_dossier(self, building_data, climate_data, selected_scenario="Pompe à Chaleur Air/Eau"):
        """
        Generates an APD (Avant-Projet Définitif) dossier with detailed sizing.
        """
        if not self.client:
            return {"error": "Clé API Mistral manquante."}

        system_prompt = """
Tu es un ingénieur fluide expert (CVC/Plomberie/Elec).
Ton rôle : Produire le Dossier APD (Avant-Projet Définitif) pour le scénario retenu.
Il ne s'agit plus de comparer, mais de **dimensionner** et de **spécifier**.

Tu dois produire une NOTE DE CALCUL SIMULÉE et des SPÉCIFICATIONS TECHNIQUES DÉTAILLÉES.

Structure du livrable APD :
1.  **Hypothèses de Base** : Rappel DJU ({dju}), T° base, Déperditions estimées (W/K).
2.  **Dimensionnement CVC (Chauffage/Ventilation)** :
    *   **Puissance à installer** : Calcul estimatif (ex: P = G * V * DeltaT).
    *   **Sélection Matériel** : Type de PAC (puissance à +7°C et -7°C), Ballon tampon (Volume), ECS.
    *   **Émetteurs** : Régime d'eau (ex: 45/35°C), Type de radiateurs ou plancher.
    *   **Ventilation** : Débits réglementaires (Cuisine, SDB, WC), Type de centrale (Double flux ?).
3.  **Dimensionnement Électrique** :
    *   **Bilan de puissance** : Abonnement tarifaire estimé (kVA).
    *   **Câblage** : Section de câble d'alimentation principale (ex: RO2V 5G16 pour xx m).
    *   **Protection** : Calibre disjoncteur général et protection PAC (Courbe D, 30mA Type F).
4.  **Conformité & Normes** :
    *   Citer les DTU applicables (ex: DTU 65.16 pour PAC).
    *   Conformité RE2020 (Bbio, Cep).

Sois très précis avec des chiffres (même estimés par ratio) pour faire "Vrai Ingénieur".
"""

        dju = climate_data.get('dju_chauffage', 2000)
        
        user_content = f"""
Données Projet :
- Bâtiment : {building_data.get('address')} ({building_data.get('construction_year')})
- Surface/Volume estimé : {building_data.get('floors')} niveaux, Hauteur {building_data.get('height')}m.
- Isolation : {building_data.get('wall_material')} / {building_data.get('roof_material')}.
- Scénario Technique Retenu : {selected_scenario}

Données Climatiques :
- DJU : {dju}
- Climat : {climate_data.get('climate_zone')}

Génère le dossier technique APD maintenant.
"""

        try:
            response = self.client.chat.complete(
                model="mistral-large-latest",
                messages=[
                    {"role": "system", "content": system_prompt.format(dju=dju)},
                    {"role": "user", "content": user_content}
                ]
            )
            content = response.choices[0].message.content
            # Clean up potential markdown fences
            content = content.replace("```markdown", "").replace("```", "").strip()
            return {"report": content}
        except Exception as e:
            print(f"APD Generation Error: {e}")
            return {"error": str(e)}

apd_service = APDService()
