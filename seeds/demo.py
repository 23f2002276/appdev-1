from datetime import timedelta

import click
from werkzeug.security import generate_password_hash

from config.db import get_db, query
from config.utils import now, now_string


def seed_demo():
    if query("SELECT id FROM courses WHERE code='EMP101'", one=True):
        click.echo("Demo data already exists; no records were changed.")
        return
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        users = {}
        for role, name, email, password, status in [
            (
                "examiner",
                "Dr. Ananya Rao",
                "examiner@emp.local",
                "Examiner@12345",
                "active",
            ),
            (
                "examiner",
                "Dr. Rohan Sen",
                "examiner2@emp.local",
                "Examiner@12345",
                "active",
            ),
            (
                "examiner",
                "Dr. Meera Das",
                "pending@emp.local",
                "Examiner@12345",
                "pending",
            ),
            ("student", "Aarav Sharma", "student@emp.local", "Student@12345", "active"),
            ("student", "Isha Patel", "student2@emp.local", "Student@12345", "active"),
        ]:
            existing = query("SELECT id FROM users WHERE email=?", (email,), one=True)
            users[email] = (
                existing["id"]
                if existing
                else db.execute(
                    """INSERT INTO users(role,name,email,password_hash,department,status,created_at)
                   VALUES(?,?,?,?,'Computer Science',?,?)""",
                    (
                        role,
                        name,
                        email,
                        generate_password_hash(password),
                        status,
                        now_string(),
                    ),
                ).lastrowid
            )
        course_id = db.execute(
            "INSERT INTO courses(code,name,description) VALUES('EMP101','Computer science laboratory','Demonstration course for examination workflows.')"
        ).lastrowid
        base = now().replace(hour=10, minute=0, second=0, microsecond=0)

        def stamp(days, hours=0):
            return (base + timedelta(days=days, hours=hours)).isoformat(
                timespec="seconds"
            )

        examiner = users["examiner@emp.local"]
        student = users["student@emp.local"]
        for name, state, dates, slot_days, booking_status in [
            ("Database systems practical", "booking_open", [-5, -3, -2, 2], 4, None),
            ("Project demonstration", "slot_creation", [-1, 1, 2, 3], 5, None),
            (
                "Programming fundamentals viva",
                "completed",
                [-15, -13, -12, -10],
                -8,
                "completed",
            ),
            ("Data structures assessment", "closed", [-10, -8, -7, -5], -2, "booked"),
        ]:
            exam_id = db.execute(
                """INSERT INTO examinations(course_id,name,exam_type,duration,max_marks,slot_start,slot_end,booking_start,booking_end,status,description)
                                    VALUES(?,?,?,30,100,?,?,?,?,?,?)""",
                (
                    course_id,
                    name,
                    "Project Demo" if state == "slot_creation" else "Practical",
                    *[stamp(d) for d in dates],
                    state,
                    "Bring your student ID and arrive ten minutes early.",
                ),
            ).lastrowid
            db.executemany(
                "INSERT INTO assignments(exam_id,examiner_id) VALUES(?,?)",
                [(exam_id, examiner), (exam_id, users["examiner2@emp.local"])],
            )
            rubrics = []
            for title, max_marks, weight in [
                ("Concepts and understanding", 20, 40),
                ("Implementation", 30, 60),
            ]:
                rubrics.append(
                    db.execute(
                        "INSERT INTO rubrics(exam_id,name,max_marks,weight,description) VALUES(?,?,?,?,?)",
                        (
                            exam_id,
                            title,
                            max_marks,
                            weight,
                            "Explain your approach and demonstrate your work.",
                        ),
                    ).lastrowid
                )
            slot_id = None
            if state != "slot_creation":
                for hour in (0, 1):
                    start = base + timedelta(days=slot_days, hours=hour)
                    sid = db.execute(
                        "INSERT INTO slots(exam_id,examiner_id,start_at,end_at,capacity,location) VALUES(?,?,?,?,3,?)",
                        (
                            exam_id,
                            examiner,
                            start.isoformat(timespec="seconds"),
                            (start + timedelta(minutes=30)).isoformat(
                                timespec="seconds"
                            ),
                            "Lab 204",
                        ),
                    ).lastrowid
                    slot_id = slot_id or sid
            if booking_status:
                bid = db.execute(
                    "INSERT INTO bookings(student_id,exam_id,slot_id,booked_at,status) VALUES(?,?,?,?,?)",
                    (student, exam_id, slot_id, stamp(dates[2]), booking_status),
                ).lastrowid
                db.execute(
                    "INSERT INTO booking_events(booking_id,actor_id,action,new_slot_id,created_at) VALUES(?,?,'booked',?,?)",
                    (bid, student, slot_id, stamp(dates[2])),
                )
                if booking_status == "completed":
                    eid = db.execute(
                        "INSERT INTO evaluations(booking_id,examiner_id,total,remarks,submitted_at) VALUES(?,?,84,'Clear explanation and a working implementation. Add more edge case tests next time.',?)",
                        (bid, examiner, stamp(slot_days, 1)),
                    ).lastrowid
                    db.executemany(
                        "INSERT INTO scores(evaluation_id,rubric_id,marks) VALUES(?,?,?)",
                        [(eid, rubrics[0], 18), (eid, rubrics[1], 24)],
                    )
                    db.execute(
                        "UPDATE examinations SET results_published=1 WHERE id=?",
                        (exam_id,),
                    )
                    db.execute(
                        "INSERT INTO booking_events(booking_id,actor_id,action,old_slot_id,new_slot_id,created_at) VALUES(?,?,'evaluation submitted',?,?,?)",
                        (bid, examiner, slot_id, slot_id, stamp(slot_days, 1)),
                    )
        db.commit()
    except Exception:
        db.rollback()
        raise
