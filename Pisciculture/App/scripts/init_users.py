# App/management/commands/init_users.py
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from App.models.utilisateur import Utilisateur

class Command(BaseCommand):
    help = 'Initialise les comptes utilisateurs par défaut (Admin et Utilisateur)'

    def handle(self, *args, **kwargs):
        users = [
            {'username': 'Admin', 'password': '12345678', 'role': 'admin', 'is_staff': True, 'is_active': True},
            {'username': 'Utilisateur', 'password': '12345678', 'role': 'utilisateur', 'is_staff': False, 'is_active': True},
        ]
        
        for user_data in users:
            if not Utilisateur.objects.filter(username=user_data['username']).exists():
                Utilisateur.objects.create(
                    username=user_data['username'],
                    password_hash=make_password(user_data['password']),
                    role=user_data['role'],
                    is_staff=user_data['is_staff'],
                    is_active=user_data['is_active']
                )
                self.stdout.write(self.style.SUCCESS(f"Utilisateur {user_data['username']} créé avec succès."))
            else:
                self.stdout.write(self.style.WARNING(f"Utilisateur {user_data['username']} existe déjà."))