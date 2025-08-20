from django.core.management.base import BaseCommand
from analisis.models import Category, Book, Quiz, Question, Choice, SectionTask

def add_quiz_for_book(book):
    quiz, _ = Quiz.objects.get_or_create(book=book, defaults={'title': f'Evaluación: {book.title}'})
    if quiz.questions.count() >= 10:
        return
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
        Choice.objects.create(question=q, text="Opción A (correcta)", is_correct=True)
        Choice.objects.create(question=q, text="Opción B", is_correct=False)
        Choice.objects.create(question=q, text="Opción C", is_correct=False)
        Choice.objects.create(question=q, text="Opción D", is_correct=False)

def ensure_ten_books(cat, entries):
    """Crea 5-10 libros. Si hay menos de 10, rellena con 'Lectura complementaria #' hasta 10."""
    created = 0
    for title, author, url in entries:
        book, _ = Book.objects.get_or_create(category=cat, title=title, defaults={
            'author': author, 'source_url': url, 'summary': 'Resumen pendiente.'
        })
        add_quiz_for_book(book)
        created += 1
    idx = 1
    while created < 10:
        title = f"Lectura complementaria {idx} de {cat.name}"
        book, _ = Book.objects.get_or_create(category=cat, title=title, defaults={
            'author': '', 'source_url': '', 'summary': 'Lectura complementaria para completar el set de 10.'
        })
        add_quiz_for_book(book)
        created += 1
        idx += 1

