import requests

def get_forecast(latitude, longitude):
    headers = {
        'User-Agent': 'minu vinge pythoni klient'
    }
    response = requests.get(f'https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={latitude}&lon={longitude}', headers=headers)
    return response.json()