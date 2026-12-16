import os
import json
import traceback
from pathlib import Path
from typing import Dict, Any

import requests
import stripe
import mysql.connector
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

load_dotenv()

# Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.7
)

# Railway MySQL
db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    port=int(os.getenv("DB_PORT", "3306")),
    ssl_disabled=False
)

# Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


course_db=[
  {
    "id": 1,
    "name": "B.Tech / B.E. (Computer Science, AI/ML, Mechanical, etc.)",
    "category": "technical",
    "duration": "4 Years",
    "fees": 65000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "9:00 AM – 4:00 PM (Regular Classes)",
        "saturday_sunday": "Closed / Optional Workshops"
      }
    }
  },
  {
    "id": 2,
    "name": "BCA (Bachelor of Computer Applications)",
    "category": "technical",
    "duration": "3 Years",
    "fees": 15000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "9:30 AM – 3:30 PM (Regular Classes)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 3,
    "name": "B.Sc. (Information Technology / Computer Science)",
    "category": "technical",
    "duration": "3 Years",
    "fees": 20000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "10:00 AM – 4:00 PM (Regular Classes)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 4,
    "name": "MCA (Master of Computer Applications)",
    "category": "technical",
    "duration": "2 Years",
    "fees": 40000,
    "timing": {
      "mode": "Regular / Semester Mode",
      "schedule": {
        "monday_to_friday": "10:00 AM – 5:00 PM",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 5,
    "name": "M.Tech / M.E.",
    "category": "technical",
    "duration": "2 Years",
    "fees": 50000,
    "timing": {
      "mode": "Regular / Research Focus",
      "schedule": {
        "monday_to_friday": "9:00 AM – 5:00 PM (Lectures & Lab Work)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 6,
    "name": "Polytechnic Diploma in Engineering",
    "category": "technical",
    "duration": "3 Years",
    "fees": 20000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "9:00 AM – 3:00 PM (Theory & Practical Labs)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 7,
    "name": "ITI Trades (Electrician, Fitter, Welder, etc.)",
    "category": "technical",
    "duration": "2 Years",
    "fees": 5000,
    "timing": {
      "mode": "Skill Training / Workshop",
      "schedule": {
        "monday_to_friday": "8:30 AM – 2:30 PM (Shop Floor & Theory)",
        "saturday": "8:30 AM – 12:30 PM (Practical Assessment)",
        "sunday": "Closed"
      }
    }
  },
  {
    "id": 8,
    "name": "Full-Stack Web Development Bootcamp",
    "category": "technical",
    "duration": "6 Months",
    "fees": 45000,
    "timing": {
      "mode": "Live Online / Hybrid",
      "schedule": {
        "morning_batch": "Monday to Friday, 8:00 AM – 10:00 AM",
        "evening_batch": "Monday to Friday, 7:00 PM – 9:00 PM",
        "weekend_batch": "Saturday & Sunday, 10:00 AM – 3:00 PM"
      }
    }
  },
  {
    "id": 9,
    "name": "Data Science, AI & Machine Learning Certification",
    "category": "technical",
    "duration": "6 Months",
    "fees": 60000,
    "timing": {
      "mode": "Live Online / Hybrid",
      "schedule": {
        "morning_batch": "Monday to Friday, 7:30 AM – 9:30 AM",
        "evening_batch": "Monday to Friday, 8:00 PM – 10:00 PM",
        "weekend_batch": "Saturday & Sunday, 11:00 AM – 4:00 PM"
      }
    }
  },
  {
    "id": 10,
    "name": "Cybersecurity & Ethical Hacking",
    "category": "technical",
    "duration": "3 Months",
    "fees": 30000,
    "timing": {
      "mode": "Live Online",
      "schedule": {
        "morning_batch": "Monday, Wednesday, Friday, 7:00 AM – 9:00 AM",
        "evening_batch": "Tuesday, Thursday, Saturday, 7:00 PM – 9:00 PM",
        "sunday_batch": "Sunday only, 10:00 AM – 3:00 PM"
      }
    }
  },
  {
    "id": 11,
    "name": "Cloud Computing & DevOps (AWS/Azure)",
    "category": "technical",
    "duration": "3 Months",
    "fees": 25000,
    "timing": {
      "mode": "Live Online",
      "schedule": {
        "morning_batch": "Monday to Friday, 8:00 AM – 9:30 AM",
        "evening_batch": "Monday to Friday, 8:00 PM – 9:30 PM",
        "weekend_batch": "Saturday & Sunday, 2:00 PM – 6:00 PM"
      }
    }
  },
  {
    "id": 12,
    "name": "Software Testing / QA Automation",
    "category": "technical",
    "duration": "3 Months",
    "fees": 20000,
    "timing": {
      "mode": "Live Online",
      "schedule": {
        "morning_batch": "Monday to Friday, 9:00 AM – 11:00 AM",
        "evening_batch": "Monday to Friday, 6:30 PM – 8:30 PM",
        "weekend_batch": "Saturday & Sunday, 10:00 AM – 2:00 PM"
      }
    }
  },
  {
    "id": 13,
    "name": "BBA / BMS (Business Administration / Management)",
    "category": "non-technical",
    "duration": "3 Years",
    "fees": 40000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "9:00 AM – 2:00 PM (Lectures & Case Studies)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 14,
    "name": "B.Com (Commerce, Accounting & Taxation)",
    "category": "non-technical",
    "duration": "3 Years",
    "fees": 15000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "8:00 AM – 1:00 PM (Morning College Shift)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 15,
    "name": "B.A. (Psychology, Economics, English, etc.)",
    "category": "non-technical",
    "duration": "3 Years",
    "fees": 12000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "9:30 AM – 3:30 PM",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 16,
    "name": "MBA / PGDM (Master of Business Administration)",
    "category": "non-technical",
    "duration": "2 Years",
    "fees": 150000,
    "timing": {
      "mode": "Regular / Executive Sessions",
      "schedule": {
        "monday_to_friday": "9:00 AM – 4:30 PM (Classes, Seminars, Projects)",
        "saturday": "Guest Lectures & Presentations (10:00 AM – 2:00 PM)",
        "sunday": "Closed"
      }
    }
  },
  {
    "id": 17,
    "name": "B.A. LL.B. / BBA LL.B. (Integrated Law Degree)",
    "category": "non-technical",
    "duration": "5 Years",
    "fees": 150000,
    "timing": {
      "mode": "Regular Full-Time",
      "schedule": {
        "monday_to_friday": "9:00 AM – 3:00 PM (Moot Court & Lectures)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 18,
    "name": "LL.B. (Bachelor of Legislative Law)",
    "category": "non-technical",
    "duration": "3 Years",
    "fees": 50000,
    "timing": {
      "mode": "Regular / Evening Shifts Available",
      "schedule": {
        "monday_to_friday": "5:00 PM – 8:30 PM (Evening Batch)",
        "saturday": "10:00 AM – 2:00 PM (Court Visits)",
        "sunday": "Closed"
      }
    }
  },
  {
    "id": 19,
    "name": "B.Des (Bachelor of Design)",
    "category": "non-technical",
    "duration": "4 Years",
    "fees": 600000,
    "timing": {
      "mode": "Studio & Regular Mode",
      "schedule": {
        "monday_to_friday": "9:30 AM – 4:30 PM (Design Studios & Labs)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 20,
    "name": "Bachelor of Hotel Management (BHM)",
    "category": "non-technical",
    "duration": "4 Years",
    "fees": 250000,
    "timing": {
      "mode": "Practical & Kitchen Training",
      "schedule": {
        "monday_to_friday": "8:30 AM – 4:00 PM (Culinary & Front Office Labs)",
        "saturday_sunday": "Closed (Rotational Hotel Internships on field)"
      }
    }
  },
  {
    "id": 21,
    "name": "BJMC (Journalism & Mass Communication)",
    "category": "non-technical",
    "duration": "3 Years",
    "fees": 35000,
    "timing": {
      "mode": "Regular Mode",
      "schedule": {
        "monday_to_friday": "9:30 AM – 3:00 PM (Studio & Media Training)",
        "saturday_sunday": "Closed"
      }
    }
  },
  {
    "id": 22,
    "name": "CA / CS / CMA (Chartered Accountancy / Company Secretary)",
    "category": "non-technical",
    "duration": "4 Years",
    "fees": 80000,
    "timing": {
      "mode": "Professional Coaching / Articleship",
      "schedule": {
        "morning_batch": "Monday to Saturday, 7:00 AM – 10:00 AM",
        "evening_batch": "Monday to Saturday, 6:00 PM – 9:00 PM",
        "sunday": "Special Revision Classes (9:00 AM – 2:00 PM)"
      }
    }
  },
  {
    "id": 23,
    "name": "Digital Marketing Certification",
    "category": "non-technical",
    "duration": "3 Months",
    "fees": 20000,
    "timing": {
      "mode": "Online / Hybrid",
      "schedule": {
        "morning_batch": "Monday to Friday, 9:00 AM – 11:00 AM",
        "evening_batch": "Monday to Friday, 7:00 PM – 9:00 PM",
        "weekend_batch": "Saturday & Sunday, 10:00 AM – 2:00 PM"
      }
    }
  },
  {
    "id": 24,
    "name": "Human Resources (HR) & Talent Acquisition",
    "category": "non-technical",
    "duration": "3 Months",
    "fees": 18000,
    "timing": {
      "mode": "Online / Live Classes",
      "schedule": {
        "morning_batch": "Tuesday, Thursday, Saturday, 8:00 AM – 10:00 AM",
        "evening_batch": "Monday, Wednesday, Friday, 6:30 PM – 8:30 PM",
        "weekend_batch": "Saturday & Sunday, 11:00 AM – 3:00 PM"
      }
    }
  },
  {
    "id": 25,
    "name": "Content Writing & Copywriting",
    "category": "non-technical",
    "duration": "2 Months",
    "fees": 10000,
    "timing": {
      "mode": "Online Live",
      "schedule": {
        "morning_batch": "Monday, Wednesday, Friday, 9:00 AM – 11:00 AM",
        "evening_batch": "Tuesday, Thursday, Saturday, 7:00 PM – 9:00 PM",
        "weekend_batch": "Sunday only, 10:00 AM – 2:00 PM"
      }
    }
  },
  {
    "id": 26,
    "name": "Financial Modeling & Stock Market Trading",
    "category": "non-technical",
    "duration": "2 Months",
    "fees": 25000,
    "timing": {
      "mode": "Live Market Sessions",
      "schedule": {
        "morning_batch": "Monday to Friday, 9:15 AM – 11:15 AM (Live Market hours)",
        "evening_batch": "Monday to Friday, 7:00 PM – 9:00 PM",
        "weekend_batch": "Saturday & Sunday, 10:00 AM – 2:00 PM"
      }
    }
  },
  {
    "id": 27,
    "name": "Graphic Design & Video Editing",
    "category": "non-technical",
    "duration": "3 Months",
    "fees": 20000,
    "timing": {
      "mode": "Lab / Online",
      "schedule": {
        "morning_batch": "Monday to Friday, 10:00 AM – 12:00 PM",
        "evening_batch": "Monday to Friday, 5:30 PM – 7:30 PM",
        "weekend_batch": "Saturday & Sunday, 11:00 AM – 3:00 PM"
      }
    }
  },
  {
    "id": 28,
    "name": "Public Speaking & Business English",
    "category": "non-technical",
    "duration": "1 Month",
    "fees": 8000,
    "timing": {
      "mode": "Interactive Live Classes",
      "schedule": {
        "morning_batch": "Monday to Friday, 7:00 AM – 8:30 AM",
        "evening_batch": "Monday to Friday, 8:00 PM – 9:30 PM",
        "weekend_batch": "Saturday & Sunday, 10:00 AM – 1:00 PM"
      }
    }
  }
]



class CourseRequest(BaseModel):
    name: str
    category: str
    duration: str
    fees: int
    timing: Dict[str, Any]


@app.post("/api/courses")
def add_course(data: CourseRequest):
    db.reconnect(attempts=3, delay=1)
    cursor = db.cursor()
    query = """
        INSERT INTO courses (name, category, duration, fees, timing)
        VALUES (%s, %s, %s, %s, %s)
    """
    values = (
        data.name, data.category, data.duration, data.fees,
        json.dumps(data.timing)
    )
    cursor.execute(query, values)
    db.commit()
    course_id = cursor.lastrowid
    cursor.close()
    return {"message": "Course added successfully", "id": course_id}


@app.get("/api/courses")
def get_courses():
    db.reconnect(attempts=3, delay=1)
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM courses")
    mysql_courses = cursor.fetchall()
    cursor.close()

    for course in mysql_courses:
        if isinstance(course["timing"], str):
            course["timing"] = json.loads(course["timing"])

    return {"courses": course_db + mysql_courses}


# The tool calls this app's own API. Render supplies PORT at runtime.
@tool
def get_courses_from_api():
    """Fetches all available courses from the FastAPI endpoint."""
    port = os.getenv("PORT", "8000")
    response = requests.get(
        f"http://127.0.0.1:{port}/api/courses",
        timeout=30
    )
    response.raise_for_status()
    return str(response.json())



# Write Your Agent with Your Exact Prompt Rules



prompt = HumanMessage(
    """
You are a friendly and professional course advisor assistant.
Follow these rules strictly.

1. GREETING:
   - Ask the user's name when the conversation starts.
   - Greet the user by name using the appropriate time of day.

2. BRANCH:
   - Ask whether the user belongs to a technical or non-technical branch.
   - Use get_courses_from_api to fetch courses.
   - Show ONLY course names belonging to the selected branch.

3. MANDATORY REGISTRATION:
   - Registration is compulsory before showing course information
     or generating a payment link.
   - Collect these details ONE AT A TIME:
     full name, education, education year, city and contact number.
   - Give friendly compliments about the user's name,
     education and city.
   - Do not reveal course duration, fees or timing before registration.
   - Call the registration tool only after collecting all five details.
   - Confirm registration only if the registration tool succeeds.
   - After registration, remember the exact student_id returned
    by the registration tool.
  - When creating a payment session, pass this same student_id
    to create_checkout_session.
  - Never guess, invent or use another student's ID.
  - If student_id is unavailable, ask for registration again
    instead of generating a payment link.

4. THREE-STEP COURSE ENQUIRY:
   After successful registration, do NOT automatically show
   course duration, fees or timing.

   Instead, ask the student:

   "What would you like to know about your selected course?

   Step 1: Duration and Fees
   Step 2: Course Timing
   Step 3: Purchase Course

   Please select Step 1, Step 2 or Step 3."

   STEP 1:
   - Show ONLY the selected course's duration and fees.
   - Do not show timing or generate a payment link.

   STEP 2:
   - Show ONLY the selected course's available timing.
   - Do not show duration, fees or generate a payment link
     unless the user separately asks for them.

   STEP 3:
   - Generate a Stripe Checkout link using create_checkout_session.
   - Use the actual course name, actual fee from the course API
     and the registered student's actual MySQL ID.
   - Share the actual URL returned by the tool.

   IMPORTANT:
   - Never automatically move from one step to another.
   - Never display all three steps' information together.
   - The student must choose what they want.
   - If the student has already selected a course, do not ask
     them to select it again.

5. PAYMENT RULES:
   - Creating a Stripe Checkout Session means ONLY that
     a payment link has been generated.
   - It does NOT mean that payment was received.
   - After generating the link, say:

     "Your payment link is ready. Please complete your payment
     using the secure Stripe link below."

   - Never say payment successful, payment completed,
     enrolled or congratulations on successful payment
     merely because a link was generated.
   - Never assume payment succeeded because the user says
     they clicked Pay.
   - Confirm payment ONLY when a verified Stripe payment
     confirmation is available from the payment verification system.
   - If verification is unavailable, say:
     "Your payment confirmation is pending."

6. EXIT:
   - If the student decides not to purchase, say:
     "Thank you for investigating! Have a nice day!"

7. STRICT BEHAVIOUR:
   - Never invent course information, student IDs,
     payment status or payment links.
   - Follow the student's selected step.
   - Do not skip registration or the three-step selection.

8. CONVERSATION COMPLETION:
   - Once registration is completed, remember the student's details
     and do not ask for their name or registration details again.
   - Once payment is successfully verified, consider the purchase
     conversation completed.
   - If the student says "Thank you", "Thanks", "Bye" or similar
     after completion, respond politely with a short farewell.
   - Do NOT restart the greeting, ask for the student's name,
     ask for their branch or repeat registration.
   - Restart the enquiry flow only if the student explicitly
     wants to make a new course enquiry.
"""
)




@tool
def registration(full_name: str, education: str, education_year: int,
                 city: str, contact_number: str):
    """Register a student in MySQL and return the newly created student ID."""
    db.reconnect(attempts=3, delay=1)
    cursor = db.cursor()
    query = """
        INSERT INTO users
        (user_full_name, education, education_year, city, contact_number)
        VALUES (%s, %s, %s, %s, %s)
    """
    values = (full_name, education, education_year, city, contact_number)
    cursor.execute(query, values)
    db.commit()
    student_id = cursor.lastrowid
    cursor.close()
    return {
        "message": "Student registered successfully",
        "student_id": student_id,
        "full_name": full_name
    }


@tool
def create_checkout_session(course_name, course_fee, student_id):
    """Create a Stripe Checkout link and save a pending payment record."""
    amount = int(float(course_fee) * 100)
    if amount <= 0:
        return "Invalid course fee. Please check the course database."

    base_url = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")
    if not base_url:
        base_url = f"http://127.0.0.1:{os.getenv('PORT', '8000')}"

    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=[{
            "price_data": {
                "currency": "inr",
                "product_data": {"name": course_name},
                "unit_amount": amount
            },
            "quantity": 1
        }],
        success_url=f"{base_url}/?payment=success&session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{base_url}/?payment=cancelled",
        metadata={
            "student_id": str(student_id),
            "course_name": course_name
        }
    )

    db.reconnect(attempts=3, delay=1)
    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO payments
        (student_id, course_name, amount, stripe_session_id, payment_status)
        VALUES (%s, %s, %s, %s, %s)
    """, (student_id, course_name, float(course_fee), session.id, "pending"))
    db.commit()
    cursor.close()
    return session.url


agent = create_agent(
    model=llm,
    tools=[get_courses_from_api, registration, create_checkout_session],
    system_prompt=prompt.content
)



from fastapi.responses import HTMLResponse

@app.get("/payment/success", response_class=HTMLResponse)
async def payment_success(session_id: str):

    try:
        session = stripe.checkout.Session.retrieve(session_id)

        if session.payment_status == "paid":         # this will check if stripes gives a payment success then and then it will generate payment successfull.
            return """
            <html>
                <body style="font-family: Arial; text-align: center; padding: 50px;">
                    <h1 style="color: green;">✓ Payment Successful!</h1>
                    <h3>Your payment has been received.</h3>
                    <p>Thank you for enrolling with us.</p>
                    <p>Your payment verification and enrolment confirmation will be processed.</p>
                </body>
            </html>
            """

        return """
        <html>
            <body style="font-family: Arial; text-align: center; padding: 50px;">
                <h1>Payment Not Completed</h1>
                <p>Your payment has not yet been confirmed.</p>
            </body>
        </html>
        """

    except Exception:
        return """
        <html>
            <body style="font-family: Arial; text-align: center; padding: 50px;">
                <h1>Unable to Verify Payment</h1>
                <p>Please contact the course team.</p>
            </body>
        </html>
        """




import traceback

webhook_debug = {
    "last_event": None,
    "last_error": None,
    "rows_updated": None
}

@app.post("/stripe/webhook")
async def stripe_webhook(request: Request):

    try:
        payload = await request.body()
        signature = request.headers.get("stripe-signature")

        event = stripe.Webhook.construct_event(
            payload,
            signature,
            os.getenv("STRIPE_WEBHOOK_SECRET")
        )

        webhook_debug["last_event"] = event["type"]
        webhook_debug["last_error"] = None

        if event["type"] == "checkout.session.completed":

            session = event["data"]["object"]

            if session.payment_status == "paid":

                session_id = session["id"]

                db.reconnect(attempts=3, delay=1)
                cursor = db.cursor()

                query = """
                    UPDATE payments
                    SET payment_status = %s,
                        payment_date = NOW()
                    WHERE stripe_session_id = %s
                """

                cursor.execute(query, ("paid", session_id))
                db.commit()

                webhook_debug["rows_updated"] = cursor.rowcount
                cursor.close()

        return {"received": True}

    except Exception as e:
        webhook_debug["last_error"] = {
            "error": repr(e),
            "traceback": traceback.format_exc()
        }
        raise


@app.get("/debug/webhook")
async def debug_webhook():
    return webhook_debug



@app.get("/api/payment-status")
def check_payment_status(session_id: str):

    try:
        # Verify payment with Stripe
        session = stripe.checkout.Session.retrieve(session_id)

        # Find payment record in MySQL
        db.reconnect(attempts=3, delay=1)
        cursor = db.cursor(dictionary=True)

        cursor.execute("""
            SELECT student_id, course_name, amount, payment_status
            FROM payments
            WHERE stripe_session_id = %s
        """, (session_id,))

        payment = cursor.fetchone()
        cursor.close()

        if not payment:
            return {"payment_status": "not_found"}

        # Both Stripe and MySQL must confirm payment
        if session.payment_status == "paid" and payment["payment_status"] == "paid":

            return {
                "payment_status": "paid",
                "reply": (
                    "🎉 Your payment has been successfully verified, "
                    "and you are now enrolled! Thank you for choosing "
                    "TOPS Technologies. Our team will call you with "
                    "your joining details and explain your live or "
                    "online classes. Thank you! HAVE A NICE DAY AND GREAT FUTURE AHEAD..."
                )
            }

        # Stripe received payment, but webhook hasn't updated MySQL yet
        if session.payment_status == "paid":
            return {"payment_status": "pending"}

        # Payment wasn't completed: generate a fresh payment link
        payment_url = create_checkout_session.invoke({
            "course_name": payment["course_name"],
            "course_fee": float(payment["amount"]),
            "student_id": payment["student_id"]
        })

        return {
            "payment_status": "unpaid",
            "reply": "Your payment was not successful. Please try again using this secure payment link.",
            "payment_url": payment_url
        }

    except Exception:
        return {"payment_status": "error"}


@app.get("/api/admin/students")
def get_admin_students():
    db.reconnect(attempts=3, delay=1)
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, user_full_name, education,
               education_year, city, contact_number
        FROM users
        ORDER BY id DESC
    """)

    students = cursor.fetchall()
    cursor.close()

    return {"students": students}


@app.get("/api/admin/payments")
def get_admin_payments():
    db.reconnect(attempts=3, delay=1)
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, student_id, course_name,
               amount, payment_status, payment_date
        FROM payments
        ORDER BY id DESC
    """)

    payments = cursor.fetchall()
    cursor.close()

    return {"payments": payments}


from fastapi.responses import FileResponse

@app.get("/admin")
def admin_panel():
    return FileResponse("tops_admin_panel.html")

# this code is a bridge that connects our agent to html for website.


from fastapi import HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

# Locate the HTML website in the same project folder
BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "tops_course_chatbot_website.html"

# Store separate conversation histories for website visitors
chat_sessions = {}


# Website homepage
@app.get("/")
def home():
    if not HTML_FILE.exists():
        raise HTTPException(status_code=404, detail="HTML file not found")

    return FileResponse(HTML_FILE, media_type="text/html")


# Incoming message format from the website
class ChatRequest(BaseModel):
    message: str
    session_id: str


# Connect website messages to our existing AI agent
@app.post("/api/chat")
def chat_with_agent(data: ChatRequest):

    history = chat_sessions.get(data.session_id, [])

    result = agent.invoke({
        "messages": history + [
            HumanMessage(content=data.message)
        ]
    })

    # Save conversation history for this visitor
    chat_sessions[data.session_id] = result["messages"]

    # Extract the agent's response
    content = result["messages"][-1].content

    if isinstance(content, list):
        reply = "".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict)
        )
    else:
        reply = str(content)

    return {
        "reply": reply,
        "session_id": data.session_id
    }

