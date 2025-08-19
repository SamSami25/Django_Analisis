from django.contrib import admin
from .models import Category, Book, ReadingProgress, Quiz, Question, Choice, Attempt, AttemptAnswer, SectionTask

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0

class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    inlines = [QuestionInline]

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [ChoiceInline]

admin.site.register(Category)
admin.site.register(Book)
admin.site.register(ReadingProgress)
admin.site.register(Attempt)
admin.site.register(AttemptAnswer)
admin.site.register(SectionTask)
