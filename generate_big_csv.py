"""Optional: generate a large test CSV (default 10,000,000 rows).

    python generate_big_csv.py                # writes data/students_big.csv
    python import_students.py data/students_big.csv

Only needed if your real students.csv is not the 10M-row file.
"""
import csv
import random
import sys
from pathlib import Path

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000_000
OUT = Path(__file__).resolve().parent / "data" / "students_big.csv"

KH = ["ចាន់ សុភា", "សុខ ចន្ថា", "គឹម វិបុល", "ហេង ស្រីមុំ", "ទេព រតនា", "លី ដារ៉ា"]
EN = ["Chan Sophea", "Sok Chantha", "Kim Vibol", "Heng Sreymom", "Tep Rathana", "Ly Dara"]
MAJORS = ["Computer Science", "Information Technology", "Software Engineering",
          "Business Administration", "Accounting", "Marketing"]
PROVINCES = ["Phnom Penh", "Siem Reap", "Battambang", "Kampong Cham", "Kandal", "Takeo"]

random.seed(1)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["student_id", "name_kh", "name_en", "gender", "date_of_birth",
                "major", "province", "gpa", "phone"])
    for i in range(1, N + 1):
        k = random.randrange(len(KH))
        w.writerow([
            f"BBU{i:08d}", KH[k], EN[k], random.choice(["Male", "Female"]),
            f"{random.randint(1998, 2005)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
            random.choice(MAJORS), random.choice(PROVINCES),
            f"{random.uniform(2.0, 4.0):.2f}", f"0{random.randint(10, 99)}{random.randint(100000, 999999)}",
        ])
print(f"Wrote {N:,} rows to {OUT}")
