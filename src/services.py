from src.db_manager import DBManager

def print_countries_and_planes():
    """
    Выводит список стран и количество самолетов.
    """
    with DBManager() as db:
        print("Страны и количество самолетов:")
        for country_name, count in db.get_countries_and_aeroplanes_count():
            print(f"{country_name}: {count}")


def print_all_planes():
    """
    Выводит список всех самолетов, сохраненных в базе.
    """
    with DBManager() as db:
        print("\nВсе самолеты:")
        for plane in db.get_all_aeroplanes():
            print(plane)


def print_avg_speed():
    """
    Выводит среднюю скорость всех самолетов.
    """
    with DBManager() as db:
        speed = db.get_avg_speed()
        print(f"\nСредняя скорость: {speed}")


def print_planes_above_avg():
    """
    Выводит список самолетов со скоростью выше средней.
    """
    with DBManager() as db:
        print("\nСамолеты со скоростью выше средней:")
        for plane in db.get_aeroplanes_with_higher_speed():
            print(plane)
