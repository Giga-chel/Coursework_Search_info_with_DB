import requests
from datetime import datetime, timezone
from src.config import HEADERS

def get_country_info(country_name):
    """
    Получает информацию о стране, включая координаты и bounding box, используя Nominatim API.

    Args:
        country_name (str): Название страны для поиска.

    Returns:
        dict или None: Словарь с информацией о стране:
            {
                'name': str,
                'lat': float,
                'lon': float,
                'bounding_box': {
                    'min_lat': float,
                    'max_lat': float,
                    'min_lon': float,
                    'max_lon': float
                }
            }
        или None, если страна не найдена.
    """
    url = "https://nominatim.openstreetmap.org/search"
    params = {'q': country_name, 'format': 'json', 'polygon_geojson': 1}

    response = requests.get(url, params=params, headers=HEADERS)
    data = response.json()

    if not data:
        return None

    item = data[0]
    lat, lon = float(item['lat']), float(item['lon'])

    bbox = item.get('boundingbox')
    if bbox:
        # Парсим bounding box, если он есть
        bounding_box = {
            "min_lat": float(bbox[0]),
            "max_lat": float(bbox[1]),
            "min_lon": float(bbox[2]),
            "max_lon": float(bbox[3])
        }
    else:
        # Если bounding box не найден, задаем приблизительные границы
        bounding_box = {
            "min_lat": lat - 5,
            "max_lat": lat + 5,
            "min_lon": lon - 10,
            "max_lon": lon + 10
        }

    return {
        "name": country_name,
        "lat": lat,
        "lon": lon,
        "bounding_box": bounding_box
    }


def get_flights_in_bbox(min_lat, max_lat, min_lon, max_lon):
    """
    Получает список самолётов в заданной области через API OpenSky.

    Args:
        min_lat (float): Минимальная широта.
        max_lat (float): Максимальная широта.
        min_lon (float): Минимальная долгота.
        max_lon (float): Максимальная долгота.

    Returns:
        list: Список словарей с информацией о каждом самолете.
    """
    url = "https://opensky-network.org/api/states/all"
    params = {
        "lamin": min_lat,
        "lamax": max_lat,
        "lomin": min_lon,
        "lomax": max_lon
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code != 200:
            return []

        data = response.json()
        if not data or not data.get("states"):
            return []

        flights = []
        for state in data["states"]:
            # Формируем словарь для каждого рейса
            flights.append({
                "icao24": state[0],
                "callsign": state[1].strip() if state[1] else None,
                "origin_country": state[2],
                "time_position": datetime.fromtimestamp(state[3], tz=timezone.utc) if state[3] else None,
                "last_contact": datetime.fromtimestamp(state[4], tz=timezone.utc) if state[4] else None,
                "longitude": state[5],
                "latitude": state[6],
                "baro_altitude": state[7],
                "on_ground": state[8],
                "velocity": state[9],
                "true_track": state[10]
            })
        return flights
    except Exception as e:
        print(f"Ошибка при запросе к OpenSky: {e}")
        return []
