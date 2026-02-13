import requests
import os

BDNB_API_KEY = "grhx6sjjzkinzu1zwv" # In production, use os.getenv
BASE_URL = "https://api.bdnb.io/v1/bdnb"

headers = {
    "X-Api-Key": BDNB_API_KEY
}

def get_building_data(address):
    """
    Retrieves building data from an address using BDNB API.
    Returns a dictionary with technical details or None if not found.
    """
    try:
        # 1. Geocoding to get BAN ID (cle_interop_adr)
        geo_url = f"{BASE_URL}/geocodage"
        geo_resp = requests.get(geo_url, params={"q": address}, headers=headers)
        geo_resp.raise_for_status()
        features = geo_resp.json().get("features", [])
        
        if not features:
            return {"error": "Adresse non trouvée."}
        
        # Take the best match
        best_match = features[0]
        ban_id = best_match["properties"].get("id")
        
        if not ban_id:
             return {"error": "Identifiant BAN non trouvé pour cette adresse."}

        # 1b. Get External Data (Weather / Carbon)
        from services.external_data_service import external_data_service
        lat, lon = best_match["geometry"]["coordinates"][1], best_match["geometry"]["coordinates"][0]
        weather_data = external_data_service.get_weather_data(lat, lon)
        carbon_factors = external_data_service.get_carbon_factors()

        # 2. Get Building Group ID
        rel_url = f"{BASE_URL}/donnees/rel_batiment_groupe_adresse"
        rel_resp = requests.get(rel_url, params={"cle_interop_adr": f"eq.{ban_id}", "limit": 1}, headers=headers)
        rel_resp.raise_for_status()
        rel_data = rel_resp.json()
        
        if not rel_data:
             return {"error": "Aucun bâtiment associé à cette adresse (Relation manquante)."}
             
        bg_id = rel_data[0].get("batiment_groupe_id")

        # 3. Get Building Data
        data_url = f"{BASE_URL}/donnees/batiment_groupe_complet"
        data_resp = requests.get(data_url, params={"batiment_groupe_id": f"eq.{bg_id}", "limit": 1}, headers=headers)
        data_resp.raise_for_status()
        building_data = data_resp.json()
        
        if not building_data:
            return {"error": "Données techniques introuvables pour ce bâtiment."}
            
        data = building_data[0]
        
        # 4. Format relevant data
        return {
            "address": best_match["properties"]["label"],
            "construction_year": data.get("annee_construction"),
            "dpe_energy_class": data.get("classe_conso_energie_dpe_tertiaire") or data.get("classe_bilan_dpe"),
            "dpe_ges_class": data.get("classe_emission_ges_dpe_tertiaire") or data.get("classe_emission_ges"),
            "usage": data.get("usage_principal_bdnb_open"),
            "wall_material": data.get("mat_mur_txt"),
            "roof_material": data.get("mat_toit_txt"),
            "height": data.get("hauteur_mean"),
            "floors": data.get("nb_niveau"),
            "heating_type": data.get("type_installation_chauffage"),
            "heating_energy": data.get("type_energie_chauffage"),
            "coordinates": best_match["geometry"]["coordinates"],
            "climate_info": weather_data,
            "carbon_ref": carbon_factors,
            "ban_id": ban_id,
            "bdnb_id": bg_id
        }

    except Exception as e:
        print(f"Error in BuildingService: {e}")
        return {"error": str(e)}
