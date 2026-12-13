"""Import data/students.csv into the Student table.

Usage (from the project root, after `python manage.py migrate`):
    python import_students.py
    python import_students.py path/to/other.csv

Safe to run more than once: rows whose student_id already exists are skipped.
Rows are inserted in batches with bulk_create, because creating millions of
rows one by one (create / update_or_create) is far too slow.
"""
import csv
import os
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "midterm_project.settings")
django.setup()

from django.db import transaction  # noqa: E402

from student.models import Student  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
BATCH_SIZE = 5000


def parse_gpa(value):
    try:
        return Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        return Decimal("0.00")


def row_to_student(row: dict) -> Student:
    clean_row = {(k.strip() if k else k): v for k, v in row.items()}

    return Student(
        student_id=(clean_row.get("student_id") or "").strip(),
        name_kh=(clean_row.get("name_kh") or clean_row.get("khmer_name") or "").strip(),
        name_en=(clean_row.get("name_en") or clean_row.get("english_name") or "").strip(),
        gender=(clean_row.get("gender") or "").strip(),
        date_of_birth=(clean_row.get("date_of_birth") or "").strip(),
        major=(clean_row.get("major") or "").strip(),
        province=(clean_row.get("province") or clean_row.get("city") or "").strip(),
        gpa=(clean_row.get("gpa") or "0.00").strip(),
        phone=(clean_row.get("phone") or clean_row.get("phone_number") or "").strip(),
    )

def main():
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE_DIR / "data" / "students.csv"
    if not csv_path.exists():
        sys.exit(f"CSV file not found: {csv_path}")

    before = Student.objects.count()
    batch = []
    read = 0

    # utf-8-sig handles a BOM if the CSV was saved from Excel.
    with open(csv_path, newline="", encoding="utf-8-sig") as f, transaction.atomic():
        for row in csv.DictReader(f):
            batch.append(row_to_student(row))
            read += 1
            if len(batch) >= BATCH_SIZE:
                Student.objects.bulk_create(batch, ignore_conflicts=True)
                batch.clear()
                print(f"  ... {read:,} rows processed", flush=True)
        if batch:
            Student.objects.bulk_create(batch, ignore_conflicts=True)

    after = Student.objects.count()
    print(f"Rows read from CSV : {read:,}")
    print(f"New rows inserted  : {after - before:,}")
    print(f"Total in database  : {after:,}")


if __name__ == "__main__":
    main()
