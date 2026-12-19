from storage.database import get_connection, init_db


def get_user_organisation_id(user: dict) -> int:
    return int(user["organisation_id"])


def user_belongs_to_organisation(user: dict, organisation_id: int) -> bool:
    return int(user["organisation_id"]) == int(organisation_id)


def list_organisation_users(organisation_id: int) -> list[dict]:
    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, email, full_name, role, organisation_id, created_at
        FROM users
        WHERE organisation_id = ?
        """,
        (organisation_id,),
    )

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row[0],
            "email": row[1],
            "full_name": row[2],
            "role": row[3],
            "organisation_id": row[4],
            "created_at": row[5],
        }
        for row in rows
    ]
