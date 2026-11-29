import pickle
import re
from collections import UserDict
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory


# Файл адресної книги розміщується в тій самій папці, що й main.py.
DATA_FILE = Path(__file__).resolve().with_name("addressbook.pkl")


class Field:
    # Базовий клас для імені, номера телефону та дати народження.
    def __init__(self, incoming_value):
        # Зберігає передане значення в атрибуті поточного об'єкта.
        self.value = incoming_value

    def __str__(self):
        # Викликається під час str() і повертає значення як рядок.
        return str(self.value)


class Name(Field):
    # Поле імені контакту.
    def __init__(self, incoming_name):
        # Перевіряє, що ім'я є рядком і містить щось, крім пробілів.
        if not isinstance(incoming_name, str) or not incoming_name.strip():
            raise ValueError("Name must be a non-empty string.")

        # Викликає Field.__init__(), який записує ім'я в self.value.
        super().__init__(incoming_name)


class Phone(Field):
    # Поле номера телефону. Рядок зберігає початковий нуль номера.
    def __init__(self, incoming_number):
        # Перевіряє, що номер є рядком із десяти цифр від 0 до 9.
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
    # Поле дати народження. Зберігає дату як об'єкт datetime.
    def __init__(self, birthday_text):
        # Перевіряє формат DD.MM.YYYY і перетворює рядок на дату.
        error_message = "Invalid date format. Use DD.MM.YYYY"

        if not isinstance(birthday_text, str):
            raise ValueError(error_message)

        if re.fullmatch(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}", birthday_text) is None:
            raise ValueError(error_message)

        # strptime() перевіряє, чи існує така дата в календарі.
        try:
            parsed_birthday = datetime.strptime(birthday_text, "%d.%m.%Y")
        except ValueError:
            raise ValueError(error_message) from None

        super().__init__(parsed_birthday)

    def __str__(self):
        # Формує рядок DD.MM.YYYY, доповнюючи короткі числа нулями.
        day = self.value.day
        month = self.value.month
        year = self.value.year
        return f"{day:02d}.{month:02d}.{year:04d}"


class Record:
    # Один контакт із власним іменем, списком телефонів і датою народження.
    def __init__(self, incoming_name):
        # Створює контакт без телефонів і з незаповненою датою народження.
        self.name = Name(incoming_name)
        self.phones = []
        self.birthday = None

    def add_phone(self, incoming_number):
        # Створює об'єкт Phone і додає його до списку після перевірки номера.
        new_phone = Phone(incoming_number)
        self.phones.append(new_phone)

    def find_phone(self, number_to_find):
        # Повертає перший об'єкт Phone із потрібним номером або None.
        for saved_phone in self.phones:
            if saved_phone.value == number_to_find:
                return saved_phone

        return None

    def remove_phone(self, number_to_remove):
        # Знаходить номер і видаляє його зі списку телефонів контакту.
        found_phone = self.find_phone(number_to_remove)

        if found_phone is None:
            raise ValueError("Phone not found")

        self.phones.remove(found_phone)

    def edit_phone(self, old_number, new_number):
        # Замінює старий номер на новий у тій самій позиції списку.
        old_phone = self.find_phone(old_number)

        if old_phone is None:
            raise ValueError("Phone not found")

        # Якщо новий номер некоректний, виняток виникне до заміни старого.
        new_phone = Phone(new_number)
        phone_index = self.phones.index(old_phone)
        self.phones[phone_index] = new_phone

    def add_birthday(self, birthday_text):
        # Перевіряє дату та записує її в єдине поле дня народження.
        new_birthday = Birthday(birthday_text)
        self.birthday = new_birthday

    def format_phones(self):
        # Повертає всі номери одним рядком через крапку з комою.
        if not self.phones:
            return "Not set"

        phone_numbers = []

        for saved_phone in self.phones:
            phone_numbers.append(saved_phone.value)

        return "; ".join(phone_numbers)

    def __str__(self):
        # Готує рядок із даними контакту для команди all.
        phones_text = self.format_phones()
        birthday_text = "Not set"

        if self.birthday is not None:
            birthday_text = str(self.birthday)

        return (
            f"Contact name: {self.name.value}, phones: {phones_text}, "
            f"birthday: {birthday_text}"
        )


