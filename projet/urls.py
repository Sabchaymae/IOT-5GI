from django.contrib import admin
from django.urls import path, include
from DHT import api, views
from django.contrib.auth import views as auth_views
from django.urls import path



urlpatterns = [
    # CORRECTION ICI : Utilisez .urls et non .register
    # PAGE PAR DÉFAUT → LOGIN
    path('', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
# Page de login
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('signup/', views.signup_view, name='signup'),
    # Page de logout
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('tech_dash/', views.tech_view, name='tech_dash'),
    path('resp_dash/', views.resp_view, name='resp_dash'),
    path('dir_dash/', views.dir_view, name='dir_dash'),
    path('valider_intervention/', views.valider_intervention, name='valider_intervention'),
    path("incidents/", views.incidents_page, name="incidents_page"),
    path("api_incidents/", views.api_incidents, name="api_incidents"),
    path('export-excel/', views.export_incidents_excel, name='export_excel'),
    path('api/incidents/', views.api_incidents, name='api_incidents'),
    path('modifier-seuils/', views.modifier_seuils, name='modifier_seuils'),
    # mon dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin/', admin.site.urls),
    #path('', include('DHT.urls')), # Vérifiez que votre application est bien incluse ici
    path("api", api.Dlist, name='json'),
    path("api/post", api.Dhtviews.as_view(), name='json'),
    #path("", views.dashboard, name="dashboard"),
    path("latest/", views.latest_json, name="latest_json"),
    path('graph_temp/', views.graph_temp, name='graph_temp'),
    path('graph_hum/', views.graph_hum, name='graph_hum'),
    path('chart/history/', views.chart_history, name='chart_history'),
]