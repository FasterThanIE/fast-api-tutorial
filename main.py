
from dotenv import load_dotenv
from fastapi import FastAPI
from routers import users, accounts

load_dotenv()

app = FastAPI()

app.include_router(users.router)
app.include_router(accounts.router)