class AddressBook(UserDict):
    # Колекція контактів на основі словника. Ключем є ім'я, значенням є Record.
    def add_record(self, incoming_record):
        # Записує контакт у внутрішній словник під його іменем.
        self.data[incoming_record.name.value] = incoming_record

    def find(self, name_to_find):
        # Повертає контакт за точним іменем або None.
        return self.data.get(name_to_find)

    def delete(self, name_to_delete):
        # Видаляє контакт за іменем, якщо такий ключ існує.
        self.data.pop(name_to_delete, None)

    @staticmethod
    def birthday_in_year(birth_date, target_year):
        # Обчислює дату дня народження у вказаному році.
        try:
            return birth_date.replace(year=target_year)
        except ValueError:
            # У невисокосний рік переносимо 29 лютого на 1 березня.
            return birth_date.replace(year=target_year, month=3, day=1)

    def get_upcoming_birthdays(self):
        # Збирає дні народження на найближчі сім днів, включно із сьогоднішнім.
        today = datetime.today().date()
        upcoming_birthdays = []

        for contact_record in self.data.values():
            if contact_record.birthday is None:
                continue

            birth_date = contact_record.birthday.value.date()
            next_birthday = self.birthday_in_year(birth_date, today.year)

            # Якщо дата вже минула цього року, перевіряємо наступний рік.
            if next_birthday < today:
                next_birthday = self.birthday_in_year(birth_date, today.year + 1)

            days_until_birthday = (next_birthday - today).days

            if 0 <= days_until_birthday < 7:
                congratulation_date = next_birthday
                weekday = congratulation_date.weekday()

                # Для суботи й неділі переносимо привітання на понеділок.
                if weekday == 5:
                    congratulation_date = congratulation_date + timedelta(days=2)
                elif weekday == 6:
                    congratulation_date = congratulation_date + timedelta(days=1)

                upcoming_birthdays.append({
                    "name": contact_record.name.value,
                    "congratulation_date": congratulation_date.strftime("%Y.%m.%d"),
                })

        # Формат YYYY.MM.DD дозволяє впорядкувати дати як звичайні рядки.
        upcoming_birthdays.sort(key=lambda entry: entry["congratulation_date"])
        return upcoming_birthdays


def input_error(func):
    # Декоратор обгортає функцію команди та повертає повідомлення про помилки вводу.
    def inner(*call_args, **call_kwargs):
        # Передає викликаній функції всі отримані аргументи.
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
    # Переводить введення в нижній регістр і відділяє команду від її аргументів.
    parts = user_input.lower().split()

    if not parts:
        return "", []

    command = parts[0]
    args = parts[1:]

    return command, args


@input_error
def add_contact(args, book):
    # Команда add створює контакт або додає ще один номер до наявного.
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
    # Команда change замінює старий номер указаного контакту на новий.
    if len(args) != 3:
        raise ValueError("Give me name, old phone and new phone please")

    contact_name, old_number, new_number = args
    contact_record = book[contact_name]
    contact_record.edit_phone(old_number, new_number)

    return "Contact changed"


@input_error
def show_phone(args, book):
    # Команда phone повертає всі номери одного контакту.
    if len(args) != 1:
        raise ValueError("Enter exactly one contact name")

    contact_name = args[0]
    contact_record = book[contact_name]

    return contact_record.format_phones()


@input_error
def show_all(book):
    # Команда all повертає дані всіх контактів, по одному на рядок.
    if not book:
        return "No contacts found"

    lines = []

    for contact_record in book.data.values():
        lines.append(str(contact_record))

    return "\n".join(lines)


@input_error
def add_birthday(args, book):
    # Команда add-birthday передає введену дату знайденому контакту.
    if len(args) != 2:
        raise ValueError("Give me name and birthday in DD.MM.YYYY format")

    contact_name, birthday_text = args
    contact_record = book[contact_name]
    contact_record.add_birthday(birthday_text)

    return "Birthday added"


@input_error
def show_birthday(args, book):
    # Команда show-birthday повертає дату народження або повідомлення про її відсутність.
    if len(args) != 1:
        raise ValueError("Enter exactly one contact name")

    contact_name = args[0]
    contact_record = book[contact_name]

    if contact_record.birthday is None:
        return "Birthday not found"

    return str(contact_record.birthday)


@input_error
def birthdays(args, book):
    # Команда birthdays формує список імен і дат привітання.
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


def save_data(book, filename=DATA_FILE):
    # Серіалізує всю адресну книгу разом із контактами у файл на диску.
    data_path = Path(filename)

    # Замінюємо попередній файл лише після успішного запису.
    with TemporaryDirectory(dir=data_path.parent) as temporary_directory:
        temporary_path = Path(temporary_directory) / data_path.name

        # Режим wb відкриває файл для запису байтів, які формує pickle.dump().
        with temporary_path.open("wb") as data_file:
            pickle.dump(book, data_file, protocol=pickle.HIGHEST_PROTOCOL)

        temporary_path.replace(data_path)


def load_data(filename=DATA_FILE):
    # Десеріалізує книгу з файлу або створює порожню, якщо файлу ще немає.
    try:
        # Режим rb відкриває файл для читання байтів, з яких pickle.load() відновлює книгу.
        with open(filename, "rb") as data_file:
            return pickle.load(data_file)
    except FileNotFoundError:
        return AddressBook()


def main():
    # Завантажує книгу, обробляє команди користувача та зберігає книгу під час виходу.
    book = load_data()

    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter command: ")
        command, args = parse_input(user_input)

        # Ці команди приймаються лише без додаткових аргументів.
        if args and command in ("close", "exit", "hello", "all"):
            print(f"Use {command} without arguments.")
        elif command in ("close", "exit"):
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

    # Після close або exit цикл завершується і програма записує поточний стан книги.
    save_data(book)
    print("Good bye!")


# Запускає main() лише тоді, коли main.py виконують як скрипт.
if __name__ == "__main__":
    main()
