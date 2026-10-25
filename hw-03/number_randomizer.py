import random # 

def get_number_ticket(min, max, quantity):                                              # викликаємо функцію з трьома параметрами
    if type(min) is not int or type(max) is not int or type(quantity) is not int:       # запускаємо перевірку на тип даних
        return []
    if min < 1 or max > 1000 or min > max:                                              # запускаємо перевірку на діапазон значень
        return []
    if quantity < min or quantity > max:                                                # запускаємо перевірку на кількість чисел
        return []

    available_numbers = max - min + 1                                                   # обчислюємо кількість доступних чисел
    if quantity > available_numbers:                                                    # запускаємо перевірку на кількість доступних чисел
        return []

    numbers = random.sample(range(min, max + 1), quantity)                              # вибираємо випадкові числа

    return sorted(numbers)                                                              # повертаємо відсортований список чисел

lottery_numbers = get_number_ticket(5, 500, 500)                                        # викликаємо функцію для отримання лотерейних чисел
print("Ваші лотерейні числа:", lottery_numbers)                                         # виводимо результат