from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),

    # API endpoints
    path('api/auth/', include('accounts.urls')),
    path('api/', include('events.urls')),

    # Frontend HTML pages (Django just serves the shell; JS handles data via API)
    path('',                   TemplateView.as_view(template_name='home.html'),                  name='home'),
    path('login/',             TemplateView.as_view(template_name='login.html'),                 name='frontend-login'),
    path('register/',          TemplateView.as_view(template_name='register.html'),              name='frontend-register'),
    path('events/',            TemplateView.as_view(template_name='events/list.html'),           name='frontend-events'),
    path('events/create/',     TemplateView.as_view(template_name='events/create.html'),         name='frontend-create'),
    path('events/edit/<int:pk>/',   TemplateView.as_view(template_name='events/edit.html'),         name='frontend-edit'),
    path('events/<int:pk>/',   TemplateView.as_view(template_name='events/detail.html'),         name='frontend-detail'),
    path('my-registrations/',  TemplateView.as_view(template_name='registrations/list.html'),    name='frontend-regs'),
    
]
