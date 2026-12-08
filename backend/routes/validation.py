from datetime import date

from flask import abort, request


def json_object():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, "Send a JSON object")
    return data


def required_text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        abort(400, f"{field.replace('_', ' ').capitalize()} is required")
    value = value.strip()
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        abort(400, f"{field.replace('_', ' ').capitalize()} contains invalid Unicode")
    return value


def book_fields():
    data = json_object()
    title = required_text(data, "title")
    author = required_text(data, "author")
    category = data.get("category", "")
    if not isinstance(category, str):
        abort(400, "Category must be text")
    if category.strip():
        category = required_text(data, "category")
    else:
        category = ""
    year = data.get("published_year")
    current_year = date.today().year
    if type(year) is not int or not 1900 <= year <= current_year:
        abort(400, f"Published year must be an integer between 1900 and {current_year}")
    return {
        "title": title,
        "author": author,
        "category": category,
        "published_year": year,
    }

def member_fields():
    data = json_object()
    name = required_text(data, "name")
    phone = required_text(data, "phone")
    return {
        "name": name,
        "phone": phone,
    }
