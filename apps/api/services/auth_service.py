from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext

from storage.database import get_connection, init_db

from apps.api.config import settings

SECRET_KEY = settings.jwt_secret_key
ALGORITHM = settings.jwt_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def create_access_token(data: dict) -> str:
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = data.copy()
    payload.update({"exp": expire})

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_user(email: str, full_name: str, password: str, organisation_name: str):
    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.utcnow().isoformat()

    cursor.execute(
        """
        INSERT OR IGNORE INTO organisations (name, created_at)
        VALUES (?, ?)
        """,
        (organisation_name, now),
    )

    cursor.execute(
        "SELECT id FROM organisations WHERE name = ?",
        (organisation_name,),
    )
    organisation = cursor.fetchone()

    organisation_id = organisation[0]

    cursor.execute(
        """
        INSERT INTO users (email, full_name, password_hash, role, organisation_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            email,
            full_name,
            hash_password(password),
            "admin",
            organisation_id,
            now,
        ),
    )

    conn.commit()
    conn.close()

    return {
        "email": email,
        "full_name": full_name,
        "organisation_id": organisation_id,
        "role": "admin",
    }


def authenticate_user(email: str, password: str):
    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, email, full_name, password_hash, role, organisation_id
        FROM users
        WHERE email = ?
        """,
        (email,),
    )

    user = cursor.fetchone()
    conn.close()

    if not user:
        return None

    user_id, email, full_name, password_hash, role, organisation_id = user

    if not verify_password(password, password_hash):
        return None

    return {
        "user_id": user_id,
        "email": email,
        "full_name": full_name,
        "role": role,
        "organisation_id": organisation_id,
    }


def decode_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None
 
def create_user_with_role(
    email: str,
    full_name: str,
    password: str,
    organisation_id: int,
    role: str,
):
    init_db()

    if role not in ["admin", "member", "viewer"]:
        raise ValueError("Invalid role")

    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.utcnow().isoformat()

    cursor.execute(
        """
        INSERT INTO users (email, full_name, password_hash, role, organisation_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            email,
            full_name,
            hash_password(password),
            role,
            organisation_id,
            now,
        ),
    )

    conn.commit()
    conn.close()

    return {
        "email": email,
        "full_name": full_name,
        "organisation_id": organisation_id,
        "role": role,
    }


def update_user_role(user_id: int, organisation_id: int, role: str):
    init_db()

    if role not in ["admin", "member", "viewer"]:
        raise ValueError("Invalid role")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users
        SET role = ?
        WHERE id = ? AND organisation_id = ?
        """,
        (role, user_id, organisation_id),
    )

    conn.commit()

    updated = cursor.rowcount
    conn.close()

    if updated == 0:
        return None

    return {
        "user_id": user_id,
        "organisation_id": organisation_id,
        "role": role,
    }
def delete_user(user_id: int, organisation_id: int):
    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM users
        WHERE id = ? AND organisation_id = ?
        """,
        (user_id, organisation_id),
    )

    deleted = cursor.rowcount

    conn.commit()
    conn.close()

    return deleted > 0