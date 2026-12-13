import csv
from pathlib import Path
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

try:
    from .models import Student
except Exception:
    Student = None


def _get_csv_path() -> Path:
    return Path(settings.BASE_DIR) / "data" / "students.csv"


def _load_students_from_csv() -> list[dict]:
    csv_path = _get_csv_path()
    if not csv_path.exists():
        return []

    students = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            gpa_raw = row.get("gpa", "")
            try:
                gpa_val = float(gpa_raw) if gpa_raw != "" else 0.0
            except ValueError:
                gpa_val = 0.0

            students.append({
                "student_id": row.get("student_id", ""),
                "khmer_name": row.get("name_kh") or row.get("khmer_name") or "",
                "english_name": row.get("name_en") or row.get("english_name") or "",
                "gender": row.get("gender", ""),
                "date_of_birth": row.get("date_of_birth", ""),
                "major": row.get("major", ""),
                "city": row.get("province") or row.get("city") or "",
                "gpa": gpa_val,
                "phone_number": row.get("phone") or row.get("phone_number") or "",
            })
    return students


def _append_student_to_csv(data: dict) -> None:
    csv_path = _get_csv_path()
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "student_id",
        "name_kh",
        "name_en",
        "gender",
        "date_of_birth",
        "major",
        "province",
        "gpa",
        "phone",
    ]
    file_exists = csv_path.exists() and csv_path.stat().st_size > 0
    with csv_path.open("a", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(data)


def _build_page_range(paginator, current_page):
    num_pages = paginator.num_pages
    if num_pages <= 7:
        return list(range(1, num_pages + 1))

    pages = [1]
    start = max(2, current_page - 1)
    end = min(num_pages - 1, current_page + 1)

    if start > 2:
        pages.append("…")
    pages.extend(range(start, end + 1))
    if end < num_pages - 1:
        pages.append("…")
    pages.append(num_pages)
    return pages


@login_required
def home(request):
    if Student is not None:
        try:
            total_students = Student.objects.count()
        except Exception:
            total_students = len(_load_students_from_csv())
    else:
        total_students = len(_load_students_from_csv())

    return render(request, "home.html", {
        "total_students": total_students,
    })


@login_required
def student_list(request):
    all_students = _load_students_from_csv()

    try:
        per_page = int(request.GET.get("per_page", 25))
    except ValueError:
        per_page = 25
    if per_page not in (25, 50, 100, 200):
        per_page = 25

    paginator = Paginator(all_students, per_page)
    page_number = request.GET.get("page", 1)
    students_page = paginator.get_page(page_number)

    return render(request, "student/student_list.html", {
        "students": students_page,
        "paginator": paginator,
        "page_range": _build_page_range(paginator, students_page.number),
        "per_page": per_page,
        "total_students": paginator.count,
    })


@login_required
def student_register(request):
    submitted_student = None

    if request.method == "POST":
        student_data = {
            "student_id": request.POST.get("student_id", "").strip(),
            "name_kh": request.POST.get("name_kh", "").strip(),
            "name_en": request.POST.get("name_en", "").strip(),
            "gender": request.POST.get("gender", "").strip(),
            "date_of_birth": request.POST.get("date_of_birth", "").strip(),
            "major": request.POST.get("major", "").strip(),
            "province": request.POST.get("province", "").strip(),
            "gpa": request.POST.get("gpa", "").strip(),
            "phone": request.POST.get("phone", "").strip(),
        }
        _append_student_to_csv(student_data)
        submitted_student = student_data
        messages.success(request, f"បានរក្សាទុកនិស្សិត {student_data['student_id']} ចូលក្នុង CSV រួចរាល់។")

    return render(request, "student/register.html", {
        "submitted_student": submitted_student,
    })


def user_login(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"ស្វាគមន៍ {user.username}! បានចូលប្រើប្រព័ន្ធជោគជ័យ។")
            next_url = request.GET.get("next") or "home"
            return redirect(next_url)
        messages.error(request, "ឈ្មោះអ្នកប្រើប្រាស់ ឬពាក្យសម្ងាត់មិនត្រឹមត្រូវទេ។")
    else:
        form = AuthenticationForm(request)

    return render(request, "registration/login.html", {"form": form})


def user_signup(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"បង្កើតគណនី {user.username} រួចរាល់!")
            return redirect("home")
        messages.error(request, "សូមពិនិត្យព័ត៌មានដែលបានបញ្ចូលម្តងទៀត។")
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})


@require_POST
def user_logout(request):
    logout(request)
    messages.info(request, "អ្នកបានចាកចេញពីប្រព័ន្ធ (Signed out)។")
    return redirect("login")