from django.core.management.base import BaseCommand
from App.models.lot_poisson import LotPoisson
from App.models.bassin_poisson import BassinPoisson
from django.db import transaction
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Nettoie les doublons dans les LotPoisson et leurs associations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Affiche les doublons sans les supprimer',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        self.stdout.write("🔍 Recherche des doublons dans les LotPoisson...")
        
        # Trouver les doublons basés sur les mêmes valeurs
        duplicates = {}
        
        for lot in LotPoisson.objects.all():
            # Créer une clé unique basée sur les champs importants
            key = (
                lot.id_poisson.id,
                lot.quantite_initiale,
                lot.date_creation,
                lot.prix_unitaire
            )
            
            if key not in duplicates:
                duplicates[key] = []
            duplicates[key].append(lot)
        
        # Filtrer seulement les groupes avec plus d'un élément
        real_duplicates = {k: v for k, v in duplicates.items() if len(v) > 1}
        
        if not real_duplicates:
            self.stdout.write(self.style.SUCCESS("✅ Aucun doublon trouvé !"))
            return
        
        self.stdout.write(f"⚠️  Trouvé {len(real_duplicates)} groupes de doublons")
        
        total_duplicates = 0
        for key, lots in real_duplicates.items():
            self.stdout.write(f"\n📦 Groupe de doublons:")
            self.stdout.write(f"   Poisson: {lots[0].id_poisson.nom_commun}")
            self.stdout.write(f"   Quantité: {lots[0].quantite_initiale}")
            self.stdout.write(f"   Date: {lots[0].date_creation}")
            self.stdout.write(f"   Prix: {lots[0].prix_unitaire}")
            self.stdout.write(f"   Nombre de doublons: {len(lots)}")
            
            # Afficher les IDs des doublons
            ids = [str(lot.id) for lot in lots]
            self.stdout.write(f"   IDs: {', '.join(ids)}")
            
            total_duplicates += len(lots) - 1  # Garder un seul, supprimer les autres
        
        self.stdout.write(f"\n📊 Total des doublons à supprimer: {total_duplicates}")
        
        if dry_run:
            self.stdout.write("🔍 Mode dry-run: Aucune suppression effectuée")
            return
        
        # Confirmation
        confirm = input("\n❓ Voulez-vous supprimer ces doublons ? (oui/non): ")
        if confirm.lower() not in ['oui', 'o', 'yes', 'y']:
            self.stdout.write("❌ Opération annulée")
            return
        
        # Supprimer les doublons
        with transaction.atomic():
            deleted_count = 0
            
            for key, lots in real_duplicates.items():
                # Garder le premier lot, supprimer les autres
                lots_to_keep = lots[0]
                lots_to_delete = lots[1:]
                
                for lot_to_delete in lots_to_delete:
                    # Vérifier s'il y a des associations BassinPoisson
                    associations = BassinPoisson.objects.filter(id_lot_poisson=lot_to_delete)
                    
                    if associations.exists():
                        self.stdout.write(f"⚠️  Lot {lot_to_delete.id} a des associations BassinPoisson:")
                        for assoc in associations:
                            self.stdout.write(f"   - Bassin {assoc.id_bassin.id} (statut: {assoc.statut})")
                        
                        # Transférer les associations vers le lot à garder
                        associations.update(id_lot_poisson=lots_to_keep)
                        self.stdout.write(f"   ✅ Associations transférées vers le lot {lots_to_keep.id}")
                    
                    # Supprimer le lot
                    lot_to_delete.delete()
                    deleted_count += 1
                    self.stdout.write(f"   🗑️  Lot {lot_to_delete.id} supprimé")
            
            self.stdout.write(self.style.SUCCESS(f"✅ {deleted_count} doublons supprimés avec succès !"))
            
            # Vérification finale
            final_count = LotPoisson.objects.count()
            self.stdout.write(f"📊 Nombre total de lots après nettoyage: {final_count}") 