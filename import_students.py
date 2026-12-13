import csv
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "midterm_project.settings")
django.setup()

from student.models import Student


def run():
    csv_path = os.path.join(os.path.dirname(__file__), "data", "students_backup_20.csv")
    if not os.path.exists(csv_path):
        print(f"CSV file not found: {csv_path}")
        return

    created_count = 0
    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            student_id = (row.get("student_id") or "").strip()
            if not student_id:
                continue

            _, created = Student.objects.get_or_create(
                student_id=student_id,
                defaults={
                    "khmer_name": (row.get("khmer_name") or "").strip(),
                    "english_name": (row.get("english_name") or "").strip(),
                    "gender": (row.get("gender") or "").strip(),
                    "date_of_birth": (row.get("date_of_birth") or "").strip() or None,
                    "major": (row.get("major") or "").strip(),
                    "city": (row.get("city") or "").strip(),
                    "gpa": float(row["gpa"]) if row.get("gpa") not in (None, "") else 0.0,
                    "phone_number": (row.get("phone_number") or "").strip(),
                },
            )
            if created:
                created_count += 1

    print(f"Sample import complete. Newly added students: {created_count}")


if __name__ == "__main__":
    run()