class Command(BaseCommand):
    help = "Crea categorías por sección y agrega 5–10 libros (auto-completa hasta 10) con quiz."

    def handle(self, *args, **kwargs):
        # -------- Sección Analisis --------
        analisis_data = {
            "Clean Code": [
                ("Clean Code - Robert C. Martin", "Robert C. Martin",
                 "https://elhacker.info/manuales/Lenguajes%20de%20Programacion/Codigo%20limpio%20-%20Robert%20Cecil%20Martin.pdf"),
                ("The Clean Coder", "Robert C. Martin", ""),
                ("Clean Architecture", "Robert C. Martin", ""),
                ("Refactoring (2nd Edition)", "Martin Fowler", ""),
                ("Working Effectively with Legacy Code", "Michael Feathers", "")
            ],
            "Patrones de Diseño": [
                ("Patrones de Diseño - GoF (PDF)", "Erich Gamma et al.",
                 "https://info-biblioteca.mincyt.gob.ve/wp-content/uploads/2024/11/Patrones-de-Diseno-Erich-Gamma.pdf"),
                ("Head First Design Patterns", "Eric Freeman", ""),
                ("Design Patterns Explained", "Shalloway & Trott", ""),
                ("Refactoring.Guru (Catálogo Python)", "Refactoring.Guru",
                 "https://refactoring.guru/es/design-patterns/python"),
                ("Python Patterns Guide", "Python Patterns", "https://python-patterns.guide/")
            ],
            "Proyecto Guamanzara y Guandinango": [
                ("UPS - TTS538 (PDF)", "UPS",
                 "https://dspace.ups.edu.ec/bitstream/123456789/21302/1/UPS%20-%20TTS538.pdf"),
                ("Repositorio UPS", "UPS",
                 "https://dspace.ups.edu.ec/handle/123456789/21302"),
            ],
            "Proyecto Moyón Rivera": [
                ("Repositorio UPS", "UPS", "https://dspace.ups.edu.ec/handle/123456789/22249"),
                ("UPS - TTS710 (PDF)", "UPS", "https://dspace.ups.edu.ec/bitstream/123456789/22249/1/UPS%20-%20TTS710.pdf"),
            ],
            "Tutoriales Django": [
                ("Django Oficial - Start", "Django", "https://www.djangoproject.com/start/"),
                ("W3Schools Django", "W3Schools", "https://www.w3schools.com/django/"),
                ("Django Girls Tutorial", "DjangoGirls", "https://tutorial.djangogirls.org/es/"),
                ("MDN Django Tutorial", "MDN", "https://developer.mozilla.org/es/docs/Learn/Server-side/Django"),
                ("Django ORM Cookbook", "Agiliq", "https://books.agiliq.com/projects/django-orm-cookbook/en/latest/")
            ],
            "Ingeniería en Requerimientos": [
                ("Software Requirements", "Karl Wiegers & Joy Beatty", ""),
                ("Mastering the Requirements Process", "Suzanne Robertson & James Robertson", ""),
                ("Requirements Engineering", "Ian Sommerville & Pete Sawyer", ""),
                ("Writing Effective Use Cases", "Alistair Cockburn", ""),
                ("User Story Mapping", "Jeff Patton", "")
            ],
            "UML (Clases, Secuencias, Componentes, Estado)": [
                ("UML Distilled", "Martin Fowler", ""),
                ("Applying UML and Patterns", "Craig Larman", ""),
                ("The Unified Modeling Language User Guide", "Booch, Rumbaugh, Jacobson", ""),
                ("Modelo de Software para profesionales", "Carlos Fontela", ""),
                ("Real-Time UML", "Bruce Powel Douglass", "")
            ],
            "BPMN": [
                ("Real-Life BPMN", "Jakob Freund & Bernd Rücker", ""),
                ("BPMN Method and Style", "Bruce Silver", ""),
                ("Fundamentals of BPMN", "Various", ""),
                ("Process Management", "Dumas et al.", ""),
                ("Practical Process Automation", "Bernd Rücker", "")
            ],
        }

        for cat_name, books in analisis_data.items():
            cat, _ = Category.objects.get_or_create(name=cat_name, section='Analisis')
            ensure_ten_books(cat, books)

        # -------- Sección Herramientas --------
        herramientas_data = {
            "API": [
                ("RESTful Web APIs", "M. Amundsen et al.", ""),
                ("API Design Patterns", "JJ Geewax", ""),
                ("Designing Web APIs", "Bruno, Chaudhari, Deschamps", ""),
                ("REST in Practice", "Richardson & Ruby", ""),
                ("Microservice APIs", "Jose Haro Peralta", "")
            ],
            "JSON (Python)": [
                ("JSON at Work", "Tom Marrs", ""),
                ("Automate the Boring Stuff (JSON)", "Al Sweigart", ""),
                ("Fluent Python (Data/JSON)", "Luciano Ramalho", ""),
                ("Python Cookbook (Serialization)", "Beazley & Jones", ""),
                ("Effective Python (Data)", "Brett Slatkin", "")
            ],
            "LAMP": [
                ("The LAMP Stack", "Various", ""),
                ("Building LAMP Applications", "Various", ""),
                ("Linux Apache MySQL PHP", "Various", ""),
                ("Apache: The Definitive Guide", "Laurie & Laurie", ""),
                ("MySQL Reference Manual", "MySQL", "")
            ],
            "Ubuntu Server 24.04.4 LTS": [
                ("The Official Ubuntu Server Book", "Kyle Rankin", ""),
                ("Ubuntu Server Administration", "Michael Jang", ""),
                ("Ubuntu 24.04 Notes", "Canonical docs", ""),
                ("Linux System Administration", "Varios", ""),
                ("Practical Linux System Admin", "Kenneth Hess", "")
            ],
            "Nginx": [
                ("Nginx HTTP Server", "Clément Nedelcu", ""),
                ("Mastering Nginx", "Dimitri Aivaliotis", ""),
                ("Nginx Cookbook", "Derek DeJonghe", ""),
                ("OpenResty Best Practices", "OpenResty", ""),
                ("High Performance Browser Networking", "Ilya Grigorik", "")
            ],
            "MySQL/MariaDB": [
                ("High Performance MySQL", "Baron Schwartz et al.", ""),
                ("MariaDB & MySQL Common Table Expressions", "Various", ""),
                ("SQL Antipatterns", "Bill Karwin", ""),
                ("MySQL 8 Cookbook", "Karthik Appigatla", ""),
                ("Database Reliability Engineering", "Laine Campbell", "")
            ],
            "PHP 8.3.16": [
                ("PHP 8 Objects, Patterns, and Practice", "M. Zandstra", ""),
                ("Modern PHP", "Josh Lockhart", ""),
                ("PHP Cookbook", "Sklar & Trachtenberg", ""),
                ("Clean Code in PHP", "Carsten Windler", ""),
                ("Laravel Up & Running", "Matt Stauffer", "")
            ],
            "phpMyAdmin": [
                ("Learning phpMyAdmin", "M. Sumi", ""),
                ("Mastering phpMyAdmin", "Marc Delisle", ""),
                ("phpMyAdmin Starter", "M. Delisle", ""),
                ("Administering MySQL with phpMyAdmin", "Various", ""),
                ("Practical MySQL Admin", "Various", "")
            ],
            "WordPress": [
                ("Professional WordPress", "Williams, Damstra, Stern", ""),
                ("WordPress for Dummies", "Lisa Sabin-Wilson", ""),
                ("Hardening WordPress", "WP Team", ""),
                ("REST API Handbook", "WordPress.org", ""),
                ("Building Web Apps with WP REST API", "Various", "")
            ],
            "WooCommerce": [
                ("WooCommerce Cookbook", "Patrick Rauland", ""),
                ("Building E-commerce with WooCommerce", "Various", ""),
                ("WooCommerce REST API", "Woo Docs", ""),
                ("WooCommerce Explained", "OSTraining", ""),
                ("WooCommerce Theme Development", "Various", "")
            ],
            "E-commerce": [
                ("Ecommerce Analytics", "Judah Phillips", ""),
                ("Lean Analytics", "Croll & Yoskovitz", ""),
                ("Hooked", "Nir Eyal", ""),
                ("Don't Make Me Think", "Steve Krug", ""),
                ("Designing Data-Intensive Applications", "Kleppmann", "")
            ],
            "Entornos Virtuales": [
                ("Virtualenv & Pipenv Guide", "Python Community", ""),
                ("The Hitchhiker’s Guide to Python (envs)", "Kenneth Reitz", ""),
                ("Managing Python Environments", "Real Python", ""),
                ("Poetry User Guide", "Poetry", ""),
                ("PyPA Packaging User Guide", "PyPA", "")
            ],
            "Django": [
                ("Two Scoops of Django", "Greenfeld & Roy", ""),
                ("Django for APIs", "William Vincent", ""),
                ("Test-Driven Development with Django", "Obey the Testing Goat", ""),
                ("High Performance Django", "M. Malina & P. Greenfeld", ""),
                ("Django Design Patterns and Best Practices", "Arun Ravindran", "")
            ],
            "Modelo-Vista-Controlador": [
                ("Patterns of Enterprise Application Architecture", "Martin Fowler", ""),
                ("Growing Object-Oriented Software, Guided by Tests", "Freeman & Pryce", ""),
                ("Clean Architecture (MVC)", "Robert C. Martin", ""),
                ("Pro ASP.NET MVC (conceptos MVC)", "A. Freeman", ""),
                ("Domain-Driven Design", "Eric Evans", "")
            ],
        }

        for cat_name, books in herramientas_data.items():
            cat, _ = Category.objects.get_or_create(name=cat_name, section='Herramientas')
            ensure_ten_books(cat, books)

        # -------- Tareas para progreso de otras secciones --------
        tareas = [
            ('Diseño', 'Estructura de la Aplicación'),
            ('Diseño', 'Casos de Uso'),
            ('Diseño', 'Inventario'),
            ('Diseño', 'Integración WooCommerce'),
            ('Construcción', 'Implementación de funcionalidades'),
            ('Construcción', 'Integración de módulos'),
            ('Construcción', 'Despliegue en servidor'),
            ('Pruebas', 'Pruebas de funcionalidad'),
            ('Pruebas', 'Pruebas de integración'),
            ('Pruebas', 'Validación final'),
        ]
        for s, t in tareas:
            SectionTask.objects.get_or_create(section=s, title=t)

        self.stdout.write(self.style.SUCCESS('Semillas creadas/actualizadas con 5–10 libros por tema (completados hasta 10).'))
