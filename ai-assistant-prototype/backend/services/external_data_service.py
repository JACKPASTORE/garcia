import requests
import datetime

class ExternalDataService:
    def __init__(self):
        pass

    def get_weather_data(self, lat, lon):
        """
        Fetches historical weather data (DJU approximation) from Open-Meteo.
        """
        try:
            # Get last year's data for full DJU calculation
            end_date = datetime.date.today()
            start_date = end_date - datetime.timedelta(days=365)
            
            url = "https://archive-api.open-meteo.com/v1/archive"
            params = {
                "latitude": lat,
                "longitude": lon,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "daily": ["temperature_2m_mean", "temperature_2m_min", "temperature_2m_max"],
                "timezone": "Europe/Paris"
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Simple DJU calculation (base 18°C)
            temps = data.get("daily", {}).get("temperature_2m_mean", [])
            dju_chauffage = sum(max(0, 18 - t) for t in temps if t is not None)
            
            return {
                "dju_chauffage": round(dju_chauffage),
                "mean_temp": round(sum(temps)/len(temps), 1) if temps else None,
                "climate_zone": self._determine_climate_zone(dju_chauffage)
            }
        except Exception as e:
            print(f"Weather API Error: {e}")
            return {"error": "Données météo non disponibles", "dju_chauffage": 2500} # Fallback default

    def _determine_climate_zone(self, dju):
        if dju < 2200: return "H3 (Méditerranéen)"
        if dju > 2800: return "H1 (Nord/Est)"
        return "H2 (Ouest/Centre)"

    def get_carbon_factors(self):
        """
        Returns emission factors for common energies (kgCO2e/kWh) and materials (kgCO2e/m2).
        Simulated from Base Carbone / ADEME data for prototype speed.
        A real implementation would query Datagir API.
        """
        return {
            "energies": {
                "electricite": 0.079,   # kgCO2e/kWh (Mix moyen France)
                "gaz": 0.227,           # kgCO2e/kWh
                "fioul": 0.324,         # kgCO2e/kWh
                "bois_granules": 0.030, # kgCO2e/kWh
                "reseau_chaleur": 0.150 # Moyenne
            },
            "materials": {
                "beton": 50,     # kgCO2e/m2 (Approx structure)
                "bois": 15,      # kgCO2e/m2
                "acier": 80,     # kgCO2e/m2
                "isolant_laine_verre": 5,
                "isolant_biosource": 1
            }
        }

external_data_service = ExternalDataService()
