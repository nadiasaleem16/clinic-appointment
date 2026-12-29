import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.title("Clinic Appointments")

if st.button("Check API"):
    response = requests.get(API_URL + "/")
    st.write(response.json()["message"])


st.header("Appointments")

patient_id = st.number_input("Patient ID", min_value=1, step=1)
doctor_id = st.number_input("Doctor ID", min_value=1, step=1)
appointment_date = st.date_input("Date")
appointment_time = st.time_input("Time")

if st.button("Book appointment"):
    data = {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "appointment_date": str(appointment_date),
        "appointment_time": str(appointment_time)
    }
    response = requests.post(API_URL + "/appointments", json=data)
    if response.status_code == 200:
        st.success("Appointment booked")
    else:
        st.error(response.json()["detail"])

if st.button("Show appointments"):
    response = requests.get(API_URL + "/appointments")
    appointments = response.json()
    if len(appointments) == 0:
        st.write("No appointments yet")
    else:
        st.table(appointments)

        
st.header("Patients")

name = st.text_input("Patient name")
phone = st.text_input("Phone")

if st.button("Add patient"):
    if name == "" or phone == "":
        st.warning("Please fill both fields")
    else:
        data = {"name": name, "phone": phone}
        response = requests.post(API_URL + "/patients", json=data)
        if response.status_code == 200:
            st.success("Patient added")
        else:
            st.error("Could not add patient")

if st.button("Show patients"):
    response = requests.get(API_URL + "/patients")
    patients = response.json()
    if len(patients) == 0:
        st.write("No patients yet")
    else:
        st.table(patients)

st.header("Doctors")

doctor_name = st.text_input("Doctor name")
specialty = st.text_input("Specialty")

if st.button("Add doctor"):
    if doctor_name == "" or specialty == "":
        st.warning("Please fill both fields")
    else:
        data = {"name": doctor_name, "specialty": specialty}
        response = requests.post(API_URL + "/doctors", json=data)
        if response.status_code == 200:
            st.success("Doctor added")
        else:
            st.error("Could not add doctor")

if st.button("Show doctors"):
    response = requests.get(API_URL + "/doctors")
    doctors = response.json()
    if len(doctors) == 0:
        st.write("No doctors yet")
    else:
        st.table(doctors)     

st.header("Appointment Summary")

if st.button("Summarize appointments"):
    response = requests.get(API_URL + "/appointments/summary")
    if response.status_code == 200:
        st.write(response.json()["summary"])
    else:
        st.error("Could not create summary")           