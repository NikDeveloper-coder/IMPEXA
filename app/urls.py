# app/urls.py

from django.urls import path
from . import views # Import views from the current app

# This line defines the namespace for all URLs in this file.
# When you use {% url 'app:...' %}, 'app' refers to this.
app_name = 'app'

urlpatterns = [
    # This pattern says:
    # "If the URL after '/superadmin/' is empty (''), then call views.admin_dashboard,
    # and give this URL the name 'dashboard' within the 'app' namespace."
    path('', views.admin, name='dashboard'),
    # You would add other app-specific URLs here, e.g.:
    # path('edit_profile/', views.edit_profile, name='edit_profile'),
]
