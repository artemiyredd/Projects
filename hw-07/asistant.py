import re
from collections import UserDict
from datetime import datetime, timedelta


class Field:
    # Базовий клас для полів контакту. Зберігає значення та дає змогу вивести його як текст.

    def __init__(self, incoming_value):
        # Записує передане значення в атрибут self.value.
        self.value = incoming_value

    def __str__(self):
        # Повертає текстове представлення значення для str() і print().
        return str(self.value)


class Name(Field):
    # Поле імені контакту. Зберігає ім'я після перевірки.

    def __init__(self, incoming_name):
        # Перевіряє, чи ім'я є рядком і чи містить воно хоча б один непробільний символ.
        if not isinstance(incoming_name, str) or not incoming_name.strip():
            raise ValueError("Name must be a non-empty string.")

        super().__init__(incoming_name)


class Phone(Field):
    # Поле телефонного номера. Зберігає його як рядок, щоб зберегти початкові нулі.

    def __init__(self, incoming_number):
        # Приймає лише рядок із десяти цифр від 0 до 9.
        error_message = "Phone must be a string of 10 digits"

        if not isinstance(incoming_number, str):
            raise ValueError(error_message)

        if (
            len(incoming_number) != 10
            or not incoming_number.isascii()
            or not incoming_number.isdigit()
        ):
            raise ValueError(error_message)

        super().__init__(incoming_number)


class Birthday(Field):
    # Поле дня народження. Зберігає дату як об'єкт datetime для календарних обчислень.

    def __init__(self, birthday_text):
        # Перевіряє точний формат DD.MM.YYYY і перетворює рядок на календарну дату.
        error_message = "Invalid date format. Use DD.MM.YYYY"

        if not isinstance(birthday_text, str):
            raise ValueError(error_message)

        if re.fullmatch(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}", birthday_text) is None:
            raise ValueError(error_message)

        try:
            parsed_birthday = datetime.strptime(birthday_text, "%d.%m.%Y")
        except ValueError:
            raise ValueError(error_message) from None

        super().__init__(parsed_birthday)

    def __str__(self):
        # Повертає дату у форматі DD.MM.YYYY, доповнюючи числа нулями за потреби.
        day = self.value.day
        month = self.value.month
        year = self.value.year
        return f"{day:02d}.{month:02d}.{year:04d}"


class Record:
    # Запис одного контакту. Містить ім'я, список телефонів і необов'язковий день народження.

    def __init__(self, incoming_name):
        # Створює запис із перевіреним ім'ям, порожнім списком телефонів і значенням None для дати.
        self.name = Name(incoming_name)
        self.phones = []
        self.birthday = None

    def add_phone(self, incoming_number):
        # Перевіряє номер через Phone і додає його до списку телефонів контакту.
        new_phone = Phone(incoming_number)
        self.phones.append(new_phone)

    def find_phone(self, number_to_find):
        # Шукає точний збіг номера. Повертає об'єкт Phone або None, якщо збігів немає.
        for saved_phone in self.phones:
            if saved_phone.value == number_to_find:
                return saved_phone

        return None

    def remove_phone(self, number_to_remove):
        # Видаляє знайдений номер або викликає ValueError, якщо такого номера немає.
        found_phone = self.find_phone(number_to_remove)

        if found_phone is None:
            raise ValueError("Phone not found")

        self.phones.remove(found_phone)

    def edit_phone(self, old_number, new_number):
        # Знаходить старий номер і замінює його на новий після перевірки.
        old_phone = self.find_phone(old_number)

        if old_phone is None:
            raise ValueError("Phone not found")

        new_phone = Phone(new_number)
        phone_index = self.phones.index(old_phone)
        self.phones[phone_index] = new_phone

    def add_birthday(self, birthday_text):
        # Створює перевірений об'єкт Birthday та записує його в поле дня народження.
        # Якщо перевірка завершується помилкою, попередня дата зберігається.
        new_birthday = Birthday(birthday_text)
        self.birthday = new_birthday

    def format_phones(self):
        # Об'єднує номери в один рядок через крапку з комою або повертає "Not set".
        if not self.phones:
            return "Not set"

        phone_numbers = []

        for saved_phone in self.phones:
            phone_numbers.append(saved_phone.value)

        return "; ".join(phone_numbers)

    def __str__(self):
        # Формує рядок із даними контакту для команди all.
        phones_text = self.format_phones()
        birthday_text = "Not set"

        if self.birthday is not None:
            birthday_text = str(self.birthday)

        return (
            f"Contact name: {self.name.value}, phones: {phones_text}, "
            f"birthday: {birthday_text}"
        )


