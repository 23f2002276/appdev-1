from config.db import get_db, query


def get(exam_id, rubric_id):
    return query(
        "SELECT * FROM rubrics WHERE id=? AND exam_id=?", (rubric_id, exam_id), one=True
    )


def other_weight(exam_id, rubric_id):
    return query(
        "SELECT COALESCE(SUM(weight),0) AS total FROM rubrics WHERE exam_id=? AND id!=?",
        (exam_id, rubric_id or 0),
        one=True,
    )["total"]


def save(exam_id, values, rubric_id=None):
    if rubric_id:
        get_db().execute(
            "UPDATE rubrics SET name=?,max_marks=?,weight=?,description=? WHERE id=?",
            (*values, rubric_id),
        )
    else:
        get_db().execute(
            "INSERT INTO rubrics(name,max_marks,weight,description,exam_id) VALUES(?,?,?,?,?)",
            (*values, exam_id),
        )


def delete(exam_id, rubric_id):
    get_db().execute(
        "DELETE FROM rubrics WHERE id=? AND exam_id=?", (rubric_id, exam_id)
    )
