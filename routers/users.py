
import mysql.connector
from fastapi import APIRouter, HTTPException
from db import get_connection
from schemas import UserCreate

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/hello")
def hello():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    broj = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return {"message":f"broj_korisnika {broj}"}


@router.get("/")
def get_users():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT full_name, email, age FROM users")
    users = cursor.fetchall()

    cursor.close()
    conn.close()

    return users

@router.get("/{user_id}")
def get_user(user_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE id = %s",
        (user_id,)
    )
    user = cursor.fetchone() # vraca ceo red iz baze (fetchone)

    cursor.close()
    conn.close()

    if user is None:
        raise HTTPException(status_code=404, detail="Korisnik ne postoji")

    return user

@router.post("/", status_code=201)
def create_user(user: UserCreate):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (full_name, email, age) VALUES (%s, %s, %s)",
            (user.full_name, user.email, user.age)
        )
        
        user_id = cursor.lastrowid
    except mysql.connector.IntegrityError as e:
        if e.errno == 1062:
            raise HTTPException(status_code=409, detail="Email vec postoji")
        raise HTTPException(status_code=400, detail="Neispravni podaci")
    finally:
        cursor.close()
        conn.close()
    

    return {"id": user_id}
    