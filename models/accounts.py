from config.db import get_db, query


def by_id(user_id):
    return query("SELECT * FROM users WHERE id=?", (user_id,), one=True)


def by_email(email):
    return query("SELECT * FROM users WHERE email=?", (email,), one=True)


def examiners(active_only=False):
    sql = "SELECT * FROM users WHERE role='examiner'"
    if active_only:
        sql += " AND status='active'"
    return query(sql + " ORDER BY name")


def create(role, name, email, password_hash, phone, department, status, created_at):
    return (
        get_db()
        .execute(
            """INSERT INTO users(role,name,email,password_hash,phone,department,status,created_at)
                              VALUES(?,?,?,?,?,?,?,?)""",
            (role, name, email, password_hash, phone, department, status, created_at),
        )
        .lastrowid
    )


def update(user_id, name, email, phone, department):
    get_db().execute(
        "UPDATE users SET name=?,email=?,phone=?,department=? WHERE id=?",
        (name, email, phone, department, user_id),
    )


def update_password(user_id, password_hash):
    get_db().execute(
        "UPDATE users SET password_hash=? WHERE id=?", (password_hash, user_id)
    )
