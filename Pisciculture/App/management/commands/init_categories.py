from django.core.management.base import BaseCommand
from App.models import CategoriesBudget

class Command(BaseCommand):
    help = 'Initialise les catégories de budget par défaut'

    def handle(self, *args, **options):
        categories = [
            # Dépenses
            {'libelle': 'Achat poissons', 'type': 'depense'},
            {'libelle': 'Achat aliments', 'type': 'depense'},
            {'libelle': 'Achat matériel', 'type': 'depense'},
            {'libelle': 'Salaires', 'type': 'depense'},
            {'libelle': 'Électricité', 'type': 'depense'},
            {'libelle': 'Eau', 'type': 'depense'},
            {'libelle': 'Maintenance', 'type': 'depense'},
            {'libelle': 'Transport', 'type': 'depense'},
            {'libelle': 'Autres dépenses', 'type': 'depense'},
            
            # Gains
            {'libelle': 'Vente poissons', 'type': 'gain'},
            {'libelle': 'Subventions', 'type': 'gain'},
            {'libelle': 'Autres revenus', 'type': 'gain'},
        ]
        
        created_count = 0
        for category_data in categories:
            category, created = CategoriesBudget.objects.get_or_create(
                libelle=category_data['libelle'],
                defaults={'type': category_data['type']}
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Catégorie créée : {category.libelle}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Catégorie existante : {category.libelle}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'{created_count} nouvelles catégories créées')
        ) 