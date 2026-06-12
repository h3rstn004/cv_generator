from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import CV
from .forms import CVForm, ExperienceFormSet, EducationFormSet, SkillFormSet
from .pdf_generator import generate_cv_pdf
import re


def home(request):
    cvs = CV.objects.order_by('-created_at')[:10]
    return render(request, 'cvapp/home.html', {'cvs': cvs})


def cv_create(request):
    if request.method == 'POST':
        form = CVForm(request.POST)
        exp_fs = ExperienceFormSet(request.POST, prefix='exp')
        edu_fs = EducationFormSet(request.POST, prefix='edu')
        sk_fs  = SkillFormSet(request.POST, prefix='sk')

        if form.is_valid() and exp_fs.is_valid() and edu_fs.is_valid() and sk_fs.is_valid():
            cv = form.save()
            exp_fs.instance = cv
            edu_fs.instance = cv
            sk_fs.instance  = cv
            exp_fs.save()
            edu_fs.save()
            sk_fs.save()
            # Number ordering
            for i, obj in enumerate(cv.experiences.all()):
                obj.order = i; obj.save()
            for i, obj in enumerate(cv.educations.all()):
                obj.order = i; obj.save()
            for i, obj in enumerate(cv.skills.all()):
                obj.order = i; obj.save()
            return redirect('cv_detail', pk=cv.pk)
    else:
        form   = CVForm()
        exp_fs = ExperienceFormSet(prefix='exp')
        edu_fs = EducationFormSet(prefix='edu')
        sk_fs  = SkillFormSet(prefix='sk')

    return render(request, 'cvapp/cv_form.html', {
        'form': form, 'exp_fs': exp_fs, 'edu_fs': edu_fs, 'sk_fs': sk_fs,
        'action': 'Create',
    })


def cv_detail(request, pk):
    cv = get_object_or_404(CV, pk=pk)
    return render(request, 'cvapp/cv_detail.html', {'cv': cv})


def cv_download(request, pk):
    cv = get_object_or_404(CV, pk=pk)
    
    safe_name = re.sub(r'[^\w\-]', '_', cv.full_name)
    pdf_bytes = generate_cv_pdf(cv).read()
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{safe_name}_CV.pdf"'
    return response


def cv_delete(request, pk):
    cv = get_object_or_404(CV, pk=pk)
    if request.method == 'POST':
        cv.delete()
        return redirect('home')
    return render(request, 'cvapp/cv_confirm_delete.html', {'cv': cv})
