"""Populate isolated demo accounts: 2 users x 6 courses x 8-12 tasks.
Does not delete existing data. Run from project root: python seed_demo.py
"""
from datetime import date, timedelta
import random
rng = random.Random(2412198)
from werkzeug.security import generate_password_hash
from backend.database import init_db,get_connection

init_db()
con=get_connection()
try:
    for person in ('demo_alice','demo_bob'):
        con.execute('INSERT OR IGNORE INTO users(username,password_hash,role) VALUES(?,?,?)',
                    (person,generate_password_hash('Demo@12345'),'student'))
        uid=con.execute('SELECT id FROM users WHERE username=?',(person,)).fetchone()['id']
        courses=[('Operating Systems','OS101'),('Database Systems','DB201'),('Software Engineering','SE301'),
                 ('Compiler Construction','CC401'),('Computer Networks','CN501'),('Entrepreneurship','ENT601')]
        for cname,code in courses:
            con.execute('INSERT OR IGNORE INTO courses(user_id,course_name,course_code) VALUES(?,?,?)',(uid,cname,code))
            cid=con.execute('SELECT id FROM courses WHERE user_id=? AND course_code=?',(uid,code)).fetchone()['id']
            count=con.execute('SELECT COUNT(*) AS n FROM tasks WHERE user_id=? AND course_id=?',(uid,cid)).fetchone()['n']
            if count==0:
                for n in range(1,rng.randint(8,12)+1):
                    due=(date.today()+timedelta(days=rng.randint(3,25))).isoformat()
                    con.execute('''INSERT INTO tasks(user_id,course_id,title,task_type,due_date,importance,
                                         estimated_hours,completed_hours,status) VALUES(?,?,?,?,?,?,?,?,?)''',
                                (uid,cid,f'{cname} Task {n}',('Assignment','Quiz','Project')[n%3],
                                 due,rng.randint(1,5),float(rng.randint(1,5)),0,'pending'))
        for n in range(30):
            day=(date.today()+timedelta(days=n)).isoformat()
            con.execute('''INSERT INTO availability(user_id,study_date,available_hours) VALUES(?,?,?)
                          ON CONFLICT(user_id,study_date) DO NOTHING''',(uid,day,4.0 if n%7 not in (5,6) else 2.0))
    con.commit()
    print('Demo ready: demo_alice / Demo@12345 and demo_bob / Demo@12345 (6 courses, 8-12 tasks per course each).')
finally:
    con.close()
