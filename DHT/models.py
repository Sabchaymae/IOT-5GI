from django.db import models

class Operateur(models.Model):
    ROLE_CHOICES = [(1, 'Niveau 1'), (2, 'Niveau 2'), (3, 'Niveau 3')]
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    telephone = models.CharField(max_length=20)
    role = models.IntegerField(choices=ROLE_CHOICES, unique=True) # Un seul op par niveau

    def __str__(self):
        return f"{self.nom} (Niveau {self.role})"

class Dht11(models.Model):
    temp = models.FloatField(null=True)
    hum = models.FloatField(null=True)
    dt = models.DateTimeField(auto_now_add=True, null=True)


class Alerte(models.Model):
    STATUS_CHOICES = [('NORMAL', 'Normal'), ('CRITIQUE', 'Critique'), ('DANGER', 'Danger')]

    date_debut = models.DateTimeField(auto_now_add=True)
    temperature_valeur = models.FloatField()
    severite = models.CharField(max_length=20, choices=STATUS_CHOICES, default="NORMAL")
    est_resolue = models.BooleanField(default=False)
    op_actuel = models.ForeignKey(Operateur, on_delete=models.SET_NULL, null=True, blank=True)
    accuse_reception = models.BooleanField(default=False)

    # N'utilisez QUE ces trois champs pour les commentaires :
    commentaire_n1 = models.TextField(blank=True, null=True)
    commentaire_n2 = models.TextField(blank=True, null=True)
    commentaire_n3 = models.TextField(blank=True, null=True)

    # DHT/models.py

class SeuilTemperature(models.Model):
    # <-- Il doit y avoir un espace vide (indentation) ici
    danger_bas = models.FloatField(default=8.0)    # Alerte Danger si inférieur à 8
    normal_bas = models.FloatField(default=10.0)   # Alerte Critique si entre 8 et 10
    normal_haut = models.FloatField(default=25.0)  # Alerte Critique si entre 25 et 27
    danger_haut = models.FloatField(default=27.0)  # Alerte Danger si supérieur à 27

    def __str__(self):
        return "Configuration des Seuils de Température"