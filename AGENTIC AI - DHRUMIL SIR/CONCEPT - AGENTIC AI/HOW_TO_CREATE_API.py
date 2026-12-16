# HOW TO CREATE AN API ?
'''
Think of an API like a waiter in a restaurant 🍽️

You = the app (customer) → you ask for something

Waiter (API) = takes your order and brings it from the kitchen

Kitchen (Server/Database) = where the food (data) is made/stored

You don't go into the kitchen yourself — the waiter does it for you. That's what an API does!'''


# step 1 :-(pick a language -- we choose python)
'''pip install fastapi uvicorn -- write this in terminal... '''

# step 2 :- (make the waiter -- make API)
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return{"message":"hello, SIRJI..."}

# then go to cmd type :- uvicorn file_name:app --host 0.0.0.0 --port 8000 (no --reload)
# remember cmd server host will only allow original py file so when you create a full file in ipynb then to upload or run server you have to convert it to py file first
# to convert ipynb --> to py just go to cmd and type (this jupyter nbconvert --to python yourfile.ipynb) but this may also leave many thing back which gives error so correct first then load .py file...