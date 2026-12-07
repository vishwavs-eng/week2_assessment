from models import SessionLocal, Department, Employee

db = SessionLocal()

# Already iruka nu paaru, illana create pannu
dept = db.query(Department).filter_by(name="IT").first()
if not dept:
    dept = Department(name="IT", location="Chennai")
    db.add(dept)
    db.commit()
    db.refresh(dept)
    print(f"Department Created: {dept.id} - {dept.name}")
else:
    print(f"Department Already Exists: {dept.id} - {dept.name}")

# Employee already iruka nu paaru
if not db.query(Employee).filter_by(email="arun@gmail.com").first():
    emp1 = Employee(name="Arun", email="arun@gmail.com", salary=50000, department_id=dept.id)
    emp2 = Employee(name="Priya", email="priya@gmail.com", salary=60000, department_id=dept.id)
    db.add_all([emp1, emp2])
    db.commit()
    print("Employees Created!")
else:
    print("Employees Already Exists!")

print("\n--- All Employees ---")
employees = db.query(Employee).all()
for e in employees:
    print(f"{e.id} | {e.name} | {e.email} | {e.salary} | Dept: {e.department.name}")

db.close()