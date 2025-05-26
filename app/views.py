from django.shortcuts import render
from django.http import HttpResponse


def home(request):
    return render(request, 'app/index.html')

def about(request):
    return render(request, 'app/about.html')

def test(request):
    return render(request, 'app/testing.html')