from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Student",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("student_id", models.CharField(max_length=20, unique=True)),
                ("name_kh", models.CharField(max_length=100)),
                ("name_en", models.CharField(max_length=100)),
                ("gender", models.CharField(max_length=10)),
                ("date_of_birth", models.DateField()),
                ("major", models.CharField(max_length=100)),
                ("province", models.CharField(max_length=100)),
                ("gpa", models.DecimalField(decimal_places=2, max_digits=3)),
                ("phone", models.CharField(max_length=20)),
            ],
            options={
                "ordering": ["student_id"],
            },
        ),
    ]
