
from django.db import models
from django.contrib.auth import get_user_model
from core_entity_django.constants.constants import StatusType
User = get_user_model()

class AssetImportBatch(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        VALIDATED = 'Validated', 'Validated'
        COMPLETED = 'Completed', 'Completed'
        FAILED = 'Failed', 'Failed'
        IMPORTED = 'Imported', 'Imported'

    batch_number = models.CharField(max_length=50, unique=True)
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=10, default='XLSX')
    template_version = models.CharField(max_length=50, blank=True, null=True) 
    total_rows = models.IntegerField(default=0)
    valid_rows = models.IntegerField(default=0)
    error_rows = models.IntegerField(default=0) 
    error_count = models.IntegerField(default=0)
    parsed_rows = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=30, choices=StatusType.choices, default=StatusType.PENDING)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True) 
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='import_batches')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'far_asset_import_batch'


# class AssetImportError(models.Model):
#     ERROR_TYPES = [
#         ('Warning', 'Warning'),
#         ('Blocking', 'Blocking'),
#     ]

#     batch = models.ForeignKey(AssetImportBatch, on_delete=models.CASCADE, related_name='errors')
#     row_number = models.IntegerField()
#     column_name = models.CharField(max_length=100)
#     error_message = models.TextField()
#     error_type = models.CharField(max_length=20, choices=ERROR_TYPES, default='Blocking')

#     class Meta:
#         db_table = 'far_asset_import_error'