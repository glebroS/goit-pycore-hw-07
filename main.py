from collections import UserDict
from datetime import datetime, timedelta


def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Помилка: {str(e)}"
        except KeyError:
            return "Помилка: Контакт не знайдено."
        except IndexError:
            return "Помилка: Недостатньо аргументів."
        except Exception as e:
            return f"Помилка: {str(e)}"
    return wrapper


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        value = str(value)
        if not value.isdigit() or len(value) != 10:
            raise ValueError(f"Номер телефону повинен мати 10 цифр. Отримано: {value}")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            birthday_obj = datetime.strptime(value, "%d.%m.%Y")
            if birthday_obj > datetime.now():
                raise ValueError("Дата народження не може бути в майбутньому")
            self.value = birthday_obj.strftime("%d.%m.%Y")
        except ValueError:
            raise ValueError("Невірний формат дати. Використовуйте DD.MM.YYYY")

    def __str__(self):
        return self.value


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        self.phones = [p for p in self.phones if p.value != phone]

    def edit_phone(self, old_phone, new_phone):
        found = False
        for i, phone in enumerate(self.phones):
            if phone.value == old_phone:
                self.phones[i] = Phone(new_phone)
                found = True
                break
        if not found:
            raise ValueError(f"Телефон {old_phone} не знайдено")

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones_list = [p.value for p in self.phones]
        phones_str = "; ".join(phones_list) if phones_list else "немає телефонів"
        result = f"Ім'я: {self.name.value}, телефони: {phones_str}"
        if self.birthday:
            result += f", день народження: {self.birthday}"
        return result


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]
            return f"Контакт {name} видалено"
        else:
            raise ValueError(f"Контакт {name} не знайдено")

    def get_all_contacts(self):
        return list(self.data.values())

    def get_upcoming_birthdays(self):
        upcoming = []
        today = datetime.now()
        
        for i in range(7):
            check_date = today + timedelta(days=i)
            
            for record in self.data.values():
                if record.birthday:
                    birthday_date = datetime.strptime(record.birthday.value, "%d.%m.%Y")
                    
                    if (birthday_date.day == check_date.day and 
                        birthday_date.month == check_date.month):
                        upcoming.append({
                            "name": record.name.value,
                            "birthday": record.birthday.value,
                            "congratulation_date": check_date.strftime("%d.%m.%Y")
                        })
        
        return upcoming


def parse_input(user_input):
    parts = user_input.strip().split()
    if not parts:
        return None, []
    command = parts[0].lower()
    args = parts[1:]
    return command, args


@input_error
def add_contact(args, book):
    if len(args) < 1:
        raise ValueError("Укажіть ім'я контакту та телефон. Приклад: add Іван 1234567890")
    
    name = args[0]
    phone = args[1] if len(args) > 1 else None
    
    record = book.find(name)
    message = "Контакт оновлено."
    
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Контакт додано."
    
    if phone:
        record.add_phone(phone)
    
    return message


@input_error
def change_phone(args, book):
    if len(args) < 3:
        raise ValueError("Укажіть ім'я, старий та новий телефон. Приклад: change Іван 1234567890 0987654321")
    
    name, old_phone, new_phone = args[0], args[1], args[2]
    record = book.find(name)
    
    if record is None:
        raise KeyError
    
    record.edit_phone(old_phone, new_phone)
    return f"Телефон змінено для контакту {name}."


@input_error
def show_phone(args, book):
    if len(args) < 1:
        raise ValueError("Укажіть ім'я контакту. Приклад: phone Іван")
    
    name = args[0]
    record = book.find(name)
    
    if record is None:
        raise KeyError
    
    phones = "; ".join([p.value for p in record.phones]) if record.phones else "немає телефонів"
    return f"Контакт {name}: {phones}"


@input_error
def show_all(book):
    if not book.data:
        return "Адресна книга пуста"
    
    result = "Всі контакти:\n"
    for contact in book.get_all_contacts():
        result += f"{contact}\n"
    return result.strip()


@input_error
def add_birthday(args, book):
    if len(args) < 2:
        raise ValueError("Укажіть ім'я та дату народження. Приклад: add-birthday Іван 15.03.1990")
    
    name, birthday = args[0], args[1]
    record = book.find(name)
    
    if record is None:
        raise KeyError
    
    record.add_birthday(birthday)
    return f"День народження додано для контакту {name}."


