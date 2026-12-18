import csv
from datetime import date, datetime
from pathlib import Path
from uuid import uuid4

from .storage import load_data, save_data


class LaboratoryManager:

    def __init__(self):
        self.laboratories = load_data("laboratories.json")
        self.equipment = load_data("equipment.json")
        self.students = load_data("students.json")
        self.bookings = load_data("bookings.json")

    def _save(self, filename, records):
        save_data(filename, records)

    @staticmethod
    def _required(value, field):
        value = str(value).strip()

        if not value:
            raise ValueError(f"{field} is required.")

        return value

    @staticmethod
    def _find(records, record_id, label):
        for record in records:
            if record["id"] == record_id:
                return record

        raise ValueError(f"{label} not found.")

    @staticmethod
    def _positive_integer(value, field, allow_zero=False):
        try:
            number = int(value)
        except (ValueError, TypeError):
            raise ValueError(f"{field} must be a whole number.")

        minimum = 0 if allow_zero else 1

        if number < minimum:
            raise ValueError(f"{field} must be at least {minimum}.")

        return number

    @staticmethod
    def _date(value):
        try:
            return date.fromisoformat(value)
        except (ValueError, TypeError):
            raise ValueError("Date must use YYYY-MM-DD format.")

    @staticmethod
    def _time(value):
        try:
            return datetime.strptime(value, "%H:%M").time()
        except (ValueError, TypeError):
            raise ValueError("Time must use HH:MM format (24-hour).")

    def add_laboratory(self, name, department, location, capacity):
        name = self._required(name, "Laboratory name")
        department = self._required(department, "Department")
        location = self._required(location, "Location")
        capacity = self._positive_integer(capacity, "Capacity")

        if any(
            lab["name"].lower() == name.lower()
            for lab in self.laboratories
        ):
            raise ValueError("Laboratory name already exists.")

        laboratory = {
            "id": uuid4().hex[:8].upper(),
            "name": name,
            "department": department,
            "location": location,
            "capacity": capacity,
            "status": "Active"
        }

        self.laboratories.append(laboratory)
        self._save("laboratories.json", self.laboratories)

        return laboratory

    def update_laboratory(self, lab_id, name, department, location, capacity):
        lab = self._find(self.laboratories, lab_id, "Laboratory")

        name = self._required(name, "Laboratory name")
        department = self._required(department, "Department")
        location = self._required(location, "Location")
        capacity = self._positive_integer(capacity, "Capacity")

        if any(
            other["id"] != lab_id and other["name"].lower() == name.lower()
            for other in self.laboratories
        ):
            raise ValueError("Another laboratory already uses this name.")

        booked_students = max(
            (
                len(booking["student_ids"])
                for booking in self.bookings
                if booking["laboratory_id"] == lab_id
                and booking["status"] == "Scheduled"
            ),
            default=0
        )

        if capacity < booked_students:
            raise ValueError(
                f"Capacity cannot be less than {booked_students} "
                "students in an existing scheduled session."
            )

        lab.update({
            "name": name,
            "department": department,
            "location": location,
            "capacity": capacity
        })

        self._save("laboratories.json", self.laboratories)
        return lab

    def deactivate_laboratory(self, lab_id):
        lab = self._find(self.laboratories, lab_id, "Laboratory")

        if any(
            booking["laboratory_id"] == lab_id
            and booking["status"] == "Scheduled"
            and self._date(booking["session_date"]) >= date.today()
            for booking in self.bookings
        ):
            raise ValueError(
                "Cannot deactivate a laboratory with upcoming sessions."
            )

        lab["status"] = "Inactive"
        self._save("laboratories.json", self.laboratories)

    def add_equipment(self, lab_id, name, quantity, condition):
        lab = self._find(self.laboratories, lab_id, "Laboratory")

        if lab["status"] != "Active":
            raise ValueError("Cannot add equipment to an inactive lab.")

        name = self._required(name, "Equipment name")
        quantity = self._positive_integer(quantity, "Quantity")

        condition = self._required(condition, "Condition").title()

        allowed = {"Working", "Needs Repair", "Under Maintenance"}

        if condition not in allowed:
            raise ValueError(
                "Condition must be Working, Needs Repair, "
                "or Under Maintenance."
            )

        equipment = {
            "id": uuid4().hex[:8].upper(),
            "laboratory_id": lab_id,
            "name": name,
            "quantity": quantity,
            "condition": condition,
            "created_at": date.today().isoformat()
        }

        self.equipment.append(equipment)
        self._save("equipment.json", self.equipment)

        return equipment

    def update_equipment_condition(self, equipment_id, condition):
        equipment = self._find(
            self.equipment, equipment_id, "Equipment"
        )

        condition = self._required(condition, "Condition").title()

        allowed = {"Working", "Needs Repair", "Under Maintenance"}

        if condition not in allowed:
            raise ValueError(
                "Condition must be Working, Needs Repair, "
                "or Under Maintenance."
            )

        equipment["condition"] = condition
        self._save("equipment.json", self.equipment)

        return equipment

    def register_student(self, name, roll_number, department, email):
        name = self._required(name, "Student name")
        roll_number = self._required(roll_number, "Roll number")
        department = self._required(department, "Department")
        email = self._required(email, "Email")

        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Enter a valid email address.")

        if any(
            student["roll_number"].lower() == roll_number.lower()
            for student in self.students
        ):
            raise ValueError("Roll number already registered.")

        student = {
            "id": uuid4().hex[:8].upper(),
            "name": name,
            "roll_number": roll_number,
            "department": department,
            "email": email
        }

        self.students.append(student)
        self._save("students.json", self.students)

        return student

    def schedule_session(
        self, lab_id, subject, practical_name,
        session_date, start_time, end_time
    ):
        lab = self._find(self.laboratories, lab_id, "Laboratory")

        if lab["status"] != "Active":
            raise ValueError("This laboratory is inactive.")

        subject = self._required(subject, "Subject")
        practical_name = self._required(
            practical_name, "Practical name"
        )

        session_day = self._date(session_date)
        start = self._time(start_time)
        end = self._time(end_time)

        if session_day < date.today():
            raise ValueError("Session date cannot be in the past.")

        if start >= end:
            raise ValueError("End time must be after start time.")

        for booking in self.bookings:
            if (
                booking["laboratory_id"] == lab_id
                and booking["session_date"] == session_date
                and booking["status"] == "Scheduled"
            ):
                existing_start = self._time(booking["start_time"])
                existing_end = self._time(booking["end_time"])

                overlaps = start < existing_end and end > existing_start

                if overlaps:
                    raise ValueError(
                        "This laboratory already has an overlapping session."
                    )

        session = {
            "id": uuid4().hex[:8].upper(),
            "laboratory_id": lab_id,
            "subject": subject,
            "practical_name": practical_name,
            "session_date": session_date,
            "start_time": start_time,
            "end_time": end_time,
            "student_ids": [],
            "status": "Scheduled",
            "created_at": date.today().isoformat()
        }

        self.bookings.append(session)
        self._save("bookings.json", self.bookings)

        return session

    def assign_student(self, booking_id, student_id):
        booking = self._find(
            self.bookings, booking_id, "Session"
        )
        student = self._find(
            self.students, student_id, "Student"
        )
        lab = self._find(
            self.laboratories,
            booking["laboratory_id"],
            "Laboratory"
        )

        if booking["status"] != "Scheduled":
            raise ValueError("This session is not open for student assignment.")

        if self._date(booking["session_date"]) < date.today():
            raise ValueError("Cannot assign students to a past session.")

        if student_id in booking["student_ids"]:
            raise ValueError("Student is already assigned to this session.")

        if len(booking["student_ids"]) >= lab["capacity"]:
            raise ValueError("Laboratory capacity has been reached.")

        booking["student_ids"].append(student_id)

        self._save("bookings.json", self.bookings)
        return booking

    def cancel_session(self, booking_id):
        booking = self._find(
            self.bookings, booking_id, "Session"
        )

        if booking["status"] == "Cancelled":
            raise ValueError("Session is already cancelled.")

        booking["status"] = "Cancelled"
        self._save("bookings.json", self.bookings)

    def get_upcoming_sessions(self):
        today = date.today()

        return sorted(
            [
                booking for booking in self.bookings
                if booking["status"] == "Scheduled"
                and self._date(booking["session_date"]) >= today
            ],
            key=lambda item: (
                item["session_date"], item["start_time"]
            )
        )

    def get_sessions_by_date(self, session_date):
        self._date(session_date)

        return [
            booking for booking in self.bookings
            if booking["session_date"] == session_date
        ]

    def get_equipment_by_lab(self, lab_id):
        self._find(self.laboratories, lab_id, "Laboratory")

        return [
            item for item in self.equipment
            if item["laboratory_id"] == lab_id
        ]

    def get_summary(self):
        return {
            "total_laboratories": len(self.laboratories),
            "active_laboratories": sum(
                lab["status"] == "Active"
                for lab in self.laboratories
            ),
            "total_equipment_types": len(self.equipment),
            "equipment_needing_repair": sum(
                item["condition"] == "Needs Repair"
                for item in self.equipment
            ),
            "registered_students": len(self.students),
            "total_sessions": len(self.bookings),
            "upcoming_sessions": len(self.get_upcoming_sessions())
        }

    def export_report(self):
        reports_dir = Path(__file__).resolve().parent.parent / "reports"
        reports_dir.mkdir(exist_ok=True)

        file_path = reports_dir / "laboratory_booking_report.csv"

        labs = {
            lab["id"]: lab["name"] for lab in self.laboratories
        }
        students = {
            student["id"]: student for student in self.students
        }

        fields = [
            "session_id", "laboratory", "subject",
            "practical_name", "session_date", "start_time",
            "end_time", "student_roll_numbers",
            "student_names", "status"
        ]

        with file_path.open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()

            for booking in self.bookings:
                assigned = [
                    students[student_id]
                    for student_id in booking["student_ids"]
                    if student_id in students
                ]

                writer.writerow({
                    "session_id": booking["id"],
                    "laboratory": labs.get(
                        booking["laboratory_id"], "Unknown"
                    ),
                    "subject": booking["subject"],
                    "practical_name": booking["practical_name"],
                    "session_date": booking["session_date"],
                    "start_time": booking["start_time"],
                    "end_time": booking["end_time"],
                    "student_roll_numbers": ", ".join(
                        student["roll_number"] for student in assigned
                    ),
                    "student_names": ", ".join(
                        student["name"] for student in assigned
                    ),
                    "status": booking["status"]
                })

        return file_path
