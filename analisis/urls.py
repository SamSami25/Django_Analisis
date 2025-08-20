from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('seccion/<str:section>/', views.section_categories, name='section_categories'),
    path('categoria/<int:category_id>/libros/', views.category_books, name='category_books'),
    path('libro/<int:book_id>/leer/', views.reader, name='reader'),
    path('libro/<int:book_id>/progreso/', views.update_progress, name='update_progress'),
    path('libro/<int:book_id>/quiz/', views.quiz_start, name='quiz_start'),
    path('libro/<int:book_id>/quiz/tomar/', views.quiz_take, name='quiz_take'),
    path('quiz/resultado/<int:attempt_id>/', views.quiz_result, name='quiz_result'),
]
