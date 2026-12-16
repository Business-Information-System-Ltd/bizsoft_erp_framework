
# from django.conf import settings
# from django.db import transaction

# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from rest_framework.permissions import AllowAny, IsAuthenticated

# from erp_organization.models import LegalEntityProfile

# from core_entity_django.services.asset_import_service import (
#     AssetImportService,
# )
# from core_entity_django.models import (
#     AssetImportBatch,
#     AssetImportError,
# )
# from core_entity_django.serializers.asset_core_serializers import (
#     AssetCreateSerializer,
# )
# from core_entity_django.services.asset_core_services import create_asset


# TESTING_MODE = getattr(
#     settings,
#     "FAR_DISABLE_AUTH_FOR_TESTING",
#     False,
# )

# IMPORT_PERMISSIONS = (
#     [AllowAny] if TESTING_MODE else [IsAuthenticated]
# )


# def build_asset_payload(row):
#     entity_code = row.get("company_legal_entity")

#     # Support the existing CSV template code.
#     if entity_code == "MAIN-ENTITY":
#         entity_code = "BS002"

#     try:
#         profile = LegalEntityProfile.objects.get(
#             legal_entity_code=entity_code,
#             is_active=True,
#         )
#     except LegalEntityProfile.DoesNotExist:
#         raise ValueError(
#             f"Active legal entity not found for code: {entity_code}"
#         )
#     except LegalEntityProfile.MultipleObjectsReturned:
#         raise ValueError(
#             f"Multiple active legal entities found for code: {entity_code}"
#         )

#     if not profile.organization_unit_id:
#         raise ValueError(
#             f"Legal entity {entity_code} has no organization unit."
#         )

#     def pick(*fields):
#         return {
#             field: row[field]
#             for field in fields
#             if field in row and row[field] is not None
#         }

#     return {
#         "draft_date": row.get("draft_date"),
#         "entry_source": "IMPORT",
#         "remarks": row.get("remarks") or "",

#         "basic_info": {
#             **pick(
#                 "asset_name",
#                 "asset_description",
#                 "asset_type",
#                 "brand",
#                 "model",
#                 "serial_number",
#                 "manufacturer",
#                 "quantity",
#                 "unit_of_measure",
#             ),
#             "component_flag": (
#                 row.get("component_flag")
#                 if row.get("component_flag") is not None
#                 else False
#             ),
#         },

#         "classification": {
#             **pick(
#                 "asset_class",
#                 "asset_category",
#                 "asset_subcategory",
#                 "asset_group",
#                 "depreciation_policy_group",
#                 "useful_life",
#                 "residual_value",
#                 "depreciation_method",
#                 "tax_asset_category",
#             ),
#             "capitalization_threshold_check": (
#                 row.get("capitalization_threshold_check")
#                 if row.get("capitalization_threshold_check") is not None
#                 else False
#             ),
#         },

#         "location_info": {
#             "legal_entity_id": profile.organization_unit_id,
#             "building_floor_room": (
#                 row.get("building_floor_room") or ""
#             ),
#             "rack_space_area": row.get("rack_space_area") or "",
#             "current_physical_status": (
#                 row.get("current_physical_status") or ""
#             ),
#         },

#         "financial_info": {
#             **pick(
#                 "acquisition_date",
#                 "invoice_date",
#                 "invoice_number",
#                 "purchase_order_number",
#                 "purchase_cost",
#                 "other_directly_attributable_cost",
#                 "currency",
#                 "exchange_rate",
#                 "capitalization_date",
#                 "funding_source",
#             ),
#         },

#         "supplier_info": {},
#         "responsibility": {},
#     }


# class AssetImportValidateView(APIView):
#     permission_classes = IMPORT_PERMISSIONS

#     def post(self, request):
#         file_obj = request.FILES.get("file")

#         if not file_obj:
#             return Response(
#                 {"error": "No file uploaded."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         try:
#             user = (
#                 request.user
#                 if request.user.is_authenticated
#                 else None
#             )

