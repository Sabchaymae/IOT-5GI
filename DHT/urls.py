from django.urls import path
from . import views
from . import api
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("latest/", views.latest_json, name="latest_json"),
    path("graph_temp/", views.graph_temp, name="graph_temp"),
    path("graph_hum/", views.graph_hum, name="graph_hum"),

    # API
    path("api", api.Dlist, name='json'),
    path("api/post", api.Dhtviews.as_view(), name='json'),
    path('api/valider/', api.valider_alerte)

]



