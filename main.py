from fastapi import FastAPI, Request, Form, Query, Body
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from pymongo import MongoClient
import os, random, smtplib, jwt
from datetime import datetime, timedelta
from email.mime.text import MIMEText

# Load environment variables
load_dotenv()

# FastAPI setup
app = FastAPI(title=os.getenv("PROJECT_NAME"))
templates = Jinja2Templates(directory="templates")

# MongoDB setup
client = MongoClient(os.getenv("MONGO_URI"))
db = client["hitanshubhai_db"]
users = db["users"]

# Email config
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")

# --- Email function ---
def send_email(to_email, code):
    try:
        msg = MIMEText(f"Your verification code is: {code}")
        msg["Subject"] = "Your Login Verification Code"
        msg["From"] = EMAIL_USER
        msg["To"] = to_email

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)
    except Exception as e:
        print(f"Error sending email: {e}")
        raise

# --- JWT functions ---
def create_jwt(email: str):
    payload = {
        "sub": email,
        "exp": datetime.utcnow() + timedelta(hours=1)  # token valid for 1 hour
    }
    token = jwt.encode(payload, os.getenv("JWT_SECRET"), algorithm=os.getenv("JWT_ALGORITHM"))
    return token

def verify_jwt(token: str):
    try:
        payload = jwt.decode(token, os.getenv("JWT_SECRET"), algorithms=[os.getenv("JWT_ALGORITHM")])
        return payload["sub"]  # returns email
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

# --- Routes ---
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.post("/signup")
async def signup(email: str = Form(...)):
    user = users.find_one({"email": email})
    if user:
        return {"message": "Email already exists! Please login."}
    users.insert_one({"email": email})
    return RedirectResponse(url="/", status_code=303)

@app.post("/send-code")
async def send_code(email: str = Form(...)):
    user = users.find_one({"email": email})
    if not user:
        return {"message": "Email not found. Please sign up first!"}
    code = str(random.randint(100000, 999999))
    try:
        send_email(email, code)
    except Exception as e:
        return {"message": f"Failed to send email: {e}"}
    users.update_one({"email": email}, {"$set": {"code": code}})
    return RedirectResponse(url="/verify", status_code=303)

@app.get("/verify", response_class=HTMLResponse)
async def verify_page(request: Request):
    return templates.TemplateResponse("verify.html", {"request": request})

@app.post("/verify")
async def verify_code(email: str = Form(...), code: str = Form(...)):
    user = users.find_one({"email": email, "code": code})
    if user:
        users.update_one({"email": email}, {"$unset": {"code": ""}})
        token = create_jwt(email)
        return RedirectResponse(url=f"/dashboard?token={token}", status_code=303)
    else:
        return {"message": "Invalid code!"}

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, token: str = Query(...)):
    email = verify_jwt(token)
    if not email:
        return {"message": "Invalid or expired token!"}
    user_data = users.find_one({"email": email}, {"_id": 0})
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "email": email, "user_data": user_data}
    )

@app.post("/update-data")
async def update_data(payload: dict = Body(...)):
    token = payload.get("token")
    field = payload.get("field")
    value = payload.get("value")
    email = verify_jwt(token)
    if not email:
        return {"message": "Invalid or expired token!"}
    users.update_one({"email": email}, {"$set": {field: value}})
    return {"message": f"Field '{field}' updated successfully!"}

@app.get("/logout")
async def logout():
    return RedirectResponse(url="/", status_code=303)
