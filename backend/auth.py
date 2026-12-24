import os
from datetime import datetime, timedelta, timezone
from functools import wraps
from pathlib import Path
import jwt
from dotenv import load_dotenv
from flask import request, jsonify, g
from .database import get_connection

load_dotenv(Path(__file__).resolve().parent.parent / '.env')


def jwt_secret():
    secret = os.getenv('JWT_SECRET_KEY')
    if not secret:
        raise RuntimeError('Set JWT_SECRET_KEY in .env (copy .env.example)')
    return secret


def issue_token(user):
    now = datetime.now(timezone.utc)
    return jwt.encode({'sub': str(user['id']), 'role': user['role'], 'iat': now,
                       'exp': now + timedelta(minutes=60)}, jwt_secret(), algorithm='HS256')


def login_required(func):
    @wraps(func)
    def wrapped(*args, **kwargs):
        header = request.headers.get('Authorization', '')
        if not header.startswith('Bearer '):
            return jsonify(error='JWT token required'), 401
        try:
            payload = jwt.decode(header[7:].strip(), jwt_secret(), algorithms=['HS256'],
                                 options={'require': ['sub', 'iat', 'exp']})
            user_id = int(payload['sub'])
            con = get_connection()
            try:
                user = con.execute('SELECT id,username,role FROM users WHERE id=?', (user_id,)).fetchone()
            finally:
                con.close()
            if not user:
                return jsonify(error='User no longer exists'), 401
            g.user_id = user_id
            g.username = user['username']
            return func(*args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify(error='Token expired; log in again'), 401
        except (jwt.InvalidTokenError, ValueError, TypeError):
            return jsonify(error='Invalid JWT token'), 401
    return wrapped
