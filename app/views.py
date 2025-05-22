from django.shortcuts import render
from django.http import HttpResponse


def home(request):
    return HttpResponse("WElcome to IMPEXA")

def about(request):
    return render(request, 'app/about.html')