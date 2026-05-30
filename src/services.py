from src.db_manager import DBManager

def print_countries_and_planes():
    """
    Выводит список стран и количество самолетов.
    """
    with DBManager() as db:
        print("Страны и количество самолетов:")
        for country_name, count in db.get_countries_and_aeroplanes_count():
            print(f"{country_name}: {count}")

