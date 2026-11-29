from collections import UserDict

class Field:                          # створюємо базовий клас Field, який буде використовуватися для створення інших класів полів
    def __init__(self,value):         # ініціалізуємо об'єкт класу Field з вхідним значенням value
        self.value = value

    def __str__(self):               # повертаємо рядкове представлення об'єкта Field, яке є рядковим представленням його значення
        return str(self.value)

class Name(Field):                   # створюємо клас Name, який наслідує від класу Field
    def __init__(self, value):
        if not isinstance(value, str) or not value.strip():             # перевіряємо, чи є вхідне значення рядком і чи не є воно порожнім
            raise ValueError("Name must be a non-empty string.")

        super().__init__(value)         # ініціалізуємо батьківський клас Field з вхідним значенням value
 
class Phone(Field):           # створюємо клас Phone, який наслідує від класу Field
    def __init__(self,value):
        if not isinstance(value, str):
            raise ValueError ("Phone must be a string of 10 digits")

        if len(value) != 10 or not value.isascii() or not value.isdigit():
            raise ValueError ("Phone must be a string of 10 digits")

        super().__init__(value)

class Record:                                     # створюємо клас Record, який представляє запис у телефонній книзі
    def __init__(self, name):                     # ініціалізуємо об'єкт класу Record з вхідним значенням name
        self.name = Name(name)                    # створюємо об'єкт класу Name з вхідним значенням name і зберігаємо його в атрибуті name
        self.phones = []

    def add_phone(self, number):                  # створюємо метод add_phone, який додає новий номер телефону до списку телефонів запису
        phone = Phone(number)
        self.phones.append(phone)

    def find_phone(self, number):                 # створюємо метод find_phone, який шукає номер телефону в списку телефонів запису
        for phone in self.phones:
            if phone.value == number:
                return phone

        return None

    def remove_phone(self, number):              # створюємо метод remove_phone, який видаляє номер телефону зі списку телефонів запису
        phone = self.find_phone(number)
        if phone is None:
            raise ValueError("Phone not found")

        self.phones.remove(phone)

    def edit_phone(self, old_number, new_number):                 # створюємо метод edit_phone, який змінює номер телефону в списку телефонів запису
        old_phone = self.find_phone(old_number)
        if old_phone is None:
            raise ValueError("Phone not found")

        new_phone = Phone(new_number)
        index = self.phones.index(old_phone)
        self.phones[index] = new_phone

        
    def __str__(self):     # створюємо метод __str__, який повертає рядкове представлення об'єкта Record у форматі "Contact name: <name>, phones: <phone1>; <phone2>; ..."
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"

    
class AddressBook(UserDict):          # створюємо клас AddressBook, який наслідує від класу UserDict і представляє телефонну книгу
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        self.data.pop(name, None)


def main():          # створюємо функцію main, яка демонструє роботу класів Record та AddressBook
    book = AddressBook()

    john_record = Record("John")
    john_record.add_phone("1234567890")
    john_record.add_phone("5555555555")
    book.add_record(john_record)

    jane_record = Record("Jane")
    jane_record.add_phone("9876543210")
    book.add_record(jane_record)

    for record in book.data.values():
        print(record)

    john = book.find("John")
    john.edit_phone("1234567890", "1112223333")
    print(john)

    found_phone = john.find_phone("5555555555")
    print(f"{john.name}: {found_phone}")

    book.delete("Jane")


if __name__ == "__main__":         # виконуємо функцію main, якщо цей файл запускається як основний модуль
    main()        
