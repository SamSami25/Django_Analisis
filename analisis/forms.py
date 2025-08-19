from django import forms
from .models import Question, Choice

class QuizForm(forms.Form):
    def __init__(self, *args, **kwargs):
        self.questions = kwargs.pop('questions')
        super().__init__(*args, **kwargs)
        for q in self.questions:
            self.fields[f'q_{q.id}'] = forms.ModelChoiceField(
                queryset=q.choices.all(),
                widget=forms.RadioSelect,
                empty_label=None,
                label=q.text
            )
