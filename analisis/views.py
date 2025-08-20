import os, tempfile
from urllib.parse import quote
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.conf import settings
from django.utils import timezone
import requests
from PyPDF2 import PdfReader

from .models import Category, Book, ReadingProgress, Quiz, Attempt, AttemptAnswer, SectionTask
from .forms import QuizForm

# --- Home con menú y porcentajes ---
def home(request):
    sections = ['Herramientas','Analisis','Diseño','Construcción','Pruebas']
    # Menú base (incluye tus entradas)
    menu = {
        'Herramientas': [
            'PHP - Programación Web',
            'WooCommerce - Tienda Online',
            'WordPress - CMS',
            'Ubuntu Server - Administración',
            'Nginx - Servidor Web',
            'MySQL - Base de Datos',
            'Entornos Virtuales - virtualenv',
            'Django - Framework Web',
            'Vibe Coding - Roo Code'
        ],
        'Analisis': [
            'Clean Code',
            'Patrones de Diseño',
            'Proyecto Guamanzara y Guandinango',
            'Proyecto Moyón Rivera',
            'Tutoriales Django',
            'Ingeniería en Requerimientos',
            'UML (Clases, Secuencias, Componentes, Estado)',
            'BPMN',
            # del segundo bloque:
            'API','JSON (Python)','LAMP','Ubuntu Server 24.04.4 LTS','Nginx','MySQL/MariaDB',
            'PHP 8.3.16','phpMyAdmin','WordPress','WooCommerce','E-commerce',
            'Entornos Virtuales','Django','Modelo-Vista-Controlador'
        ],
        'Diseño': [
            'Estructura de la Aplicación',
            'Casos de Uso',
            'Inventario',
            'Integración WooCommerce'
        ],
        'Construcción': [
            'Implementación de funcionalidades',
            'Integración de módulos',
            'Despliegue en servidor'
        ],
        'Pruebas': [
            'Pruebas de funcionalidad',
            'Pruebas de integración',
            'Validación final'
        ]
    }
    return render(request, 'analisis/home.html', {'sections': sections, 'menu': menu})

# --- Listado de categorías por sección ---
def section_categories(request, section):
    cats = Category.objects.filter(section=section)
    return render(request, 'analisis/category_list.html', {'section': section, 'categories': cats})

# --- Libros de la categoría ---
@login_required
def category_books(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    books = category.books.all().order_by('title')
    # progreso del usuario por libro
    prog_map = {}
    for b in books:
        rp = ReadingProgress.objects.filter(user=request.user, book=b).first()
        prog_map[b.id] = rp.percent if rp else 0
    return render(request, 'analisis/book_list.html', {'category': category, 'books': books, 'prog_map': prog_map})

# --- Descargar/cachéar PDF si hace falta y contar páginas ---
def ensure_book_file(book: Book):
    if book.file and os.path.exists(book.file.path):
        return True
    if book.source_url:
        resp = requests.get(book.source_url, timeout=30)
        resp.raise_for_status()
        ext = '.pdf'
        fname = f'{book.id}_{quote(book.title)[:40]}{ext}'
        path = os.path.join(settings.MEDIA_ROOT, 'books', fname)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(resp.content)
        book.file.name = f'books/{fname}'
        # contar páginas
        try:
            with open(path, 'rb') as f:
                reader = PdfReader(f)
                book.pages = len(reader.pages)
        except Exception:
            book.pages = None
        book.save()
        return True
    return False

# --- Lector (cuadrito con PDF.js) ---
@login_required
def reader(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    ensure_book_file(book)
    rp, created = ReadingProgress.objects.get_or_create(user=request.user, book=book)
    # cambiar de página por querystring ?page=#
    page = request.GET.get('page')
    if page and page.isdigit():
        page = int(page)
        if book.pages:
            page = max(1, min(page, book.pages))
        rp.current_page = page
        if book.pages and rp.current_page >= book.pages:
            rp.completed = True
        rp.save()
    # URL del visor PDF.js (CDN oficial demo)
    viewer = "https://mozilla.github.io/pdf.js/web/viewer.html"
    pdf_url = book.file.url if book.file else book.source_url
    return render(request, 'analisis/reader.html', {
        'book': book, 'rp': rp, 'viewer': viewer, 'pdf_url': pdf_url
    })

# --- Actualizar progreso por botones (AJAX opcional) ---
@login_required
def update_progress(request, book_id):
    if request.method != 'POST':
        return HttpResponseBadRequest('Método no permitido')
    book = get_object_or_404(Book, id=book_id)
    rp, _ = ReadingProgress.objects.get_or_create(user=request.user, book=book)
    action = request.POST.get('action')
    if action == 'next':
        rp.current_page = (rp.current_page or 1) + 1
    elif action == 'prev':
        rp.current_page = max(1, (rp.current_page or 1) - 1)
    elif action == 'finish':
        if book.pages:
            rp.current_page = book.pages
        rp.completed = True
    if book.pages and rp.current_page >= book.pages:
        rp.completed = True
    rp.save()
    return JsonResponse({'percent': rp.percent, 'current_page': rp.current_page, 'completed': rp.completed})

# --- Quiz ---
@login_required
def quiz_start(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    quiz = getattr(book, 'quiz', None)
    return render(request, 'analisis/quiz_start.html', {'book': book, 'quiz': quiz})

@login_required
def quiz_take(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    quiz = get_object_or_404(Quiz, book=book, active=True)
    questions = quiz.questions.all()[:10]
    if request.method == 'POST':
        form = QuizForm(request.POST, questions=questions)
        if form.is_valid():
            attempt = Attempt.objects.create(user=request.user, quiz=quiz)
            correct = 0
            for q in questions:
                choice = form.cleaned_data[f'q_{q.id}']
                AttemptAnswer.objects.create(attempt=attempt, question=q, choice=choice)
                if choice.is_correct:
                    correct += 1
            attempt.score = correct
            attempt.finished_at = timezone.now()
            attempt.save()
            # marcar libro como completado si aprobó (>=7/10)
            if correct >= 7:
                rp, _ = ReadingProgress.objects.get_or_create(user=request.user, book=book)
                rp.completed = True
                if book.pages and rp.current_page < book.pages:
                    rp.current_page = book.pages
                rp.save()
            return redirect('quiz_result', attempt_id=attempt.id)
    else:
        form = QuizForm(questions=questions)
    return render(request, 'analisis/quiz_take.html', {'book': book, 'quiz': quiz, 'form': form})

@login_required
def quiz_result(request, attempt_id):
    attempt = get_object_or_404(Attempt, id=attempt_id, user=request.user)
    return render(request, 'analisis/quiz_result.html', {'attempt': attempt})
