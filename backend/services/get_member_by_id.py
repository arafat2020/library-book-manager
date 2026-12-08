from database import Database
from models import Member

def get_member(member_id):
    db = Database()
    with db.begin():
        member = db.get(Member, member_id)
        if not member:
            return None
        result = member.to_dict()
    return result