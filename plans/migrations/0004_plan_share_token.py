import uuid
from django.db import migrations, models


def generate_share_tokens(apps, schema_editor):
    Plan = apps.get_model('plans', 'Plan')

    for plan in Plan.objects.filter(share_token__isnull=True):
        plan.share_token = uuid.uuid4()
        plan.save(update_fields=['share_token'])


class Migration(migrations.Migration):

    dependencies = [
        ('plans', '0003_invitation'),
    ]

    operations = [
        migrations.AddField(
            model_name='plan',
            name='share_token',
            field=models.UUIDField(
                null=True,
                editable=False
            ),
        ),
        migrations.RunPython(
            generate_share_tokens,
            migrations.RunPython.noop
        ),
        migrations.AlterField(
            model_name='plan',
            name='share_token',
            field=models.UUIDField(
                default=uuid.uuid4,
                editable=False,
                unique=True
            ),
        ),
    ]
