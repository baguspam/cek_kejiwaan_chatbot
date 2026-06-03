from datetime import date


def calculate_age(birth_date: date | None, today: date | None = None) -> int | None:
    if not birth_date:
        return None

    today = today or date.today()
    age = today.year - birth_date.year
    before_birthday = (today.month, today.day) < (birth_date.month, birth_date.day)
    return age - 1 if before_birthday else age
