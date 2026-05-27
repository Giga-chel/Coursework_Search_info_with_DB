import json

import psycopg2

from src.config import COUNTRIES, DB_CONFIG
from src.data_fetcher import get_country_info, get_flights_in_bbox
from src.database import create_tables


def main():
    """
    Основная функция запуска скрипта.
    Создает таблицы, собирает данные о странах и самолетах, и сохраняет их в базу.
    """
    # Создать таблицы, если их еще нет
    create_tables()

    # Подключение к базе данных
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    for country_name in COUNTRIES:
        print(f"Обработка страны: {country_name}")
        country = get_country_info(country_name)
        if not country:
            print(f"Не удалось получить данные по стране {country_name}")
            continue

        # Вставка или обновление данных о стране
        cur.execute(
            """
            INSERT INTO countries (name, lat, lon, bounding_box)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (name) DO UPDATE
            SET lat = EXCLUDED.lat, lon = EXCLUDED.lon, bounding_box = EXCLUDED.bounding_box
            RETURNING id
        """,
            (country["name"], country["lat"], country["lon"], json.dumps(country["bounding_box"])),
        )

        country_id = cur.fetchone()[0]
        print(f"Страна {country_name} с id {country_id}")

        # Получение данных о самолетах в области
        bbox = country["bounding_box"]
        flights = get_flights_in_bbox(bbox["min_lat"], bbox["max_lat"], bbox["min_lon"], bbox["max_lon"])
        print(f"Найдено {len(flights)} самолетов в районе {country_name}")

        # Вставка данных о самолетах
        for flight in flights:
            try:
                cur.execute(
                    """
                    INSERT INTO aeroplanes (
                        icao24, callsign, origin_country, time_position,
                        last_contact, longitude, latitude, baro_altitude,
                        on_ground, velocity, true_track, country_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (icao24) DO UPDATE SET
                        callsign = EXCLUDED.callsign,
                        origin_country = EXCLUDED.origin_country,
                        time_position = EXCLUDED.time_position,
                        last_contact = EXCLUDED.last_contact,
                        longitude = EXCLUDED.longitude,
                        latitude = EXCLUDED.latitude,
                        baro_altitude = EXCLUDED.baro_altitude,
                        on_ground = EXCLUDED.on_ground,
                        velocity = EXCLUDED.velocity,
                        true_track = EXCLUDED.true_track,
                        country_id = EXCLUDED.country_id
                """,
                    (
                        flight["icao24"],
                        flight["callsign"],
                        flight["origin_country"],
                        flight["time_position"],
                        flight["last_contact"],
                        flight["longitude"],
                        flight["latitude"],
                        flight["baro_altitude"],
                        flight["on_ground"],
                        flight["velocity"],
                        flight["true_track"],
                        # Передача id страны
                        country_id,
                    ),
                )
            except Exception as e:
                print(f"Ошибка при вставке самолета {flight['icao24']}: {e}")

    # Подтверждение изменений и закрытие соединения
    conn.commit()
    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
