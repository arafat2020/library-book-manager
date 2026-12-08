from database import Database
from models import Member

def add_member(fields):
    member = Member(**fields)
    db = Database()
    with db.begin():
        db.add(member)
        db.flush()
        result = member.to_dict()
    return result