@input_error
def show_birthday(args, book):
    if len(args) < 1:
        raise ValueError("Укажіть ім'я контакту. Приклад: show-birthday Іван")
    
    name = args[0]
    record = book.find(name)
    
    if record is None:
        raise KeyError
    
    if record.birthday:
        return f"День народження {name}: {record.birthday}"
    else:
        return f"День народження для контакту {name} не встановлено"


@input_error
def show_birthdays(book):
    upcoming = book.get_upcoming_birthdays()
    
    if not upcoming:
        return "Немає днів народження на наступному тижні"
    
    result = "Дні народження на наступному тижні:\n"
    for person in upcoming:
        result += f"{person['name']}: {person['congratulation_date']}\n"
    return result.strip()


def show_help():
    help_text = """
╔════════════════════════════════════════════════════════════════════════╗
║           АДРЕСНА КНИГА З ДНЯМИ НАРОДЖЕННЯ - СПИСОК КОМАНД             ║
║                                                                        ║
║  УПРАВЛІННЯ КОНТАКТАМИ:                                                ║
║   ──────────────────────────────────────────────────────────────────   ║
║                                                                        ║
║  add <ім'я> <телефон>                                                  ║
║    └─ Додати новий контакт або телефон до існуючого                    ║
║    Приклад: add Іван 1234567890                                        ║
║                                                                        ║
║  change <ім'я> <старий телефон> <новий телефон>                        ║
║    └─ Змінити телефон контакту                                         ║
║    Приклад: change Іван 1234567890 0987654321                          ║
║                                                                        ║
║  phone <ім'я>                                                          ║
║    └─ Показати телефони контакту                                       ║
║    Приклад: phone Іван                                                 ║
║                                                                        ║
║  all                                                                   ║
║    └─ Показати всі контакти                                            ║
║                                                                        ║
║  УПРАВЛІННЯ ДНЯМИ НАРОДЖЕННЯ:                                          ║
║   ──────────────────────────────────────────────────────────────────   ║
║                                                                        ║
║  add-birthday <ім'я> <дата>                                            ║
║    └─ Додати день народження (формат DD.MM.YYYY)                       ║
║    Приклад: add-birthday Іван 15.03.1990                               ║
║                                                                        ║
║  show-birthday <ім'я>                                                  ║
║    └─ Показати день народження контакту                                ║
║    Приклад: show-birthday Іван                                         ║
║                                                                        ║
║  birthdays                                                             ║
║    └─ Показати дні народження на наступному тижні                      ║
║                                                                        ║
║  ІНШІ КОМАНДИ:                                                         ║
║   ──────────────────────────────────────────────────────────────────   ║
║                                                                        ║
║  hello                                                                 ║
║    └─ Отримати вітання від бота                                        ║
║                                                                        ║
║  help                                                                  ║
║    └─ Показати цю допомогу                                             ║
║                                                                        ║
║  close, exit                                                           ║
║    └─ Вийти з програми                                                 ║
║                                                                        ║
║  ВАЖЛИВО:                                                              ║
║  - Телефон повинен мати рівно 10 цифр                                  ║
║  - Дата народження у форматі DD.MM.YYYY                                ║
║  - Дата народження не може бути в майбутньому                          ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝
    """
    return help_text


def main():
    book = AddressBook()
    
    print("\n" + "="*70)
    print("  Ласкаво просимо в АДРЕСНУ КНИГУ З ДНЯМИ НАРОДЖЕННЯ!")
    print("="*70)
    print("\nВведіть 'help' для списку команд\n")
    
    while True:
        try:
            user_input = input("Введіть команду >>> ").strip()
            
            if not user_input:
                continue
            
            command, args = parse_input(user_input)
            
            if command in ["close", "exit"]:
                print("\nДо побачення!")
                break
            
            elif command == "hello":
                print("Як я можу вам допомогти?")
            
            elif command == "help":
                print(show_help())
            
            elif command == "add":
                print(add_contact(args, book))
            
            elif command == "change":
                print(change_phone(args, book))
            
            elif command == "phone":
                print(show_phone(args, book))
            
            elif command == "all":
                print(show_all(book))
            
            elif command == "add-birthday":
                print(add_birthday(args, book))
            
            elif command == "show-birthday":
                print(show_birthday(args, book))
            
            elif command == "birthdays":
                print(show_birthdays(book))
            
            else:
                print("Невідома команда.")
        
        except KeyboardInterrupt:
            print("\n\nДо побачення!")
            break
        except Exception as e:
            print(f"Помилка: {str(e)}")


if __name__ == "__main__":
    main()