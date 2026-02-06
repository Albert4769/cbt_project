from django.contrib import admin
from .models import Subject, Question, Result


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'subject',
        'short_question',
        'correct_option'
    )
    list_filter = ('subject',)
    search_fields = ('question_text',)
    ordering = ('subject', 'id')


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = (
        'student',
        'subject',
        'score',
        'total',
        'date_taken'
    )
    list_filter = ('subject', 'date_taken')
    search_fields = ('student__username',)
    ordering = ('-date_taken',)
