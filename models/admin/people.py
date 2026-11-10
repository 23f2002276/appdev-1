from config.db import get_db, query


def search(term, role):
    sql = "SELECT * FROM users WHERE role!='admin' AND (name LIKE ? OR email LIKE ? OR CAST(id AS TEXT)=?)"
    args = [f"%{term}%", f"%{term}%", term]
    if role in ("student", "examiner"):
        sql += " AND role=?"
        args.append(role)
    return query(sql + " ORDER BY created_at DESC", args)


def set_status(user_id, status):
    get_db().execute("UPDATE users SET status=? WHERE id=?", (status, user_id))
