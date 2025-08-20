from django import template
from analisis.models import Category, Book, ReadingProgress, SectionTask

register = template.Library()

@register.simple_tag(takes_context=True)
def section_progress(context, section_name):
    user = context['request'].user
    if section_name == 'Analisis':
        cats = Category.objects.filter(section='Analisis')
        total_books = Book.objects.filter(category__in=cats).count()
        if total_books == 0 or not user.is_authenticated:
            return 0
        completed = ReadingProgress.objects.filter(user=user, completed=True, book__category__in=cats).count()
        return int(100 * completed / total_books) if total_books else 0
    else:
        tasks = SectionTask.objects.filter(section=section_name)
        total = tasks.count()
        done = tasks.filter(done=True).count()
        return int(100 * done / total) if total else 0

@register.filter
def get_item(d, key):
    try:
        return d.get(key, [])
    except Exception:
        return []
