from fastapi import FastAPI , HTTPException
import uvicorn
from pydantic import BaseModel
from database import *

class User(BaseModel):
    username : str
    password : str



app = FastAPI()




@app.get("/")
def root():
    return {"message": "Hello World"}

@app.post("/login")
def login(user : User):
    user_id : int | None = get_user_id(user.username, user.password)
    if user_id is None:
            raise HTTPException(409, "username or password aint it gng try again")
    else:
        return "Signed in! user" + str(user_id)

@app.post("/register")
def register(user: User):
    try:
        user_id: int | None = insert_user(user.username, user.password)
        if user_id is None:
            raise HTTPException(500, "my bad gng didnt know u be movin like that g")
        else:
            return "registerd! user: " + str(user_id)
    except sqlite3.IntegrityError:
            raise HTTPException(409, "username already exists bro get creative")
    
    


                    