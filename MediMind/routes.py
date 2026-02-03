from flask import render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime, timedelta
import json
from models import Patient, Prescription, Medication, MedicationSchedule, MedicationHistory

def init_routes(app, app_data):
    @app.route('/')
    def index():
        """Home page with overview of the application"""
        total_patients = len(app_data['patients'])
        total_prescriptions = len(app_data['prescriptions'])
        active_medications = sum(1 for med in app_data['medications'].values() if med.is_active)
        
        stats = {
            'total_patients': total_patients,
            'total_prescriptions': total_prescriptions,
            'active_medications': active_medications
        }
        
        return render_template('index.html', stats=stats)

    @app.route('/patient/new', methods=['GET', 'POST'])
    def new_patient():
        """Create a new patient"""
        if request.method == 'POST':
            try:
                patient = Patient(
                    name=request.form['name'],
                    age=int(request.form['age']),
                    gender=request.form['gender'],
                    contact=request.form['contact'],
                    emergency_contact=request.form.get('emergency_contact', ''),
                    medical_conditions=request.form.get('medical_conditions', '')
                )
                
                app_data['patients'][patient.id] = patient
                flash(f'Patient {patient.name} created successfully!', 'success')
                return redirect(url_for('dashboard'))
                
            except Exception as e:
                flash(f'Error creating patient: {str(e)}', 'error')
                return render_template('patient_form.html')
        
        return render_template('patient_form.html')

    @app.route('/prescription/new', methods=['GET', 'POST'])
    def new_prescription():
        """Create a new prescription"""
        patients = list(app_data['patients'].values())
        
        if request.method == 'POST':
            try:
                # Parse medications data from form
                medications_data = []
                med_count = int(request.form.get('medication_count', 1))
                
                for i in range(med_count):
                    med_data = {
                        'name': request.form[f'med_name_{i}'],
                        'dosage': request.form[f'med_dosage_{i}'],
                        'frequency': int(request.form[f'med_frequency_{i}']),
                        'duration_days': int(request.form[f'med_duration_{i}']),
                        'total_quantity': int(request.form[f'med_quantity_{i}']),
                        'instructions': request.form.get(f'med_instructions_{i}', '')
                    }
                    medications_data.append(med_data)
                
                prescription = Prescription(
                    patient_id=request.form['patient_id'],
                    doctor_name=request.form['doctor_name'],
                    medications_data=medications_data,
                    notes=request.form.get('notes', '')
                )
                
                # Store prescription and medications
                app_data['prescriptions'][prescription.id] = prescription
                
                # Store individual medications and create schedules
                for medication in prescription.medications:
                    app_data['medications'][medication.id] = medication
                    
                    # Create medication schedule
                    schedule = MedicationSchedule(
                        medication_id=medication.id,
                        start_date=datetime.now().date(),
                        times_per_day=medication.frequency
                    )
                    app_data['schedules'][schedule.id] = schedule
                
                flash('Prescription created successfully!', 'success')
                return redirect(url_for('dashboard'))
                
            except Exception as e:
                flash(f'Error creating prescription: {str(e)}', 'error')
                return render_template('prescription_form.html', patients=patients)
        
        return render_template('prescription_form.html', patients=patients)

    @app.route('/dashboard')
    def dashboard():
        """Main dashboard showing medication schedules and reminders"""
        patients = app_data['patients']
        medications = app_data['medications']
        schedules = app_data['schedules']
        
        # Get today's medication schedule
        today = datetime.now().date()
        today_schedule = []
        
        for schedule in schedules.values():
            medication = medications.get(schedule.medication_id)
            if medication and medication.is_active:
                patient = patients.get(next((p.patient_id for p in app_data['prescriptions'].values() 
                                           if any(m.id == medication.id for m in p.medications)), None))
                
                for time_str in schedule.schedule_times:
                    schedule_datetime = datetime.combine(today, datetime.strptime(time_str, "%H:%M").time())
                    
                    today_schedule.append({
                        'medication': medication,
                        'patient': patient,
                        'time': time_str,
                        'datetime': schedule_datetime,
                        'is_past': schedule_datetime < datetime.now(),
                        'is_upcoming': schedule_datetime > datetime.now() and 
                                     schedule_datetime < datetime.now() + timedelta(hours=2)
                    })
        
        # Sort by time
        today_schedule.sort(key=lambda x: x['datetime'])
        
        # Get low stock medications
        low_stock_meds = [med for med in medications.values() 
                         if med.is_active and med.current_quantity <= (med.total_quantity * 0.2)]
        
        return render_template('dashboard.html', 
                             today_schedule=today_schedule,
                             low_stock_medications=low_stock_meds)

    @app.route('/medication/take/<medication_id>')
    def take_medication(medication_id):
        """Mark medication as taken"""
        medication = app_data['medications'].get(medication_id)
        if medication:
            # Find patient for this medication
            patient_id = None
            for prescription in app_data['prescriptions'].values():
                if any(med.id == medication_id for med in prescription.medications):
                    patient_id = prescription.patient_id
                    break
            
            # Create history entry
            history = MedicationHistory(
                medication_id=medication_id,
                patient_id=patient_id,
                taken_at=datetime.now(),
                status="taken"
            )
            app_data['history'].append(history)
            
            # Reduce medication quantity
            medication.current_quantity -= 1
            if medication.current_quantity <= 0:
                medication.is_active = False
            
            flash('Medication marked as taken!', 'success')
        else:
            flash('Medication not found!', 'error')
        
        return redirect(url_for('dashboard'))

    @app.route('/medication/skip/<medication_id>')
    def skip_medication(medication_id):
        """Mark medication as skipped"""
        medication = app_data['medications'].get(medication_id)
        if medication:
            # Find patient for this medication
            patient_id = None
            for prescription in app_data['prescriptions'].values():
                if any(med.id == medication_id for med in prescription.medications):
                    patient_id = prescription.patient_id
                    break
            
            # Create history entry
            history = MedicationHistory(
                medication_id=medication_id,
                patient_id=patient_id,
                taken_at=datetime.now(),
                status="skipped"
            )
            app_data['history'].append(history)
            
            flash('Medication marked as skipped!', 'warning')
        else:
            flash('Medication not found!', 'error')
        
        return redirect(url_for('dashboard'))

    @app.route('/history')
    def medication_history():
        """View medication history"""
        history = app_data['history']
        medications = app_data['medications']
        patients = app_data['patients']
        
        # Enhance history with medication and patient details
        enhanced_history = []
        for entry in sorted(history, key=lambda x: x.taken_at, reverse=True):
            medication = medications.get(entry.medication_id)
            patient = patients.get(entry.patient_id)
            
            enhanced_history.append({
                'entry': entry,
                'medication': medication,
                'patient': patient
            })
        
        return render_template('medication_history.html', history=enhanced_history)

    @app.route('/api/notifications')
    def get_notifications():
        """API endpoint to get current notifications"""
        now = datetime.now()
        notifications = []
        
        # Check for upcoming medications (within next 30 minutes)
        for schedule in app_data['schedules'].values():
            medication = app_data['medications'].get(schedule.medication_id)
            if medication and medication.is_active:
                for time_str in schedule.schedule_times:
                    schedule_time = datetime.combine(now.date(), 
                                                   datetime.strptime(time_str, "%H:%M").time())
                    
                    # If medication time is within next 30 minutes
                    if now <= schedule_time <= now + timedelta(minutes=30):
                        # Find patient
                        patient = None
                        for prescription in app_data['prescriptions'].values():
                            if any(med.id == medication.id for med in prescription.medications):
                                patient = app_data['patients'].get(prescription.patient_id)
                                break
                        
                        notifications.append({
                            'type': 'medication_reminder',
                            'message': f"Time to take {medication.name}",
                            'medication': medication.to_dict(),
                            'patient': patient.to_dict() if patient else None,
                            'time': time_str
                        })
        
        # Check for low stock medications
        for medication in app_data['medications'].values():
            if medication.is_active and medication.current_quantity <= (medication.total_quantity * 0.2):
                notifications.append({
                    'type': 'low_stock',
                    'message': f"Low stock: {medication.name} ({medication.current_quantity} remaining)",
                    'medication': medication.to_dict()
                })
        
        return jsonify(notifications)

    @app.errorhandler(404)
    def not_found(error):
        return render_template('base.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('base.html'), 500
