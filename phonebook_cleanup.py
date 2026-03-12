from pprint import pprint
import csv
import re

# Читаем адресную книгу
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)


# ── 1. Разбиваем ФИО на три отдельных поля ──────────────────────────────────
def split_fio(contact):
    """
    Поля 0-2 могут содержать данные в любом из вариантов:
      • "Иванов Иван Иванович", "", ""   — всё в одном поле
      • "Иванов", "Иван Иванович", ""    — фамилия отдельно, ИО вместе
      • "Иванов", "Иван", "Иванович"     — уже правильно
    Склеиваем первые три поля, затем снова разбиваем по пробелу.
    """
    fio_parts = " ".join(contact[:3]).split()
    fio_parts += [""] * (3 - len(fio_parts))
    return fio_parts[:3] + contact[3:]


contacts_list = [split_fio(c) for c in contacts_list]


# ── 2. Приводим телефоны к формату +7(999)999-99-99 [доб.XXXX] ──────────────
def normalize_phone(phone: str) -> str:
    if not phone:
        return phone

    # Ищем добавочный номер (доб / ext / #)
    ext_match = re.search(r"(?:доб\.?|ext\.?|#)\s*(\d+)", phone, re.IGNORECASE)
    ext = f" доб.{ext_match.group(1)}" if ext_match else ""

    # Оставляем только цифры основного номера
    digits = re.sub(r"\D", "", phone[:ext_match.start()] if ext_match else phone)

    # Первая цифра: 7 или 8 → заменяем на 7; если 9 — добавляем 7 впереди
    if digits.startswith("8") or digits.startswith("7"):
        digits = "7" + digits[1:]
    else:
        digits = "7" + digits

    formatted = f"+{digits[0]}({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}{ext}"
    return formatted


# Телефон — шестой столбец (индекс 5)
contacts_list = [c[:5] + [normalize_phone(c[5])] + c[6:] for c in contacts_list]


# ── 3. Объединяем дубли по Фамилии + Имени ──────────────────────────────────
def merge_contacts(contacts: list) -> list:
    seen: dict = {}
    result: list = []

    for contact in contacts:
        lastname, firstname = contact[0].strip(), contact[1].strip()
        key = (lastname.lower(), firstname.lower())

        if key in seen:
            existing = result[seen[key]]
            merged = [
                existing[i] if existing[i].strip() else contact[i]
                for i in range(len(existing))
            ]
            result[seen[key]] = merged
        else:
            seen[key] = len(result)
            result.append(contact[:])

    return result


contacts_list = merge_contacts(contacts_list)

pprint(contacts_list)

# ── Сохраняем результат ──────────────────────────────────────────────────────
with open("phonebook.csv", "w", encoding="utf-8", newline="") as f:
    datawriter = csv.writer(f, delimiter=",")
    datawriter.writerows(contacts_list)

print("\nГотово! Результат сохранён в phonebook.csv")
