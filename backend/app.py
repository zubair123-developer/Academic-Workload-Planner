"""Flask REST API. Run: python backend/app.py (from project root)."""
import math
import sqlite3
import sys
from datetime import date
from pathlib import Path

from flask import Flask, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.auth import issue_token, jwt_secret, login_required
from backend.database import get_connection, init_db
from backend.planner import analytics, build_schedule, detect_cycle, priority_score


def create_app(test_config=None):
    app = Flask(__name__)
    if test_config:
        app.config.update(test_config)
    init_db()

    def error(message, status=400):
        return jsonify(error=message), status

    def body():
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else None

    def text(value, field, limit=120):
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
            raise ValueError(f'{field} must be nonempty text (max {limit} characters)')
        return value.strip()

    def integer(value, field, low=1, high=999999999):
        if isinstance(value, bool) or value is None or str(value).strip() != str(int(value)):
            raise ValueError(f'{field} must be an integer')
        n = int(value)
        if not low <= n <= high:
            raise ValueError(f'{field} must be between {low} and {high}')
        return n

    def number(value, field, low=0, high=24, strict=False):
        if isinstance(value, bool):
            raise ValueError(f'{field} must be a number')
        n = float(value)
        if not math.isfinite(n) or n < low or n > high or (strict and n <= low):
            raise ValueError(f'{field} is outside the allowed range')
        return n

    def iso_day(value):
        if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
            raise ValueError('Date must be YYYY-MM-DD')
        return value

    def course_row(con, cid):
        return con.execute('SELECT * FROM courses WHERE id=? AND user_id=?', (cid, g.user_id)).fetchone()

    def task_row(con, tid):
        return con.execute('SELECT * FROM tasks WHERE id=? AND user_id=?', (tid, g.user_id)).fetchone()

    def all_tasks(con):
        return [dict(x) for x in con.execute('''SELECT t.*,c.course_name,c.course_code
                     FROM tasks t JOIN courses c ON t.course_id=c.id AND t.user_id=c.user_id
                     WHERE t.user_id=? ORDER BY t.due_date,t.id''', (g.user_id,))]

    @app.get('/api/health')
    def health():
        return jsonify(service='Academic Workload Planner API', status='ok')

    @app.post('/api/register')
    def register():
        data = body()
        if data is None:
            return error('Valid JSON required')
        try:
            username = text(data.get('username'), 'username', 40)
            password = data.get('password')
            if not isinstance(password, str) or len(password) < 8 or len(password) > 128:
                raise ValueError('Password must contain 8-128 characters')
        except ValueError as exc:
            return error(str(exc))
        con = get_connection()
        try:
            con.execute('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)',
                        (username,generate_password_hash(password),'student'))
            con.commit()
        except sqlite3.IntegrityError:
            return error('Username already exists',409)
        finally:
            con.close()
        return jsonify(message='User registered successfully',username=username),201

    @app.post('/api/login')
    def login():
        data = body()
        if not data or not isinstance(data.get('username'),str) or not isinstance(data.get('password'),str):
            return error('Username and password required')
        con = get_connection()
        try:
            user = con.execute('SELECT * FROM users WHERE username=?',(data['username'].strip(),)).fetchone()
        finally:
            con.close()
        if user is None or not check_password_hash(user['password_hash'],data['password']):
            return error('Invalid username or password',401)
        return jsonify(message='Login successful',access_token=issue_token(user),token_type='Bearer')

    @app.get('/api/profile')
    @login_required
    def profile():
        return jsonify(id=g.user_id,username=g.username,role='student')

    @app.route('/api/courses',methods=['GET','POST'])
    @login_required
    def courses():
        con = get_connection()
        try:
            if request.method == 'GET':
                return jsonify([dict(r) for r in con.execute('''SELECT id,course_name,course_code FROM courses
                                            WHERE user_id=? ORDER BY course_name''',(g.user_id,))])
            data = body()
            if data is None:
                return error('Valid JSON required')
            try:
                name=text(data.get('course_name'),'course_name')
                code=text(data.get('course_code'),'course_code',30)
            except ValueError as exc:
                return error(str(exc))
            try:
                cur=con.execute('INSERT INTO courses(user_id,course_name,course_code) VALUES(?,?,?)',
                                (g.user_id,name,code))
                con.commit()
                return jsonify(message='Course created successfully',id=cur.lastrowid,course_name=name,course_code=code),201
            except sqlite3.IntegrityError:
                return error('Course code already exists',409)
        finally:
            con.close()

    @app.route('/api/courses/<int:cid>',methods=['PUT','DELETE'])
    @login_required
    def course_detail(cid):
        con=get_connection()
        try:
            if not course_row(con,cid):
                return error('Course not found',404)
            if request.method == 'DELETE':
                con.execute('DELETE FROM courses WHERE id=? AND user_id=?',(cid,g.user_id))
                con.commit()
                return jsonify(message='Course deleted successfully',id=cid)
            data=body()
            if data is None:
                return error('Valid JSON required')
            try:
                name=text(data.get('course_name'),'course_name')
                code=text(data.get('course_code'),'course_code',30)
            except ValueError as exc:
                return error(str(exc))
            try:
                con.execute('UPDATE courses SET course_name=?,course_code=? WHERE id=? AND user_id=?',
                            (name,code,cid,g.user_id))
                con.commit()
                return jsonify(message='Course updated successfully',id=cid,course_name=name,course_code=code)
            except sqlite3.IntegrityError:
                return error('Course code already exists',409)
        finally:
            con.close()

    def valid_task(data, existing=None):
        if data is None:
            raise ValueError('Valid JSON required')
        values = dict(existing) if existing is not None else {}
        values.update(data)
        result={
            'course_id':integer(values.get('course_id'),'course_id'),
            'title':text(values.get('title'),'title'),
            'task_type':text(values.get('task_type','Assignment'),'task_type',30),
            'due_date':iso_day(values.get('due_date')),
            'importance':integer(values.get('importance'),'importance',1,5),
            'estimated_hours':number(values.get('estimated_hours'),'estimated_hours',0,1000,strict=True),
            'completed_hours':number(values.get('completed_hours',0),'completed_hours',0,1000),
            'status':values.get('status','pending')
        }
        if result['status'] not in ('pending','in_progress','completed'):
            raise ValueError('status must be pending, in_progress, or completed')
        if result['completed_hours'] > result['estimated_hours']:
            raise ValueError('completed_hours cannot exceed estimated_hours')
        return result

    @app.route('/api/tasks',methods=['GET','POST'])
    @login_required
    def tasks():
        con=get_connection()
        try:
            if request.method=='GET':
                return jsonify(all_tasks(con))
            try:
                fields=valid_task(body())
            except (ValueError,TypeError,OverflowError) as exc:
                return error(str(exc))
            if not course_row(con,fields['course_id']):
                return error('Course not found',404)
            if fields['status']=='completed':
                fields['completed_hours']=fields['estimated_hours']
            cur=con.execute('''INSERT INTO tasks (user_id,course_id,title,task_type,due_date,importance,
                              estimated_hours,completed_hours,status) VALUES (?,?,?,?,?,?,?,?,?)''',
                            (g.user_id,*fields.values()))
            con.commit()
            return jsonify(message='Task created successfully',task_id=cur.lastrowid),201
        finally:
            con.close()

    @app.route('/api/tasks/<int:tid>',methods=['GET','PUT','DELETE'])
    @login_required
    def task_detail(tid):
        con=get_connection()
        try:
            row=task_row(con,tid)
            if not row:
                return error('Task not found',404)
            if request.method=='GET':
                return jsonify(dict(row))
            if request.method=='DELETE':
                con.execute('DELETE FROM tasks WHERE id=? AND user_id=?',(tid,g.user_id))
                con.commit()
                return jsonify(message='Task deleted successfully',task_id=tid)
            try:
                fields=valid_task(body(),row)
            except (ValueError,TypeError,OverflowError) as exc:
                return error(str(exc))
            if not course_row(con,fields['course_id']):
                return error('Course not found',404)
            if fields['status']!='completed' and row['status']=='completed':
                if con.execute("SELECT 1 FROM dependencies d JOIN tasks t ON t.id=d.task_id WHERE d.depends_on_id=? AND t.status='completed'",(tid,)).fetchone():
                    return error('Reopen completed dependent tasks first',409)
            if fields['status']=='completed':
                blockers=con.execute('''SELECT d.depends_on_id FROM dependencies d
                         JOIN tasks t ON t.id=d.depends_on_id AND t.user_id=?
                         WHERE d.task_id=? AND t.status!='completed' ''',(g.user_id,tid)).fetchall()
                if blockers:
                    return error('Complete prerequisite tasks first',409)
                fields['completed_hours']=fields['estimated_hours']
            con.execute('''UPDATE tasks SET course_id=?,title=?,task_type=?,due_date=?,importance=?,
                           estimated_hours=?,completed_hours=?,status=? WHERE id=? AND user_id=?''',
                        (*fields.values(),tid,g.user_id))
            con.commit()
            return jsonify(message='Task updated successfully',task_id=tid)
        finally:
            con.close()

    @app.route('/api/tasks/<int:tid>/dependencies',methods=['GET','POST','DELETE'])
    @login_required
    def dependencies(tid):
        con=get_connection()
        try:
            if not task_row(con,tid):
                return error('Task not found',404)
            if request.method=='GET':
                rows=con.execute('SELECT depends_on_id FROM dependencies WHERE task_id=?',(tid,)).fetchall()
                return jsonify([r['depends_on_id'] for r in rows])
            data=body()
            try:
                dep_id=integer(data.get('depends_on_id') if data else None,'depends_on_id')
            except (ValueError,TypeError) as exc:
                return error(str(exc))
            if dep_id==tid or not task_row(con,dep_id):
                return error('Invalid prerequisite or self-dependency',400)
            if request.method=='DELETE':
                con.execute('DELETE FROM dependencies WHERE task_id=? AND depends_on_id=?',(tid,dep_id))
                con.commit()
                return jsonify(message='Dependency removed')
            if task_row(con,tid)['status']=='completed' and task_row(con,dep_id)['status']!='completed':
                return error('Completed task cannot depend on incomplete prerequisite',409)
            existing=[(r['task_id'],r['depends_on_id']) for r in con.execute('''SELECT d.task_id,d.depends_on_id
                 FROM dependencies d JOIN tasks t ON t.id=d.task_id WHERE t.user_id=?''',(g.user_id,))]
            if detect_cycle(existing+[(tid,dep_id)]):
                return error('Dependency would create a cycle',409)
            try:
                con.execute('INSERT INTO dependencies(task_id,depends_on_id) VALUES(?,?)',(tid,dep_id))
                con.commit()
            except sqlite3.IntegrityError:
                return error('Dependency already exists',409)
            return jsonify(message='Dependency added'),201
        finally:
            con.close()

    @app.route('/api/availability',methods=['GET','POST'])
    @login_required
    def availability():
        con=get_connection()
        try:
            if request.method=='GET':
                rows=con.execute('SELECT study_date,available_hours FROM availability WHERE user_id=? ORDER BY study_date',(g.user_id,))
                return jsonify([dict(r) for r in rows])
            data=body()
            try:
                day=iso_day(data.get('study_date') if data else None)
                hours=number(data.get('available_hours') if data else None,'available_hours')
            except (ValueError,TypeError,OverflowError) as exc:
                return error(str(exc))
            con.execute('''INSERT INTO availability(user_id,study_date,available_hours) VALUES(?,?,?)
                       ON CONFLICT(user_id,study_date) DO UPDATE SET available_hours=excluded.available_hours''',
                        (g.user_id,day,hours))
            con.commit()
            return jsonify(message='Availability saved',study_date=day,available_hours=hours),201
        finally:
            con.close()

    @app.get('/api/analytics')
    @login_required
    def get_analytics():
        con=get_connection()
        try:
            return jsonify(analytics(all_tasks(con)))
        finally:
            con.close()

    @app.get('/api/priorities')
    @login_required
    def priorities():
        con=get_connection()
        try:
            data=[{**t,'priority_score':priority_score(t)} for t in all_tasks(con) if t['status']!='completed']
            return jsonify(sorted(data,key=lambda x:-x['priority_score']))
        finally:
            con.close()

    @app.get('/api/schedule')
    @login_required
    def schedule():
        try:
            horizon=integer(request.args.get('days',30),'days',1,90)
        except (ValueError,TypeError) as exc:
            return error(str(exc))
        con=get_connection()
        try:
            tasks_data=all_tasks(con)
            days={r['study_date']:r['available_hours'] for r in con.execute(
                'SELECT study_date,available_hours FROM availability WHERE user_id=?',(g.user_id,))}
            edges=[(r['task_id'],r['depends_on_id']) for r in con.execute('''
                  SELECT d.task_id,d.depends_on_id FROM dependencies d
                  JOIN tasks t ON t.id=d.task_id WHERE t.user_id=?''',(g.user_id,))]
            return jsonify(build_schedule(tasks_data,days,edges,horizon_days=horizon))
        finally:
            con.close()

    return app


if __name__ == '__main__':
    jwt_secret()  # Fail early if secret is absent.
    create_app().run(host='127.0.0.1',port=5000,debug=False)
