from django.shortcuts import render
from django.http import HttpResponse

from django.db import models
from django.core.validators import FileExtensionValidator


def home(request):
    return render(request, 'app/index.html')

def about(request):
    return render(request, 'app/about.html')

def test(request):
    return render(request, 'app/testing.html')



# app/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.forms import formset_factory # Re-import if not using modelformset_factory directly
from .models import AboutUsSection, LearningOverviewImage, Program
from .forms import AboutUsSectionForm, LearningOverviewImageForm, ProgramFormSet, LearningOverviewImageFormSet

@login_required # Ensures only logged-in users can access this view
def admin(request):
    # Initialize forms for About Us sections
    about_us_sections = AboutUsSection.SECTION_CHOICES
    about_us_forms = {}

    for section_name, _ in about_us_sections:
        section_instance, created = AboutUsSection.objects.get_or_create(name=section_name)
        if request.method == 'POST' and 'save_about_us_changes' in request.POST and request.POST.get('section_name') == section_name:
            form = AboutUsSectionForm(request.POST, request.FILES, instance=section_instance)
            if form.is_valid():
                form.save()
                messages.success(request, f'"{section_instance.get_name_display()}" section updated successfully!')
            else:
                messages.error(request, f'Error updating "{section_instance.get_name_display()}" section. Please check the form.')
        else:
            form = AboutUsSectionForm(instance=section_instance)
        about_us_forms[section_name] = form

    # Handle Learning Overview Images
    learning_images_queryset = LearningOverviewImage.objects.all()
    if request.method == 'POST' and 'save_learning_overview_changes' in request.POST:
        learning_images_formset = LearningOverviewImageFormSet(request.POST, request.FILES, queryset=learning_images_queryset, prefix='learning_images')
        if learning_images_formset.is_valid():
            learning_images_formset.save()
            messages.success(request, 'Learning Overview images updated successfully!')
            return redirect('app:dashboard') # Redirect to prevent resubmission
        else:
            messages.error(request, 'Error updating Learning Overview images. Please correct the errors.')
    else:
        learning_images_formset = LearningOverviewImageFormSet(queryset=learning_images_queryset, prefix='learning_images')


    # Handle Programs and Tournaments
    programs_queryset = Program.objects.all()
    if request.method == 'POST' and 'save_programs_changes' in request.POST:
        program_formset = ProgramFormSet(request.POST, request.FILES, queryset=programs_queryset, prefix='programs')
        if program_formset.is_valid():
            program_formset.save()
            messages.success(request, 'Programs and Tournaments updated successfully!')
            return redirect('app:dashboard') # Redirect to prevent resubmission
        else:
            messages.error(request, 'Error updating Programs and Tournaments. Please correct the errors.')
    else:
        program_formset = ProgramFormSet(queryset=programs_queryset, prefix='programs')


    context = {
        'about_us_sections': [
            {'name': name, 'get_name_display': display}
            for name, display in AboutUsSection.SECTION_CHOICES
        ],
        'about_us_forms': about_us_forms,
        'learning_images_formset': learning_images_formset,
        'program_formset': program_formset,
    }
    return render(request, 'app/admin.html', context)

