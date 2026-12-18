from laboratory_manager.manager import LaboratoryManager


manager = LaboratoryManager()


def separator():
    print("=" * 65)


def show_laboratories():
    separator()
    print("LABORATORIES")
    separator()

    if not manager.laboratories:
        print("No laboratories registered.")
        return

    for lab in manager.laboratories:
        print(
            f"ID: {lab['id']} | Name: {lab['name']} | "
            f"Department: {lab['department']}"
        )
        print(
            f"Location: {lab['location']} | "
            f"Capacity: {lab['capacity']} | Status: {lab['status']}"
        )


def show_equipment():
    show_laboratories()
    lab_id = input("\nEnter laboratory ID: ").strip()

    equipment = manager.get_equipment_by_lab(lab_id)

    separator()
    print("LABORATORY EQUIPMENT")
    separator()

    if not equipment:
        print("No equipment registered.")
        return

    for item in equipment:
        print(
            f"ID: {item['id']} | {item['name']} | "
            f"Quantity: {item['quantity']} | "
            f"Condition: {item['condition']}"
        )


def show_students():
    separator()
    print("REGISTERED STUDENTS")
    separator()

    if not manager.students:
        print("No students registered.")
        return

    for student in manager.students:
        print(
            f"ID: {student['id']} | {student['name']} | "
            f"Roll No: {student['roll_number']} | "
            f"Department: {student['department']}"
        )


def show_sessions():
    separator()
    print("LABORATORY SESSIONS")
    separator()

    if not manager.bookings:
        print("No sessions scheduled.")
        return

    for booking in manager.bookings:
        lab = next(
            (
                item for item in manager.laboratories
                if item["id"] == booking["laboratory_id"]
            ),
            None
        )

        lab_name = lab["name"] if lab else "Unknown"

        print(
            f"ID: {booking['id']} | Lab: {lab_name} | "
            f"Practical: {booking['practical_name']}"
        )
        print(
            f"Date: {booking['session_date']} | "
            f"Time: {booking['start_time']}-{booking['end_time']} | "
            f"Students: {len(booking['student_ids'])} | "
            f"Status: {booking['status']}"
        )


def add_laboratory():
    lab = manager.add_laboratory(
        input("Laboratory name: "),
        input("Department: "),
        input("Location: "),
        input("Capacity: ")
    )
    print(f"Laboratory added. ID: {lab['id']}")


def update_laboratory():
    show_laboratories()
    lab_id = input("Enter laboratory ID: ").strip()

    lab = next(
        (item for item in manager.laboratories if item["id"] == lab_id),
        None
    )

    if not lab:
        raise ValueError("Laboratory not found.")

    manager.update_laboratory(
        lab_id,
        input(f"Name [{lab['name']}]: ") or lab["name"],
        input(f"Department [{lab['department']}]: ") or lab["department"],
        input(f"Location [{lab['location']}]: ") or lab["location"],
        input(f"Capacity [{lab['capacity']}]: ") or lab["capacity"]
    )

    print("Laboratory updated successfully.")


def deactivate_laboratory():
    show_laboratories()
    lab_id = input("Enter laboratory ID: ").strip()
    manager.deactivate_laboratory(lab_id)
    print("Laboratory deactivated.")


def add_equipment():
    show_laboratories()

    equipment = manager.add_equipment(
        input("Laboratory ID: ").strip(),
        input("Equipment name: "),
        input("Quantity: "),
        input("Condition (Working/Needs Repair/Under Maintenance): ")
    )

    print(f"Equipment added. ID: {equipment['id']}")


def update_equipment():
    show_equipment()
    equipment_id = input("Enter equipment ID: ").strip()

    equipment = manager.update_equipment_condition(
        equipment_id,
        input("New condition: ")
    )

    print(
        f"{equipment['name']} condition updated to "
        f"{equipment['condition']}."
    )


def register_student():
    student = manager.register_student(
        input("Student name: "),
        input("Roll number: "),
        input("Department: "),
        input("Email: ")
    )

    print(f"Student registered. ID: {student['id']}")


def schedule_session():
    show_laboratories()

    session = manager.schedule_session(
        input("Laboratory ID: ").strip(),
        input("Subject: "),
        input("Practical name: "),
        input("Session date (YYYY-MM-DD): "),
        input("Start time (HH:MM): "),
        input("End time (HH:MM): ")
    )

    print(f"Session scheduled. ID: {session['id']}")


def assign_student():
    show_sessions()
    show_students()

    booking_id = input("Enter session ID: ").strip()
    student_id = input("Enter student ID: ").strip()

    manager.assign_student(booking_id, student_id)
    print("Student assigned successfully.")


def cancel_session():
    show_sessions()
    booking_id = input("Enter session ID to cancel: ").strip()

    manager.cancel_session(booking_id)
    print("Session cancelled.")


def upcoming_sessions():
    sessions = manager.get_upcoming_sessions()

    separator()
    print("UPCOMING LABORATORY SESSIONS")
    separator()

    if not sessions:
        print("No upcoming sessions.")
        return

    for session in sessions:
        print(
            f"{session['id']} | {session['practical_name']} | "
            f"{session['session_date']} | "
            f"{session['start_time']}-{session['end_time']}"
        )


def daily_sessions():
    session_date = input("Enter date (YYYY-MM-DD): ").strip()
    sessions = manager.get_sessions_by_date(session_date)

    separator()
    print("DAILY SESSION REPORT")
    separator()

    if not sessions:
        print("No sessions on this date.")
        return

    for session in sessions:
        print(
            f"{session['id']} | {session['practical_name']} | "
            f"{session['start_time']}-{session['end_time']} | "
            f"Status: {session['status']}"
        )


def dashboard():
    summary = manager.get_summary()

    separator()
    print("LABORATORY DASHBOARD")
    separator()

    for key, value in summary.items():
        print(f"{key.replace('_', ' ').title()}: {value}")


def export_report():
    path = manager.export_report()
    print(f"Report exported successfully: {path}")


def main():
    actions = {
        "1": add_laboratory,
        "2": show_laboratories,
        "3": update_laboratory,
        "4": deactivate_laboratory,
        "5": add_equipment,
        "6": show_equipment,
        "7": update_equipment,
        "8": register_student,
        "9": show_students,
        "10": schedule_session,
        "11": show_sessions,
        "12": assign_student,
        "13": cancel_session,
        "14": upcoming_sessions,
        "15": daily_sessions,
        "16": dashboard,
        "17": export_report
    }

    while True:
        print("\n")
        separator()
        print("DIGITAL LABORATORY BOOKING AND EQUIPMENT MANAGER")
        separator()

        options = [
            "Add Laboratory",
            "View Laboratories",
            "Update Laboratory",
            "Deactivate Laboratory",
            "Add Equipment",
            "View Laboratory Equipment",
            "Update Equipment Condition",
            "Register Student",
            "View Students",
            "Schedule Practical Session",
            "View All Sessions",
            "Assign Student to Session",
            "Cancel Session",
            "View Upcoming Sessions",
            "View Sessions by Date",
            "Dashboard Summary",
            "Export CSV Report"
        ]

        for number, option in enumerate(options, start=1):
            print(f"{number}. {option}")

        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "0":
            print("Thank you for using the application.")
            break

        action = actions.get(choice)

        if action is None:
            print("Invalid choice.")
            continue

        try:
            action()
        except ValueError as error:
            print(f"Error: {error}")
        except OSError as error:
            print(f"File error: {error}")


if __name__ == "__main__":
    main()
