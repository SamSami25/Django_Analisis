from django.db import models
from django.contrib.auth.models import User

SECTION_CHOICES = [
    ('Herramientas', 'Herramientas'),
    ('Analisis', 'Análisis'),
    ('Diseño', 'Diseño'),
    ('Construcción', 'Construcción'),
    ('Pruebas', 'Pruebas'),
]

class Category(models.Model):
    name = models.CharField(max_length=150)
    section = models.CharField(max_length=20, choices=SECTION_CHOICES, default='Analisis')
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'

    def __str__(self):
        return f'{self.section} · {self.name}'

class Book(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='books')
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150, blank=True)
    source_url = models.URLField(blank=True)   # URL remota (PDF o recurso)
    file = models.FileField(upload_to='books/', blank=True)  # PDF cacheado localmente
    pages = models.PositiveIntegerField(null=True, blank=True)
    summary = models.TextField(blank=True)     # “si no se puede leer” mostrar aquí

    def __str__(self):
        return self.title

class ReadingProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reading_progress')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='progress')
    current_page = models.PositiveIntegerField(default=1)
    completed = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'book')

    @property
    def percent(self):
        if self.book.pages:
            p = int(100 * min(self.current_page, self.book.pages) / max(self.book.pages, 1))
            return min(p, 100)
        return 0

class Quiz(models.Model):
    book = models.OneToOneField(Book, on_delete=models.CASCADE, related_name='quiz')
    title = models.CharField(max_length=200, default='Evaluación de 10 preguntas')
    active = models.BooleanField(default=True)

    def __str__(self):
        return f'Quiz: {self.book.title}'

class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()

    def __str__(self):
        return self.text[:60]

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f'{"✔" if self.is_correct else "✗"} {self.text[:50]}'

class Attempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    score = models.PositiveIntegerField(default=0)  # 0..10

class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    choice = models.ForeignKey(Choice, on_delete=models.CASCADE)

class SectionTask(models.Model):
    section = models.CharField(max_length=20, choices=SECTION_CHOICES)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    done = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.section} · {self.title}'