#             result = AssetImportService.validate_and_parse_file(
#                 file_obj,
#                 user,
#             )

#             return Response(
#                 result,
#                 status=status.HTTP_200_OK,
#             )

#         except (ValueError, TypeError) as exc:
#             return Response(
#                 {"error": str(exc)},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )


# class AssetImportConfirmView(APIView):
#     permission_classes = IMPORT_PERMISSIONS

#     @transaction.atomic
#     def post(self, request):
#         batch_number = request.data.get("batch_number")

#         if not batch_number:
#             return Response(
#                 {"error": "Batch number is required."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         try:
#             batch = AssetImportBatch.objects.select_for_update().get(
#                 batch_number=batch_number,
#                 status="Validated",
#             )
#         except AssetImportBatch.DoesNotExist:
#             return Response(
#                 {"error": "Invalid or unvalidated batch."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         if AssetImportError.objects.filter(
#             batch=batch,
#             error_type="Blocking",
#         ).exists():
#             return Response(
#                 {
#                     "error": "Batch contains blocking errors.",
#                     "batch_number": batch.batch_number,
#                 },
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         if not batch.parsed_rows:
#             return Response(
#                 {"error": "No validated rows available to import."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         user = (
#             request.user
#             if request.user.is_authenticated
#             else None
#         )

#         created_ids = []

#         for row in batch.parsed_rows:
#             payload = build_asset_payload(row)

#             serializer = AssetCreateSerializer(data=payload)
#             serializer.is_valid(raise_exception=True)

#             asset = create_asset(
#                 user=user,
#                 validated_data=serializer.validated_data,
#                 source_ip=request.META.get("REMOTE_ADDR"),
#                 device=request.META.get("HTTP_USER_AGENT", ""),
#                 batch_number=batch.batch_number,
#             )

#             created_ids.append(asset.pk)

#         batch.status = "Imported"
#         batch.save(update_fields=["status"])

#         return Response(
#             {
#                 "success": True,
#                 "message": "Assets imported successfully.",
#                 "batch_number": batch.batch_number,
#                 "created_count": len(created_ids),
#                 "asset_ids": created_ids,
#             },
#             status=status.HTTP_201_CREATED,
#         )

from django.conf import settings
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from erp_organization.models import LegalEntityProfile

from core_entity_django.services.asset_import_service import AssetImportService
from core_entity_django.models import AssetImportBatch, AssetImportError
from core_entity_django.serializers.asset_core_serializers import AssetCreateSerializer
from core_entity_django.services.asset_core_services import create_asset


TESTING_MODE = getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
IMPORT_PERMISSIONS = [AllowAny] if TESTING_MODE else [IsAuthenticated]


