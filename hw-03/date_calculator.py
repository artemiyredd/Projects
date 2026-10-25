from datetime import datetime                          # імпортуємо datetime з модуля datetime 

def parse_date(date):                                  # функція parse_date приймає рядок date у форматі "YYYY-MM-DD" і повертає об'єкт datetime, який представляє цю дату.
    return datetime.strptime(date, "%Y-%m-%d")         # використовується метод strptime для перетворення рядка у форматі "YYYY-MM-DD" на об'єкт datetime. Якщо рядок не відповідає цьому формату, буде згенеровано виняток ValueError. 

def get_days_from_today(date):                         # функція get_days_from_today приймає рядок date у форматі "YYYY-MM-DD" і повертає кількість днів між сьогоднішньою датою та цією датою. Якщо дата неправильного формату, функція повертає None.
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        print ("Invalid date format. Please use YYYY-MM-DD.")
        return None


    today = datetime.now().date()                      # отримуємо сьогоднішню дату за допомогою datetime.now().date() і зберігаємо її в змінній today.
    difference = today - target_date # обчислюємо різницю між сьогоднішньою датою та цільовою датою, використовуючи оператор віднімання. Результат зберігається в змінній difference.
    return difference.days                             # повертаємо кількість днів

print(get_days_from_today("2028-01-01"))