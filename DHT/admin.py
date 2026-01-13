from django.contrib import admin
from .models import Dht11, Operateur, Alerte

admin.site.register(Dht11)
admin.site.register(Alerte)
admin.site.register(Operateur) # <--- Ajoutez vos 3 opérateurs ici !