class AddressBook(UserDict):
    # Адресна книга. Зберігає об'єкти Record за іменами та обчислює дати привітань.

    def add_record(self, incoming_record):
        # Записує контакт у словник, використовуючи ім'я як ключ.
        self.data[incoming_record.name.value] = incoming_record

    def find(self, name_to_find):
        # Повертає запис за іменем або None, якщо контакту в книзі немає.
        return self.data.get(name_to_find)

    def delete(self, name_to_delete):
        # Видаляє контакт за іменем, якщо він є в адресній книзі.
        self.data.pop(name_to_delete, None)

    @staticmethod
    def birthday_in_year(birth_date, target_year):
        # Підставляє потрібний рік, щоб отримати дату святкування дня народження.
        try:
            return birth_date.replace(year=target_year)
        except ValueError:
            # У невисокосний рік переносимо 29 лютого на 1 березня.
            return birth_date.replace(year=target_year, month=3, day=1)

    def get_upcoming_birthdays(self):
        # Знаходить дні народження від сьогодні до кінця шостого наступного дня.
        # Повертає імена й дати привітань у хронологічному порядку.
        today = datetime.today().date()
        upcoming_birthdays = []

        for contact_record in self.data.values():
            if contact_record.birthday is None:
                continue

            birth_date = contact_record.birthday.value.date()
            next_birthday = self.birthday_in_year(birth_date, today.year)

            # Якщо день народження вже минув цього року, перевіряємо наступний рік.
            if next_birthday < today:
                next_birthday = self.birthday_in_year(birth_date, today.year + 1)

            days_until_birthday = (next_birthday - today).days

            if 0 <= days_until_birthday < 7:
                congratulation_date = next_birthday
                weekday = congratulation_date.weekday()

                # Привітання із суботи та неділі переносимо на понеділок.
                if weekday == 5:
                    congratulation_date = congratulation_date + timedelta(days=2)
                elif weekday == 6:
                    congratulation_date = congratulation_date + timedelta(days=1)

                upcoming_birthdays.append({
                    "name": contact_record.name.value,
                    "congratulation_date": congratulation_date.strftime("%Y.%m.%d"),
                })

        upcoming_birthdays.sort(key=lambda entry: entry["congratulation_date"])
        return upcoming_birthdays


def input_error(func):
    # Декоратор повертає функцію-обгортку для обробки помилок у командах.

    def inner(*call_args, **call_kwargs):
        # Викликає обробник із переданими аргументами та повертає результат або текст помилки.
        try:
            return func(*call_args, **call_kwargs)
        except ValueError as error:
            return str(error)
        except IndexError:
            return "Enter user name"
        except KeyError:
            return "Contact not found"

    return inner


def parse_input(user_input):
    # Переводить введення в нижній регістр і відокремлює команду від списку аргументів.
    parts = user_input.lower().split()

    if not parts:
        return "", []

    command = parts[0]
    args = parts[1:]

    return command, args


@input_error
def add_contact(args, book):
    # Команда add створює контакт з телефоном або додає номер до наявного контакту.
    if len(args) != 2:
        raise ValueError("Give me name and phone please")

    contact_name, phone_text = args
    contact_record = book.find(contact_name)

    if contact_record is None:
        contact_record = Record(contact_name)
        contact_record.add_phone(phone_text)
        book.add_record(contact_record)
        return "Contact added."

    contact_record.add_phone(phone_text)
    return "Contact updated."


@input_error
def change_contact(args, book):
    # Команда change знаходить контакт за іменем і замінює вказаний номер.
    if len(args) != 3:
        raise ValueError("Give me name, old phone and new phone please")

    contact_name, old_number, new_number = args
    contact_record = book[contact_name]
    contact_record.edit_phone(old_number, new_number)

    return "Contact changed"


@input_error
def show_phone(args, book):
    # Команда phone повертає всі телефони вказаного контакту одним рядком.
    if len(args) != 1:
        raise ValueError("Enter exactly one contact name")

    contact_name = args[0]
    contact_record = book[contact_name]

    return contact_record.format_phones()


@input_error
def show_all(book):
    # Команда all формує список контактів, по одному запису на рядок.
    if not book:
        return "No contacts found"

    lines = []

    for contact_record in book.data.values():
        lines.append(str(contact_record))

    return "\n".join(lines)


@input_error
def add_birthday(args, book):
    # Команда add-birthday знаходить контакт і додає або оновлює його дату народження.
    if len(args) != 2:
        raise ValueError("Give me name and birthday in DD.MM.YYYY format")

    contact_name, birthday_text = args
    contact_record = book[contact_name]
    contact_record.add_birthday(birthday_text)

    return "Birthday added"


@input_error
def show_birthday(args, book):
    # Команда show-birthday повертає збережену дату або повідомлення про її відсутність.
    if len(args) != 1:
        raise ValueError("Enter exactly one contact name")

    contact_name = args[0]
    contact_record = book[contact_name]

    if contact_record.birthday is None:
        return "Birthday not found"

    return str(contact_record.birthday)


@input_error
def birthdays(args, book):
    # Команда birthdays формує список найближчих привітань для виведення в консоль.
    if args:
        raise ValueError("Enter birthdays without arguments")

    upcoming_birthdays = book.get_upcoming_birthdays()

    if not upcoming_birthdays:
        return "No upcoming birthdays"

    lines = []

    for birthday_entry in upcoming_birthdays:
        contact_name = birthday_entry["name"]
        congratulation_text = birthday_entry["congratulation_date"]
        lines.append(f"{contact_name}: {congratulation_text}")

    return "\n".join(lines)


def main():
    # Створює адресну книгу, читає команди в циклі та завершує роботу після close або exit.
    book = AddressBook()

    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter command: ")
        command, args = parse_input(user_input)

        if args and command in ("close", "exit", "hello", "all"):
            print(f"Use {command} without arguments.")
        elif command in ("close", "exit"):
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(args, book))
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()



