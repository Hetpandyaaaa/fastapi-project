# Hitanshubhai's Project

A simple email-based login system built with **FastAPI**, **MongoDB**, and **JWT**. Users can sign up, receive a verification code via email, log in, and manage their saved data on a dashboard.

---

## Features

- Sign up with email
- Login with email verification code
- JWT-based session management
- View saved data in dashboard
- Add or update custom data fields
- Logout functionality
- Simple and clean UI with Bootstrap 5

---

## Requirements

- Python 3.10+  
- MongoDB installed and running locally or remotely  
- Gmail account with **App Password** enabled for sending verification emails  

---

## Installation

1. **Clone the project**:

```bash
git clone <your-repo-url>
cd hitanshubhai_project

hitanshubhai_project/
│
├─ main.py                 # FastAPI backend
├─ .env                    # Environment variables
├─ requirements.txt        # Python dependencies
├─ templates/              # HTML templates
│   ├─ index.html          # Login page
│   ├─ signup.html         # Signup page
│   ├─ verify.html         # Verification page
│   └─ dashboard.html      # Dashboard page


venv\Scripts\activate


uvicorn main:app --reload
Open your browser and go to:

Login page: http://127.0.0.1:8000/

Signup page: http://127.0.0.1:8000/signup