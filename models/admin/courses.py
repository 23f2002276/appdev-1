from config.db import get_db, query


def get(course_id):
    return query("SELECT * FROM courses WHERE id=?", (course_id,), one=True)


def search(term):
    return query(
        "SELECT * FROM courses WHERE name LIKE ? OR code LIKE ? OR CAST(id AS TEXT)=? ORDER BY id DESC",
        (f"%{term}%", f"%{term}%", term),
    )


def list_editable():
    return query("SELECT * FROM courses WHERE status!='archived' ORDER BY code")


def create(code, name, description):
    get_db().execute(
        "INSERT INTO courses(code,name,description) VALUES(?,?,?)",
        (code, name, description),
    )


def update(course_id, code, name, description, status):
    get_db().execute(
        "UPDATE courses SET code=?,name=?,description=?,status=? WHERE id=?",
        (code, name, description, status, course_id),
    )


def has_examinations(course_id):
    return query(
        "SELECT id FROM examinations WHERE course_id=? AND status!='archived'",
        (course_id,),
        one=True,
    )


def archive(course_id):
    get_db().execute("UPDATE courses SET status='archived' WHERE id=?", (course_id,))
