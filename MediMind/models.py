from datetime import datetime, timedelta
import uuid

class Patient:
    def __init__(self, name, age, gender, contact, emergency_contact="", medical_conditions=""):
        self.id = str(uuid.uuid4())
        self.name = name
        self.age = age
        self.gender = gender
        self.contact = contact
        self.emergency_contact = emergency_contact
        self.medical_conditions = medical_conditions
        self.created_at = datetime.now()
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'gender': self.gender,
            'contact': self.contact,
            'emergency_contact': self.emergency_contact,
            'medical_conditions': self.medical_conditions,
            'created_at': self.created_at.isoformat()
        }

class Medication:
    def __init__(self, name, dosage, frequency, duration_days, total_quantity, instructions=""):
        self.id = str(uuid.uuid4())
        self.name = name
        self.dosage = dosage
        self.frequency = frequency  # times per day
        self.duration_days = duration_days
        self.total_quantity = total_quantity
        self.current_quantity = total_quantity
        self.instructions = instructions
        self.created_at = datetime.now()
        self.is_active = True
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'dosage': self.dosage,
            'frequency': self.frequency,
            'duration_days': self.duration_days,
            'total_quantity': self.total_quantity,
            'current_quantity': self.current_quantity,
            'instructions': self.instructions,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active,
            'low_stock': self.current_quantity <= (self.total_quantity * 0.2)
        }

class Prescription:
    def __init__(self, patient_id, doctor_name, medications_data, notes=""):
        self.id = str(uuid.uuid4())
        self.patient_id = patient_id
        self.doctor_name = doctor_name
        self.medications = []
        self.notes = notes
        self.created_at = datetime.now()
        
        # Create medication objects
        for med_data in medications_data:
            medication = Medication(
                name=med_data['name'],
                dosage=med_data['dosage'],
                frequency=med_data['frequency'],
                duration_days=med_data['duration_days'],
                total_quantity=med_data['total_quantity'],
                instructions=med_data.get('instructions', '')
            )
            self.medications.append(medication)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'doctor_name': self.doctor_name,
            'medications': [med.to_dict() for med in self.medications],
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }

class MedicationSchedule:
    def __init__(self, medication_id, start_date, times_per_day):
        self.id = str(uuid.uuid4())
        self.medication_id = medication_id
        self.start_date = start_date
        self.times_per_day = times_per_day
        self.schedule_times = self._generate_schedule_times(times_per_day)
        self.created_at = datetime.now()
    
    def _generate_schedule_times(self, frequency):
        """Generate evenly spaced medication times throughout the day"""
        if frequency == 1:
            return ["08:00"]
        elif frequency == 2:
            return ["08:00", "20:00"]
        elif frequency == 3:
            return ["08:00", "14:00", "20:00"]
        elif frequency == 4:
            return ["08:00", "12:00", "16:00", "20:00"]
        else:
            # For higher frequencies, distribute evenly
            hours = 24 / frequency
            times = []
            start_hour = 8  # Start at 8 AM
            for i in range(frequency):
                hour = int((start_hour + (hours * i)) % 24)
                times.append(f"{hour:02d}:00")
            return times
    
    def to_dict(self):
        return {
            'id': self.id,
            'medication_id': self.medication_id,
            'start_date': self.start_date.isoformat(),
            'times_per_day': self.times_per_day,
            'schedule_times': self.schedule_times,
            'created_at': self.created_at.isoformat()
        }

class MedicationHistory:
    def __init__(self, medication_id, patient_id, taken_at, status="taken", notes=""):
        self.id = str(uuid.uuid4())
        self.medication_id = medication_id
        self.patient_id = patient_id
        self.taken_at = taken_at
        self.status = status  # taken, missed, skipped
        self.notes = notes
        self.created_at = datetime.now()
    
    def to_dict(self):
        return {
            'id': self.id,
            'medication_id': self.medication_id,
            'patient_id': self.patient_id,
            'taken_at': self.taken_at.isoformat(),
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }
