# Digital Laboratory Booking and Equipment Manager

A Python-based application for managing computer laboratories,
equipment, students, and practical session schedules.

## Features

- Laboratory registration and management
- Equipment inventory management
- Equipment condition tracking
- Student registration
- Practical session scheduling
- Student assignment to sessions
- Laboratory capacity validation
- Booking conflict prevention
- Session cancellation
- Daily and upcoming session reports
- Dashboard summary
- CSV report generation
- JSON data storage

## Technologies

- Python
- Object-Oriented Programming
- JSON
- CSV
- Date and Time Handling
- Exception Handling

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
```

Navigate to the project:

```bash
cd Day419_Laboratory_Booking_Manager
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Run the application:

```bash
python main.py
```

No external Python packages are required.

## Application Workflow

1. Register a laboratory.
2. Add equipment to the laboratory.
3. Register students.
4. Schedule a practical session.
5. Assign students to the session.
6. Check upcoming sessions.
7. Update equipment conditions when required.
8. Export the booking report.

## Example

Laboratory:

- Name: Computer Lab 1
- Department: Computer Engineering
- Location: First Floor
- Capacity: 30

Equipment:

- Computer Systems: 30
- Printers: 2
- Projectors: 1

Practical Session:

- Subject: WPS
- Practical: Installation of Windows Operating System
- Date: Enter a future date
- Start Time: 10:00
- End Time: 11:00

## CSV Export

The application creates:

```text
reports/laboratory_booking_report.csv
```

The report contains laboratory names, practical details,
session dates, assigned students, and booking statuses.

## Data Storage

All records are stored locally in JSON files:

- laboratories.json
- equipment.json
- students.json
- bookings.json

## Future Improvements

- Build a graphical interface using Tkinter.
- Add administrator and faculty login.
- Add attendance tracking.
- Add equipment issue and return records.
- Generate PDF laboratory reports.
- Add email notifications.
- Integrate a MySQL database.
- Add a web interface using Django.

## Learning Outcomes

This project demonstrates Python OOP, JSON file handling,
CSV export, input validation, exception handling, date/time
validation, and basic scheduling logic.
