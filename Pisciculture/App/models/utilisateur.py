from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.auth.hashers import make_password, check_password

class Utilisateur(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('utilisateur', 'Utilisateur'),
    ]
    
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=50, unique=True)
    password_hash = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    actif = models.BooleanField(default=True)
    date_creation = models.DateField(auto_now_add=True)
    derniere_connexion = models.DateTimeField(null=True, blank=True)

    # Champs requis pour AbstractBaseUser
    is_staff = models.BooleanField(default=False)  # Pour accéder à l'admin Django
    is_active = models.BooleanField(default=True)  # Pour activer/désactiver le compte

    class Meta:
        db_table = 'Utilisateur'

    # Champs nécessaires pour l'authentification
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['role']  # Champs requis lors de la création d'un utilisateur

    def set_password(self, raw_password):
        """Hash et sauvegarde le mot de passe"""
        self.password_hash = make_password(raw_password)
        
    def check_password(self, raw_password):
        """Vérifie le mot de passe"""
        return check_password(raw_password, self.password_hash)
        
    def __str__(self):
        return f"{self.username} ({self.role})"