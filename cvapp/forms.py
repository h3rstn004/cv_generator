from django import forms
from .models import CV, Experience, Education, Skill

TEMPLATE_CHOICES = [
    ('modern', 'Modern – Clean sidebar layout with accent color'),
    ('classic', 'Classic – Traditional two-column professional'),
    ('minimal', 'Minimal – Simple, typography-focused design'),
]

class CVForm(forms.ModelForm):
    template = forms.ChoiceField(
        choices=TEMPLATE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'template-radio'}),
    )

    class Meta:
        model = CV
        fields = ['full_name', 'email', 'phone', 'location', 'linkedin', 'website', 'summary', 'template']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'John Doe'}),
            'email': forms.EmailInput(attrs={'placeholder': 'john@example.com'}),
            'phone': forms.TextInput(attrs={'placeholder': '+1 555 000 0000'}),
            'location': forms.TextInput(attrs={'placeholder': 'New York, NY'}),
            'linkedin': forms.TextInput(attrs={'placeholder': 'linkedin.com/in/johndoe'}),
            'website': forms.TextInput(attrs={'placeholder': 'johndoe.com'}),
            'summary': forms.Textarea(attrs={'rows': 3, 'placeholder': 'A brief professional summary...'}),
        }


ExperienceFormSet = forms.inlineformset_factory(
    CV, Experience,
    fields=['job_title', 'company', 'start_date', 'end_date', 'description'],
    extra=1,
    can_delete=True,
    widgets={
        'job_title': forms.TextInput(attrs={'placeholder': 'Software Engineer'}),
        'company': forms.TextInput(attrs={'placeholder': 'Acme Corp'}),
        'start_date': forms.TextInput(attrs={'placeholder': 'Jan 2020'}),
        'end_date': forms.TextInput(attrs={'placeholder': 'Present'}),
        'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Describe your responsibilities...'}),
    }
)

EducationFormSet = forms.inlineformset_factory(
    CV, Education,
    fields=['degree', 'institution', 'start_date', 'end_date', 'description'],
    extra=1,
    can_delete=True,
    widgets={
        'degree': forms.TextInput(attrs={'placeholder': 'B.Sc. Computer Science'}),
        'institution': forms.TextInput(attrs={'placeholder': 'MIT'}),
        'start_date': forms.TextInput(attrs={'placeholder': '2016'}),
        'end_date': forms.TextInput(attrs={'placeholder': '2020'}),
        'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional details...'}),
    }
)

SkillFormSet = forms.inlineformset_factory(
    CV, Skill,
    fields=['name', 'level'],
    extra=1,
    can_delete=True,
    widgets={
        'name': forms.TextInput(attrs={'placeholder': 'Python'}),
    }
)
