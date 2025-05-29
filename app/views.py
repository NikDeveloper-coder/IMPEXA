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

@login_required
def admin(request):
    # --- Always ensure AboutUsSection objects exist on page load ---
    # This loop will create them if they don't exist in the database,
    # regardless of whether a form was submitted.
    for section_name, _ in AboutUsSection.SECTION_CHOICES:
        AboutUsSection.objects.get_or_create(name=section_name)

    # Initialize forms for About Us sections
    about_us_sections_data = AboutUsSection.objects.in_bulk([name for name, _ in AboutUsSection.SECTION_CHOICES], field_name='name')
    about_us_forms = {}

    for section_name, display_name in AboutUsSection.SECTION_CHOICES:
        section_instance = about_us_sections_data.get(section_name) # Get pre-fetched instance

        # Handle POST request for a specific About Us section
        if request.method == 'POST' and 'save_about_us_changes' in request.POST and request.POST.get('section_name') == section_name:
            form = AboutUsSectionForm(request.POST, request.FILES, instance=section_instance)
            if form.is_valid():
                form.save()
                messages.success(request, f'"{display_name}" section updated successfully!')
                # Redirect after successful POST to prevent form resubmission
                return redirect('app:dashboard') # Or the actual admin dashboard URL
            else:
                messages.error(request, f'Error updating "{display_name}" section. Please check the form.')
        else:
            # For GET request or if it's not the current section's POST
            form = AboutUsSectionForm(instance=section_instance)
        about_us_forms[section_name] = form

    # Handle Learning Overview Images
    learning_images_queryset = LearningOverviewImage.objects.all()
    # Initialize formset for GET requests or if validation fails
    learning_images_formset = LearningOverviewImageFormSet(queryset=learning_images_queryset, prefix='learning_images')

    if request.method == 'POST' and 'save_learning_overview_changes' in request.POST:
        learning_images_formset = LearningOverviewImageFormSet(request.POST, request.FILES, queryset=learning_images_queryset, prefix='learning_images')
        if learning_images_formset.is_valid():
            learning_images_formset.save()
            messages.success(request, 'Learning Overview images updated successfully!')
            return redirect('app:dashboard')
        else:
            messages.error(request, 'Error updating Learning Overview images. Please correct the errors.')


    # Handle Programs and Tournaments
    programs_queryset = Program.objects.all()
    # Initialize formset for GET requests or if validation fails
    program_formset = ProgramFormSet(queryset=programs_queryset, prefix='programs')

    if request.method == 'POST' and 'save_programs_changes' in request.POST:
        program_formset = ProgramFormSet(request.POST, request.FILES, queryset=programs_queryset, prefix='programs')
        if program_formset.is_valid():
            program_formset.save()
            messages.success(request, 'Programs and Tournaments updated successfully!')
            return redirect('app:dashboard')
        else:
            messages.error(request, 'Error updating Programs and Tournaments. Please correct the errors.')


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


def about(request):
    # Fetch all AboutUsSection objects
    # --- New: Fetch Learning Overview Images and Programs for testing ---
    learning_overview_images_for_test = LearningOverviewImage.objects.all().order_by('title', 'image')
    all_programs_for_test = Program.objects.all().order_by('title', 'description', 'image') # Order as desired
    about_us_test = AboutUsSection.objects.all().order_by('name', 'title', 'content', 'image')  

    context = {
        'about_us_data': about_us_test,
        'learning_overview_images_for_test': learning_overview_images_for_test,
        'all_programs_for_test': all_programs_for_test,
    }
    return render(request, 'app/about.html', context)