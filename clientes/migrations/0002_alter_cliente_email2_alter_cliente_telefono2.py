# Generated manually because makemigrations is blocked by a missing local dependency.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clientes', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='cliente',
            name='email2',
            field=models.EmailField(blank=True, max_length=100, verbose_name='email2'),
        ),
        migrations.AlterField(
            model_name='cliente',
            name='telefono2',
            field=models.CharField(blank=True, verbose_name='telefono2'),
        ),
    ]
