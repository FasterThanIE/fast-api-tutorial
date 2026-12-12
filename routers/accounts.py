
import mysql.connector
from fastapi import APIRouter, HTTPException
from db import get_connection
from schemas import AccountCreate, TransferCreate

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.get("/")
def get_accounts():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM accounts")
    accounts = cursor.fetchall()

    cursor.close()
    conn.close()

    return accounts


@router.get("/user/{user_id}")
def get_accounts_by_user(user_id: int):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM accounts WHERE user_id = %s",
        (user_id,)
    )
    accounts = cursor.fetchall()

    cursor.close()
    conn.close()

    if not accounts:
        raise HTTPException(status_code=404, detail="Korisnik nema account")

    return accounts


@router.post("/", status_code=201)
def create_account(account: AccountCreate):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO accounts (user_id, amount) VALUES (%s, %s)",
            (account.user_id, account.amount)
        )

        account_id = cursor.lastrowid

    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Neispravni podaci")

    finally:
        cursor.close()
        conn.close()

    return {"id": account_id}


@router.post("/transfer")
def transfer(data: TransferCreate):

    if data.from_account_id == data.to_account_id:
        raise HTTPException(status_code=400, detail="Ne možeš da prebaciš novac samom sebi")

    conn = get_connection()
    conn.autocommit = False
    cursor = conn.cursor(dictionary=True)

    try:
        conn.start_transaction()

        cursor.execute("SELECT amount FROM accounts WHERE id = %s", (data.from_account_id,))
        sender = cursor.fetchone()

        if sender is None:
            raise HTTPException(status_code=404, detail="Račun pošiljaoca ne postoji")

        if sender["amount"] < data.amount:
            raise HTTPException(status_code=400, detail="Nemate dovoljno novca")

        cursor.execute("SELECT id FROM accounts WHERE id = %s", (data.to_account_id,))
        receiver = cursor.fetchone()

        if receiver is None:
            raise HTTPException(status_code=404, detail="Primaoc ne postoji")

        cursor.execute(
            "UPDATE accounts SET amount = amount - %s WHERE id = %s",
            (data.amount, data.from_account_id)
        )

        cursor.execute(
            "UPDATE accounts SET amount = amount + %s WHERE id = %s",
            (data.amount, data.to_account_id)
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

    return {"message":"Transfer uspešan"}