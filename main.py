from datetime import date, time
from fastapi import HTTPException

import os
from dotenv import load_dotenv
from groq import Groq

import logging
from fastapi import FastAPI
from pydantic import BaseModel

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("clinic.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI()


@app.get("/")
def home():
    logger.info("Home page opened")
    return {"message": "Welcome to the Clinic Appointment API"}

patients = []
doctors = []


class Patient(BaseModel):
    name: str
    phone: str


class Doctor(BaseModel):
    name: str
    specialty: str


@app.post("/patients")
def add_patient(patient: Patient):
    new_patient = {
        "id": len(patients) + 1,
        "name": patient.name,
        "phone": patient.phone
    }
    patients.append(new_patient)
    logger.info(f"Patient added with id {new_patient['id']}")
    return new_patient


@app.get("/patients")
def get_patients():
    logger.info("Patient list viewed")
    return patients


@app.post("/doctors")
def add_doctor(doctor: Doctor):
    new_doctor = {
        "id": len(doctors) + 1,
        "name": doctor.name,
        "specialty": doctor.specialty
    }
    doctors.append(new_doctor)
    logger.info(f"Doctor added with id {new_doctor['id']}")
    return new_doctor


@app.get("/doctors")
def get_doctors():
    logger.info("Doctor list viewed")
    return doctors

appointments = []


class Appointment(BaseModel):
    patient_id: int
    doctor_id: int
    appointment_date: date
    appointment_time: time


@app.post("/appointments")
def book_appointment(appointment: Appointment):
    patient_found = False
    for patient in patients:
        if patient["id"] == appointment.patient_id:
            patient_found = True

    if patient_found == False:
        logger.warning("Booking failed: patient not found")
        raise HTTPException(status_code=404, detail="Patient not found")

    doctor_found = False
    for doctor in doctors:
        if doctor["id"] == appointment.doctor_id:
            doctor_found = True

    if doctor_found == False:
        logger.warning("Booking failed: doctor not found")
        raise HTTPException(status_code=404, detail="Doctor not found")

    new_date = str(appointment.appointment_date)
    new_time = str(appointment.appointment_time)

    for old in appointments:
        if old["doctor_id"] == appointment.doctor_id:
            if old["date"] == new_date and old["time"] == new_time:
                logger.warning("Booking failed: doctor already booked")
                raise HTTPException(status_code=400, detail="Doctor already booked at this time")

    new_appointment = {
        "id": len(appointments) + 1,
        "patient_id": appointment.patient_id,
        "doctor_id": appointment.doctor_id,
        "date": new_date,
        "time": new_time,
        "status": "booked"
    }
    appointments.append(new_appointment)
    logger.info(f"Appointment booked with id {new_appointment['id']}")
    return new_appointment


@app.get("/appointments")
def get_appointments():
    logger.info("Appointment list viewed")
    return appointments

load_dotenv()


@app.get("/appointments/summary")
def summarize_appointments():
    if len(appointments) == 0:
        logger.warning("Summary failed: no appointments")
        return {"summary": "No appointments yet"}

    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "user", "content": f"Summarize these clinic appointments in short, simple sentences: {appointments}"}
            ]
        )
        logger.info("Appointment summary created")
        return {"summary": response.choices[0].message.content}
    except Exception as error:
        logger.error(f"Groq error: {error}")
        raise HTTPException(status_code=500, detail="Could not create summary")

@app.get("/about")
def about():
    logger.info("About page opened")
    return {"message": "Clinic project by Nadia"}        