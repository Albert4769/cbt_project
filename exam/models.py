from django.db import models
from django.contrib.auth.models import User


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Subjects'

    def __str__(self):
        return self.name


class Question(models.Model):
    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    question_text = models.TextField(
        help_text="Use LaTeX for math, e.g. \\( x^2 + y^2 = z^2 \\)"
    )

    option_a = models.CharField("Option A", max_length=255)
    option_b = models.CharField("Option B", max_length=255)
    option_c = models.CharField("Option C", max_length=255)
    option_d = models.CharField("Option D", max_length=255)

    correct_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES
    )

    class Meta:
        ordering = ['id']

    def short_question(self):
        return (
            self.question_text[:60] + "..."
            if len(self.question_text) > 60
            else self.question_text
        )

    short_question.short_description = "Question"

    def __str__(self):
        return self.short_question()


class Result(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='results'
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='results'
    )

    score = models.PositiveIntegerField()
    total = models.PositiveIntegerField()

    # Stores answers as: { "question_id": "A" }
    answers = models.JSONField()

    date_taken = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_taken']
        verbose_name_plural = 'Results'

    def __str__(self):
        return f"{self.student.username} - {self.subject.name} ({self.score}/{self.total})"
