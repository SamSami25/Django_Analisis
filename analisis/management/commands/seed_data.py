from django.core.management.base import BaseCommand
from analisis.models import Category, Book, Quiz, Question, Choice, SectionTask

def add_quiz_for_book(book):
    quiz, _ = Quiz.objects.get_or_create(book=book, defaults={'title': f'Evaluación: {book.title}'})
    if quiz.questions.count() >= 10:
        return
    # 10 preguntas tipo ejemplo
    base_qs = [
        "Idea principal del capítulo 1",
        "Buenas prácticas resaltadas",
        "Concepto clave del autor",
        "Patrón o técnica mencionada",
        "Riesgo a evitar",
        "Definición correcta",
        "Ventaja importante",
        "Ejemplo correcto",
        "Terminología adecuada",
        "Resumen del apartado"
    ]
    for i, txt in enumerate(base_qs, start=1):
        q = Question.objects.create(quiz=quiz, text=f"{i}. {txt}")
        # 4 opciones con una correcta
        Choice.objects.create(question=q, text="Opción A (correcta)", is_correct=True)
        Choice.objects.create(question=q, text="Opción B", is_correct=False)
        Choice.objects.create(question=q, text="Opción C", is_correct=False)
        Choice.objects.create(question=q, text="Opción D", is_correct=False)

class Command(BaseCommand):
    help = "Crea categorías/temas y algunos libros de ejemplo (con tus enlaces)."

    def handle(self, *args, **kwargs):
        # ---- Sección Análisis: categorías con libros ----
        data = [
            ("Clean Code", [
                ("Clean Code - Robert C. Martin", "Robert C. Martin",
                 "https://elhacker.info/manuales/Lenguajes%20de%20Programacion/Codigo%20limpio%20-%20Robert%20Cecil%20Martin.pdf")
            ]),
            ("Patrones de Diseño", [
                ("Patrones de Diseño - GoF (PDF)", "Erich Gamma et al.",
                 "https://info-biblioteca.mincyt.gob.ve/wp-content/uploads/2024/11/Patrones-de-Diseno-Erich-Gamma.pdf"),
                ("Refactoring.Guru (Catálogo)", "Refactoring.Guru",
                 "https://refactoring.guru/es/design-patterns/python"),
                ("Python Patterns Guide", "Python Patterns", "https://python-patterns.guide/")
            ]),
            ("Proyecto Guamanzara y Guandinango", [
                ("UPS - TTS538 (PDF)", "UPS", "https://dspace.ups.edu.ec/bitstream/123456789/21302/1/UPS%20-%20TTS538.pdf"),
                ("Repositorio UPS", "UPS", "https://dspace.ups.edu.ec/handle/123456789/21302")
            ]),
            ("Tutoriales Django", [
                ("Django Oficial - Start", "Django", "https://www.djangoproject.com/start/"),
                ("W3Schools Django", "W3Schools", "https://www.w3schools.com/django/")
            ]),
            ("Ingeniería en Requerimientos", [
                ("Libro 1 (pendiente)", "", ""),
                ("Libro 2 (pendiente)", "", ""),
            ]),
            ("UML (Clases, Secuencias, Componentes, Estado)", [
                ("Modelo de Software para profesionales", "Carlos Fontela", "")
            ]),
            ("BPMN", [
                ("Guía BPMN (pendiente)", "", "")
            ]),
            # ---- Segundo bloque de temas técnicos ----
            ("API", [("Fundamentos de API (pendiente)", "", "")]),
            ("JSON (Python)", [("JSON con Python (pendiente)", "", "")]),
            ("LAMP", [("Guía LAMP (pendiente)", "", "")]),
            ("Ubuntu Server 24.04.4 LTS", [("Admin Ubuntu Server (pendiente)", "", "")]),
            ("Nginx", [("Nginx Web Server (pendiente)", "", "")]),
            ("MySQL/MariaDB", [("MySQL/MariaDB (pendiente)", "", "")]),
            ("PHP 8.3.16", [("PHP 8.3 Manual (pendiente)", "", "")]),
            ("phpMyAdmin", [("phpMyAdmin (pendiente)", "", "")]),
            ("WordPress", [("WordPress (pendiente)", "", "")]),
            ("WooCommerce", [("WooCommerce API (pendiente)", "", "")]),
            ("E-commerce", [("E-commerce (pendiente)", "", "")]),
            ("Entornos Virtuales", [("virtualenv (pendiente)", "", "")]),
            ("Django", [("Django (pendiente)", "", "")]),
            ("Modelo-Vista-Controlador", [("MVC (pendiente)", "", "")]),
        ]

        for cat_name, books in data:
            cat, _ = Category.objects.get_or_create(name=cat_name, section='Analisis')
            for title, author, url in books:
                book, _ = Book.objects.get_or_create(category=cat, title=title, defaults={
                    'author': author, 'source_url': url, 'summary': 'Resumen pendiente.'
                })
                add_quiz_for_book(book)

        # ---- Tareas de otras secciones para medir progreso ----
        tareas = [
            ('Diseño', 'Estructura de la Aplicación'),
            ('Diseño', 'Casos de Uso'),
            ('Construcción', 'Implementación de funcionalidades'),
            ('Construcción', 'Integración de módulos'),
            ('Pruebas', 'Pruebas de funcionalidad'),
            ('Pruebas', 'Pruebas de integración'),
        ]
        for s, t in tareas:
            SectionTask.objects.get_or_create(section=s, title=t)

        self.stdout.write(self.style.SUCCESS('Semillas creadas correctamente.'))
