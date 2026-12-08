from database import Database
from models import Member

def get_members():
    db = Database()
    with db.begin():
        members = db.query(Member).all()
        result = [member.to_dict() for member in members]
    return result