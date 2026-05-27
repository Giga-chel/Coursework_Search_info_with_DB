import requests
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
