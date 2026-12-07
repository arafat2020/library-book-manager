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


def parse_positive_int(raw_value, name, default, max_value=None):
    """Parse an optional query parameter into a positive integer within bounds."""
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = int(raw_value.strip())
    except ValueError:
        abort(400, f"{name} must be a positive integer")
    if value < 1 or (max_value is not None and value > max_value):
        if max_value is not None:
            abort(400, f"{name} must be an integer between 1 and {max_value}")
        abort(400, f"{name} must be a positive integer")
    return value


def parse_choice(raw_value, name, allowed, default):
    """Parse an optional query parameter against a fixed set of lowercase choices."""
    if raw_value is None or not raw_value.strip():
        return default
    value = raw_value.strip().lower()
    if value not in allowed:
        options = ", ".join(sorted(allowed))
        abort(400, f"{name} must be one of: {options}")
    return value


def _valid_password(data, min_length=1):
    password = data.get("password")
    if not isinstance(password, str) or len(password) < min_length:
        if min_length > 1:
            abort(400, f"Password must be at least {min_length} characters")
        abort(400, "Password is required")
    try:
        password.encode("utf-8")
    except UnicodeEncodeError:
        abort(400, "Password contains invalid Unicode")
    return password


def register_fields():
    """Validate and normalize registration request JSON."""
    data = json_object()
    username = required_text(data, "username")
    if len(username) < 3 or len(username) > 40 or any(ch.isspace() for ch in username):
        abort(400, "Username must be 3 to 40 characters without spaces")
    password = _valid_password(data, min_length=6)
    display_name = data.get("display_name", "")
    if not isinstance(display_name, str):
        abort(400, "Display name must be text")
    display_name = required_text(data, "display_name") if display_name.strip() else username
    return {
        "username": username.lower(),
        "password": password,
        "display_name": display_name,
    }


def login_fields():
    """Validate and normalize login request JSON."""
    data = json_object()
    username = required_text(data, "username").lower()
    password = _valid_password(data, min_length=1)
    return {"username": username, "password": password}
