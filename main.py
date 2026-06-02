import logging

from src.config import COUNTRIES
from src.data_fetcher import get_country_info, get_flights_in_bbox
from src.database import create_tables
from src.db_manager import DBManager
from src.services import print_countries_and_planes, print_all_planes, print_avg_speed, print_planes_above_avg

# Настройка логирования
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def process_country(country_name, db):
    """
    Обрабатывает одну страну: получает информацию, сохраняет в базу,
    получает самолеты и сохраняет их.

    Args:
        country_name (str): Название страны.
        db (DBManager): Экземпляр менеджера базы данных.
    """
    try:
        country = get_country_info(country_name)
        if not country:
            logging.warning(f"Нет данных о стране: {country_name}")
            return
        logging.info(f"Обработка страны: {country_name}")
    except Exception as e:
        logging.error(f"Ошибка при получении данных о стране {country_name}: {e}")
        return

    try:
        country_id = db.insert_country(
            name=country["name"], lat=country["lat"], lon=country["lon"], bounding_box=country["bounding_box"]
        )
        logging.info(f"Данные о стране '{country_name}' сохранены с ID {country_id}")
    except Exception as e:
        logging.error(f"Ошибка при сохранении данных о стране {country_name}: {e}")
        return

    try:
        flights = get_flights_in_bbox(
            country["bounding_box"]["min_lat"],
            country["bounding_box"]["max_lat"],
            country["bounding_box"]["min_lon"],
            country["bounding_box"]["max_lon"],
        )
        logging.info(f"Найдено {len(flights)} самолетов в районе {country_name}")
    except Exception as e:
        logging.error(f"Ошибка при получении данных о самолетах для {country_name}: {e}")
        return

    for flight in flights:
        try:
            db.insert_aeroplane(flight, country_id)
            logging.info(f"Добавлен самолет: {flight.get('icao24')}")
        except Exception as e:
            logging.error(f"Ошибка при вставке самолета {flight.get('icao24', 'N/A')}: {e}")


def main():
    """
    Основная функция запуска программы.
    """
    try:
        create_tables()
        logging.info("Таблицы успешно созданы или уже существуют.")
    except Exception as e:
        logging.error(f"Ошибка при создании таблиц: {e}")
        return

    with DBManager() as db:
        for country_name in COUNTRIES:
            process_country(country_name, db)

    print_countries_and_planes()
    print_all_planes()
    print_avg_speed()
    print_planes_above_avg()

if __name__ == "__main__":
    main()