def build_asset_payload(row):
    entity_code = row.get("company_legal_entity")

    if entity_code == "MAIN-ENTITY":
        entity_code = "BS002"

    try:
        profile = LegalEntityProfile.objects.get(
            legal_entity_code=entity_code,
            is_active=True,
        )
    except LegalEntityProfile.DoesNotExist:
        raise ValueError(
            f"Active legal entity not found for code: {entity_code}"
        )
    except LegalEntityProfile.MultipleObjectsReturned:
        raise ValueError(
            f"Multiple active legal entities found for code: {entity_code}"
        )

    if not profile.organization_unit_id:
        raise ValueError(
            f"Legal entity {entity_code} has no organization unit."
        )

    def pick(*fields):
        return {
            field: row[field]
            for field in fields
            if field in row and row[field] is not None
        }

    return {
        "draft_date": row.get("draft_date"),
        "entry_source": "IMPORT",
        "remarks": row.get("remarks") or "",

        "basic_info": {
            **pick(
                "asset_name",
                "asset_description",
                "asset_type",
                "brand",
                "model",
                "serial_number",
                "manufacturer",
                "quantity",
                "unit_of_measure",
            ),
            "component_flag": (
                row.get("component_flag")
                if row.get("component_flag") is not None
                else False
            ),
        },

        "classification": {
            **pick(
                "asset_class",
                "asset_category",
                "asset_subcategory",
                "asset_group",
                "depreciation_policy_group",
                "useful_life",
                "residual_value",
                "depreciation_method",
                "tax_asset_category",
            ),
            "capitalization_threshold_check": (
                row.get("capitalization_threshold_check")
                if row.get("capitalization_threshold_check") is not None
                else False
            ),
        },

        "location_info": {
            "legal_entity_id": profile.organization_unit_id,
            "building_floor_room": (
                row.get("building_floor_room") or ""
            ),
            "rack_space_area": row.get("rack_space_area") or "",
            "current_physical_status": (
                row.get("current_physical_status") or ""
            ),
        },

        "financial_info": {
            **pick(
                "acquisition_date",
                "invoice_date",
                "invoice_number",
                "purchase_order_number",
                "purchase_cost",
                "other_directly_attributable_cost",
                "currency",
                "exchange_rate",
                "capitalization_date",
                "funding_source",
            ),
        },

        "supplier_info": {},
        "responsibility": {},
    }



class AssetImportValidateView(APIView):
    permission_classes = IMPORT_PERMISSIONS

    def post(self, request):
        
        uploaded_files = request.FILES.getlist("files")
        if not uploaded_files:
            single_file = request.FILES.get("file")
            if single_file:
                uploaded_files = [single_file]

        if not uploaded_files:
            return Response(
                {"error": "No files uploaded. Use multipart field 'files'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = request.user if request.user.is_authenticated else None
            result = AssetImportService.validate_and_parse_files(
                uploaded_files=uploaded_files,
                user=user,
                template_version=request.data.get("template_version"),
            )
            return Response(result, status=status.HTTP_200_OK)
        except (ValueError, TypeError) as exc:
            return Response(
                {"error": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class AssetImportConfirmView(APIView):
    permission_classes = IMPORT_PERMISSIONS

    @transaction.atomic
    def post(self, request):
        batch_number = request.data.get("batch_number")
        if not batch_number:
            return Response(
                {"error": "Batch number is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            batch = AssetImportBatch.objects.select_for_update().get(
                batch_number=batch_number,
                status="VALIDATED",
            )
        except AssetImportBatch.DoesNotExist:
            return Response(
                {"error": "Invalid or unvalidated batch."},
                status=status.HTTP_404_NOT_FOUND,
            )

        blocking_errors = AssetImportError.objects.filter(
            batch=batch,
            error_type="BLOCKING",
        )
        if blocking_errors.exists():
            return Response(
                {
                    "error": "Batch contains blocking errors. Correct the CSV files and validate again.",
                    "batch_number": batch.batch_number,
                    "error_rows": batch.error_rows,
                    "error_count": batch.error_count,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not batch.parsed_rows:
            return Response(
                {"error": "No validated rows available to import."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = request.user if request.user.is_authenticated else None
        created_ids = []

        
        for row in batch.parsed_rows:
            payload = build_asset_payload(row)
            serializer = AssetCreateSerializer(data=payload)
            serializer.is_valid(raise_exception=True)

            asset = create_asset(
                user=user,
                validated_data=serializer.validated_data,
                source_ip=request.META.get("REMOTE_ADDR"),
                device=request.META.get("HTTP_USER_AGENT", ""),
                batch_number=batch.batch_number,
            )
            created_ids.append(asset.pk)

        batch.status = "IMPORTED"
        batch.save(update_fields=["status"])

        return Response(
            {
                "success": True,
                "message": "All files in the batch were imported successfully.",
                "batch_number": batch.batch_number,
                "file_count": len(batch.source_files or []),
                "created_count": len(created_ids),
                "asset_ids": created_ids,
            },
            status=status.HTTP_201_CREATED,
        )
