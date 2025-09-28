"""
URL configuration for tcc_clinica project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", lambda request: redirect("login/")),
    path("login/", include("login.urls")),  # Include login app URLs
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
    path("pacientes/", include("pacientes.urls")),  # Include pacientes app URLs
    path("historicos/", include("historico.urls")),  # Include historico app URLs
    path("cadastros/", include("cadastros.urls")),  # Include cadastros app URLs
    path("menu/", include("menu.urls")),  # Include menu app URLs
]
