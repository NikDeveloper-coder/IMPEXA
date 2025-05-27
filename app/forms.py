# app/forms.py

from django import forms
from .models import AboutUsSection, LearningOverviewImage, Program

class AboutUsSectionForm(forms.ModelForm):
    class Meta:
        model = AboutUsSection
        fields = ['title', 'content', 'image'] # 'name' is hidden/set by view
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm'}),
            'content': forms.Textarea(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm', 'rows': 5}),
            # ImageField does not need custom widget usually
        }

class LearningOverviewImageForm(forms.ModelForm):
    class Meta:
        model = LearningOverviewImage
        fields = ['title', 'image', 'order']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm'}),
            'order': forms.NumberInput(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm'}),
        }

class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ['type', 'title', 'description', 'image', 'details']
        widgets = {
            'type': forms.Select(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm'}),
            'title': forms.TextInput(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm'}),
            'description': forms.Textarea(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm', 'rows': 3}),
            'details': forms.Textarea(attrs={'class': 'form-control block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm', 'rows': 3}),
        }

# Formset for multiple programs (using Django's formset factory)
from django.forms import modelformset_factory
ProgramFormSet = modelformset_factory(Program, form=ProgramForm, extra=1, can_delete=True)

# Formset for multiple images
LearningOverviewImageFormSet = modelformset_factory(LearningOverviewImage, form=LearningOverviewImageForm, extra=1, can_delete=True)
