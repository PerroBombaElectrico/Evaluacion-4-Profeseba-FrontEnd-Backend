from django.core.management.base import BaseCommand

from inventario.seed_inventory import seed_sample_products


class Command(BaseCommand):
    help = "Agrega 30 productos variados sin duplicarlos por nombre."

    def handle(self, *args, **options):
        created_count, existing_count = seed_sample_products()

        self.stdout.write(
            self.style.SUCCESS(
                f"Inventario de muestra listo: {created_count} creados, "
                f"{existing_count} ya existentes."
            )
        )
