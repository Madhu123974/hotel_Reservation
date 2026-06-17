from io import BytesIO
import os

from dotenv import load_dotenv
from flask import Flask, render_template, request, send_file
from pymongo import MongoClient
from reportlab.pdfgen import canvas

load_dotenv()

app = Flask(__name__)

MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise ValueError("MONGODB_URI is not set. Add it to your .env file.")

client = MongoClient(MONGODB_URI)
db = client.get_default_database()
reservations = db["reservations"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/reserve", methods=["POST"])
def reserve():
    name = request.form["name"]
    phone = request.form["phone"]
    email = request.form["email"]
    date = request.form["date"]
    time = request.form["time"]
    guests = request.form["guests"]

    reservation = {
        "name": name,
        "phone": phone,
        "email": email,
        "date": date,
        "time": time,
        "guests": guests,
    }

    reservations.insert_one(reservation)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(180, 800, "HOTEL RESERVATION BILL")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(100, 730, f"Customer Name : {name}")
    pdf.drawString(100, 700, f"Phone : {phone}")
    pdf.drawString(100, 670, f"Email : {email}")
    pdf.drawString(100, 640, f"Reservation Date : {date}")
    pdf.drawString(100, 610, f"Reservation Time : {time}")
    pdf.drawString(100, 580, f"Number Of Guests : {guests}")
    pdf.drawString(100, 520, "Table Reservation Confirmed")
    pdf.drawString(100, 470, "Thank You For Choosing Our Hotel")

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{name}_Reservation.pdf",
        mimetype="application/pdf",
    )


if __name__ == "__main__":
    app.run(debug=True)
