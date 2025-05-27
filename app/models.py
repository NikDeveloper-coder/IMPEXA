# app/models.py

from django.db import models

class AboutUsSection(models.Model):
    # This model defines the different sections of your 'About Us' content
    SECTION_CHOICES = [
        ('history_mission', 'Sejarah & Misi Kami'),
        ('team', 'Tim Pengajar Berpengalaman'),
        ('facilities', 'Fasilitas Modern'),
        ('advantages_of_chess', 'Kelebihan Bermain Catur'), # Corresponds to "Kelebihan Bermain Catur"
    ]
    name = models.CharField(max_length=50, choices=SECTION_CHOICES, unique=True)
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='about_us_images/', blank=True, null=True)

    def __str__(self):
        return self.get_name_display()

class LearningOverviewImage(models.Model):
    # Model for images in "Gambaran Pembelajaran" section
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='learning_overview_images/')
    order = models.IntegerField(default=0) # To order images

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

class Program(models.Model):
    # Model for "Program & Kejohanan"
    PROGRAM_TYPE_CHOICES = [
        ('program', 'Program Catur'),
        ('tournament', 'Kejohanan'),
    ]
    type = models.CharField(max_length=20, choices=PROGRAM_TYPE_CHOICES, default='program')
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='program_images/', blank=True, null=True)
    details = models.TextField(blank=True, null=True) # For list items within programs/tournaments

    def __str__(self):
        return self.title

