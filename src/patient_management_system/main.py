from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel

# 1. Database Setup
DATABASE_URL = "sqlite:///./patients.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Table
class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    disease = Column(String)
    phone = Column(String)

# Tables create karna
Base.metadata.create_all(bind=engine)


# 2. Pydantic Schemas
class PatientCreate(BaseModel):
    name: str
    age: int
    gender: str
    disease: str
    phone: str

class PatientResponse(BaseModel):
    id: int
    name: str
    age: int
    gender: str
    disease: str
    phone: str

    class Config:
        from_attributes = True


# Database Session Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 3. FastAPI App & Routes
app = FastAPI(title="Patient System Assignment")


# Home Endpoint
@app.get("/")
def home():
    return {"message": "Welcome to Patient Management System API"}


# Create Patient (POST)
@app.post("/patients/", response_model=PatientResponse)
def create_patient(patient: PatientCreate, db: Session = Depends(get_db)):
    new_patient = Patient(
        name=patient.name,
        age=patient.age,
        gender=patient.gender,
        disease=patient.disease,
        phone=patient.phone
    )
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient


# Get All Patients (GET)
@app.get("/patients/", response_model=list[PatientResponse])
def get_all_patients(db: Session = Depends(get_db)):
    patients = db.query(Patient).all()
    return patients


# Get Single Patient by ID (GET)
@app.get("/patients/{patient_id}", response_model=PatientResponse)
def get_patient_by_id(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


# Update Patient (PUT)
@app.put("/patients/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: int, updated_data: PatientCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    patient.name = updated_data.name
    patient.age = updated_data.age
    patient.gender = updated_data.gender
    patient.disease = updated_data.disease
    patient.phone = updated_data.phone

    db.commit()
    db.refresh(patient)
    return patient


# Delete Patient (DELETE)
@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    db.delete(patient)
    db.commit()
    return {"message": "Patient deleted successfully"}