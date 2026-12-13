from django.db import models


class Student(models.Model):
    """One row of data/students.csv."""

    student_id = models.CharField(max_length=20, unique=True)
    name_kh = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100)
    gender = models.CharField(max_length=10)
    date_of_birth = models.DateField()
    major = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    gpa = models.DecimalField(max_digits=3, decimal_places=2)
    phone = models.CharField(max_length=20)

    class Meta:
        ordering = ["student_id"]

    def __str__(self):
        return f"{self.student_id} - {self.name_en}"
