from datetime import datetime
import sys

students = {}  
attendance = {}

DATE_FORMAT = "%Y-%m-%d"


# ----- Utilities -----
def parse_date(date_str):
    try:
        dt = datetime.strptime(date_str, DATE_FORMAT).date()
        return dt
    except ValueError:
        return None


def input_date(prompt="Date (YYYY-MM-DD): "):
    while True:
        s = input(prompt).strip()
        dt = parse_date(s)
        if dt:
            return s
        print("Invalid date. Please use YYYY-MM-DD.")


def yes_no(prompt="Yes or No [y/n]: "):
    while True:
        r = input(prompt).strip().lower()
        if r in ("y", "yes"):
            return True
        if r in ("n", "no"):
            return False
        print("Enter y or n.")


def add_student():
    print("\nAdd new student")
    roll = input("Roll number: ").strip()
    if not roll:
        print("Roll number cannot be empty.")
        return
    if roll in students:
        print(f"Roll '{roll}' already exists: {students[roll]['name']} ({students[roll]['course']})")
        if not yes_no("Do you want to overwrite this student record? [y/n]: "):
            return
    name = input("Student name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    course = input("Course: ").strip() or "General"
    students[roll] = {"name": name, "course": course}
    print(f"Student saved: {roll} -> {name} ({course})")


def remove_student():
    print("\nRemove student")
    roll = input("Roll number to remove: ").strip()
    if roll not in students:
        print("Student not found.")
        return
    confirm = yes_no(f"Delete {students[roll]['name']} ({roll})? [y/n]: ")
    if confirm:
        del students[roll]
        # remove attendance entries for this roll
        for d in attendance:
            if roll in attendance[d]:
                del attendance[d][roll]
        print("Student removed.")
    else:
        print("Cancelled.")


def list_students():
    if not students:
        print("\nNo students registered yet.")
        return
    print("\nRegistered Students:")
    print("{:<12} {:<25} {:<15}".format("Roll", "Name", "Course"))
    print("-" * 55)
    for roll, info in sorted(students.items(), key=lambda x: x[0]):
        print("{:<12} {:<25} {:<15}".format(roll, info["name"], info["course"]))


# ----- Attendance marking -----
def mark_attendance_for_date():
    if not students:
        print("No students present. Add students first.")
        return
    date = input_date("Enter date to mark attendance (YYYY-MM-DD): ")
    if date not in attendance:
        attendance[date] = {}
    # Check if date already has some entries
    if attendance[date]:
        print(f"Attendance already exists for {date}.")
        if not yes_no("Do you want to overwrite entries for this date? [y/n]: "):
            print("Switching to individual marking mode for this date.")
            mark_individual_for_date(date)
            return
        else:
            # clear existing for fresh marking
            attendance[date] = {}

    print(f"\nMarking attendance for {date}. Enter 'p' for present, 'a' for absent.")
    for roll, info in sorted(students.items(), key=lambda x: x[0]):
        while True:
            resp = input(f"{roll} - {info['name']}: [p/a] ").strip().lower()
            if resp in ("p", "present"):
                attendance[date][roll] = True
                break
            if resp in ("a", "absent"):
                attendance[date][roll] = False
                break
            print("Enter 'p' or 'a'.")

    print(f"Attendance recorded for {date}.")


def mark_individual_for_date(date=None):
    if not students:
        print("No students present. Add students first.")
        return
    if date is None:
        date = input_date("Date (YYYY-MM-DD): ")
    if date not in attendance:
        attendance[date] = {}
    while True:
        roll = input("Roll (or press Enter to finish): ").strip()
        if not roll:
            break
        if roll not in students:
            print("Unknown roll number. Add the student first or try again.")
            continue
        prev = attendance[date].get(roll)
        if prev is not None:
            print(f"Existing entry for {roll} on {date}: {'Present' if prev else 'Absent'}")
            if not yes_no("Overwrite? [y/n]: "):
                continue
        while True:
            resp = input("Mark as present? [y/n]: ").strip().lower()
            if resp in ("y", "yes"):
                attendance[date][roll] = True
                break
            if resp in ("n", "no"):
                attendance[date][roll] = False
                break
            print("Enter y or n.")
        print(f"Saved {roll} -> {'Present' if attendance[date][roll] else 'Absent'} on {date}")
    print("Finished individual marking.")


# ----- Reporting -----
def get_all_recorded_dates():
    # Return sorted list of date strings
    return sorted(attendance.keys())


def generate_student_report():
    if not students:
        print("No students registered.")
        return
    roll = input("Enter roll number for report: ").strip()
    if roll not in students:
        print("Student not found.")
        return
    dates = get_all_recorded_dates()
    if not dates:
        print("No attendance dates recorded yet.")
        return

    total_days = len(dates)
    present_count = 0
    print(f"\nAttendance report for {students[roll]['name']} ({roll})")
    print("Date        Status")
    print("-" * 25)
    for d in dates:
        status = attendance[d].get(roll)
        if status is True:
            present_count += 1
            print(f"{d}    Present")
        elif status is False:
            print(f"{d}    Absent")
        else:
            # If no record for that roll on that date, treat as Absent (since class was held)
            print(f"{d}    Absent (no entry)")
    absent_count = total_days - present_count
    pct = (present_count / total_days) * 100 if total_days else 0
    print("-" * 25)
    print(f"Total days recorded: {total_days}")
    print(f"Present: {present_count} | Absent: {absent_count} | Attendance: {pct:.2f}%")
    if pct < 75.0:
        print("** DEFAULTER: Attendance below 75% **")


def generate_class_report():
    dates = get_all_recorded_dates()
    if not dates:
        print("No attendance recorded yet.")
        return
    total_days = len(dates)
    headers = ["Roll", "Name", "Course", "Present", "Absent", "Attendance%"]
    print("\nClass Attendance Summary")
    print("-" * 75)
    print("{:<10} {:<22} {:<12} {:<8} {:<8} {:<12}".format(*headers))
    print("-" * 75)
    for roll, info in sorted(students.items(), key=lambda x: x[0]):
        present = sum(1 for d in dates if attendance[d].get(roll) is True)
        absent = total_days - present
        pct = (present / total_days) * 100 if total_days else 0
        flag = " *" if pct < 75.0 else ""
        print("{:<10} {:<22} {:<12} {:<8} {:<8} {:<.2f}%{}".format(
            roll, info['name'][:22], info['course'][:12], present, absent, pct, flag
        ))
    print("-" * 75)
    print("(*) defaulters (attendance < 75%)")

# ----- Menu / main loop -----
def main_menu():
    print("Welcome to EduTrack (console)")
    while True:
        print("\nMain Menu")
        print("1. Add student")
        print("2. Remove student")
        print("3. List students")
        print("4. Mark attendance for a date (full class)")
        print("5. Mark attendance for a date (individual entries)")
        print("6. Generate student report")
        print("7. Generate class report")
        print("8. Show recorded dates")
        print("9. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_student()
        elif choice == "2":
            remove_student()
        elif choice == "3":
            list_students()
        elif choice == "4":
            mark_attendance_for_date()
        elif choice == "5":
            mark_individual_for_date()
        elif choice == "6":
            generate_student_report()
        elif choice == "7":
            generate_class_report()
        elif choice == "8":
            dates = get_all_recorded_dates()
            if dates:
                print("Recorded Dates:")
                for d in dates:
                    print(" -", d)
            else:
                print("No dates recorded.")
        elif choice == "9":
            print("Exiting EduTrack. Goodbye.")
            break
        else:
            print("Invalid option. Enter the number from the menu.")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nInterrupted. Exiting.")
        sys.exit(0)