import re                                                       # імпортуємо модуль re для роботи з регулярними виразами

def normalize_phone(phone_number):                              # функція normalize_phone приймає рядок phone_number, який представляє номер телефону, і повертає його у форматі +380XXXXXXXXX. Якщо номер телефону починається з "+", він залишається без змін. Якщо номер починається з "380", додається "+" на початку. Якщо номер не починається з "+", додається "+38" на початку.
    cleaned_number = re.sub(r"[^0-9+]", "",  phone_number)

    if cleaned_number.startswith("+"):
        return cleaned_number
    elif cleaned_number.startswith("380"):
        return "+" + cleaned_number
    else: 
        return '+38' + cleaned_number


result = normalize_phone("12345678")                             # викликаємо функцію normalize_phone з рядком "12345678" і зберігаємо результат у змінній result
print(result)  # Output: +380501233234   