# from django.core.exceptions import ValidationError

# from rest_framework import status
# from rest_framework.parsers import (
#     JSONParser,
#     MultiPartParser,
#     FormParser,
# )
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.response import Response
# from rest_framework.views import APIView

# from django.conf import settings
# from rest_framework.permissions import AllowAny
# from core_entity_django.application_policies.asset_core_policy import (
#     require_permission,
# )
# from django.contrib.auth import get_user_model
# from django.core.exceptions import PermissionDenied
# from django.conf import settings

# from core_entity_django.models import AssetCore

# from core_entity_django.selectors.asset_core_selectors import (
#     get_asset,
#     list_draft_assets,
#     get_capitalization_candidates,
# )

# from core_entity_django.serializers.asset_core_serializers import (
#     AssetCoreSerializer,
#     AssetCreateSerializer,
#     AssetUpdateSerializer,
#     DeleteAssetSerializer,
#     BulkAssetSerializer,
#     BulkDeleteSerializer,
#     BulkCapitalizeSerializer,
#     ApprovalActionSerializer,
#     AssetDocumentSerializer,
#     ImportAssetSerializer,
#     WipTransferSerializer,
# )

# from core_entity_django.services.asset_core_services import (
#     create_asset,
#     update_asset,
#     validate_asset,
#     delete_asset,
#     capitalize_asset,
# )

# from core_entity_django.services.asset_bulk_service import (
#     bulk_validate,
#     bulk_delete,
# )

# from core_entity_django.services.asset_approval_service import (
#     generate_approval_pdf,
#     generate_bulk_approval_pdf,
# )

# from core_entity_django.services.asset_approval_action_service import (
#     approval_action,
# )

# # from core_entity_django.services.asset_import_service import (
# #     import_assets,
# # )

# from core_entity_django.services.wip_transfer_service import (
#     transfer_wip_to_assets,
# )

# from core_entity_django.services.asset_export_service import (
#     export_xlsx,
#     export_pdf,
# )
# from django.contrib.auth import get_user_model

# User = get_user_model()


# def _request_context(request):
#     forwarded = request.META.get(
#         "HTTP_X_FORWARDED_FOR"
#     )

#     source_ip = (
#         forwarded.split(",")[0].strip()
#         if forwarded
#         else request.META.get("REMOTE_ADDR")
#     )

#     device = request.META.get(
#         "HTTP_USER_AGENT",
#         "",
#     )

#     return source_ip, device
# User = get_user_model()


# def get_actor_user(request):

#     if request.user.is_authenticated:
#         return request.user

#     if getattr(
#         settings,
#         "FAR_DISABLE_AUTH_FOR_TESTING",
#         False,
#     ):
#         return User.objects.get(
#             username="system"
#         )

#     raise PermissionDenied(
#         "Authentication is required."
#     )

# class AssetListCreateView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )
    
    
#     def get(self, request):

#         require_permission(
#             request.user,
#             "view",
#         )

#         filters = {
#             "draft_date_from": request.query_params.get(
#                 "draft_date_from"
#             ),
#             "draft_date_to": request.query_params.get(
#                 "draft_date_to"
#             ),
#             "acquisition_date_from": request.query_params.get(
#                 "acquisition_date_from"
#             ),
#             "acquisition_date_to": request.query_params.get(
#                 "acquisition_date_to"
#             ),
#             "asset_class": request.query_params.get(
#                 "asset_class"
#             ),
#             "asset_category": request.query_params.get(
#                 "asset_category"
#             ),
#             "asset_type": request.query_params.get(
#                 "asset_type"
#             ),
#             "source": request.query_params.get(
#                 "source"
#             ),
#             "company": request.query_params.get(
#                 "company"
#             ),
#             "branch": request.query_params.get(
#                 "branch"
#             ),
#             "department": request.query_params.get(
#                 "department"
#             ),
#             "supplier": request.query_params.get(
#                 "supplier"
#             ),
#             "validation_status": request.query_params.get(
#                 "validation_status"
#             ),
#             "capitalization_eligible": (
#                 request.query_params.get(
#                     "capitalization_eligible"
#                 )
#             ),
#             "prepared_by": request.query_params.get(
#                 "prepared_by"
#             ),
#             "import_batch": request.query_params.get(
#                 "import_batch"
#             ),
#             "wip_reference": request.query_params.get(
#                 "wip_reference"
#             ),
#             "keyword": request.query_params.get(
#                 "keyword"
#             ),
#         }

#         if (
#             filters["capitalization_eligible"]
#             in (None, "")
#         ):
#             filters["capitalization_eligible"] = None
#         else:
#             filters["capitalization_eligible"] = (
#                 filters["capitalization_eligible"].lower()
#                 == "true"
#             )

#         filters = {
#             key: value
#             for key, value in filters.items()
#             if value not in (
#                 None,
#                 "",
#             )
#         }

#         queryset = list_draft_assets(
#             filters
#         )

#         return Response(
#             AssetCoreSerializer(
#                 queryset,
#                 many=True,
#             ).data
#         )

    
#     def post(self, request, *args, **kwargs):

#         serializer = AssetCreateSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)

#         source_ip, device = _request_context(request)

#         if request.user.is_authenticated:
#             user = request.user
#         else:
#             user = User.objects.get(username="system")

#         asset = create_asset(
#             user=user,
#             validated_data=serializer.validated_data,
#             source_ip=source_ip,
#             device=device,
#         )

#         return Response(
#             AssetCoreSerializer(asset).data,
#             status=status.HTTP_201_CREATED
#         )


# class AssetDetailView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def get(self, request, pk):

#         require_permission(
#             request.user,
#             "view",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         return Response(
#             AssetCoreSerializer(asset).data
#         )

#     def put(self, request, pk):
#         return self._update(request, pk)

#     def patch(self, request, pk):
#         return self._update(request, pk)

#     def _update(self, request, pk):

#         require_permission(
#             request.user,
#             "edit",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         serializer = AssetUpdateSerializer(
#             data=request.data,
#             partial=True,
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         source_ip, device = _request_context(
#             request
#         )

#         try:
#             user = get_actor_user(request)

#             asset = update_asset(
#                 asset=asset,
#                 user=user,
#                 validated_data=serializer.validated_data,
#                 source_ip=source_ip,
#                 device=device,
#             )

#         except ValidationError as exc:
#             return Response(
#                 {"detail": exc.messages},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         return Response(
#             AssetCoreSerializer(asset).data
#         )

#     def delete(self, request, pk):

#         require_permission(
#             request.user,
#             "delete",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         serializer = DeleteAssetSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         source_ip, device = _request_context(
#             request
#         )

#         try:
#             delete_asset(
#                 asset=asset,
#                 user=request.user,
#                 reason=serializer.validated_data["reason"],
#                 source_ip=source_ip,
#                 device=device,
#             )

#         except ValidationError as exc:
#             return Response(
#                 {"detail": exc.messages},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         return Response({
#             "detail": (
#                 "Draft asset deleted successfully."
#             )
#         })


# class AssetValidateView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]
#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def post(self, request, pk):

#         require_permission(
#             request.user,
#             "validate",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         source_ip, device = _request_context(
#             request
#         )

#         try:
#             result = validate_asset(
#                 asset=asset,
#                 user=request.user,
#                 source_ip=source_ip,
#                 device=device,
#             )

#         except ValidationError as exc:
#             return Response(
#                 {"detail": exc.messages},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         return Response({
#             "asset": AssetCoreSerializer(
#                 result["asset"]
#             ).data,
#             "errors": result["errors"],
#             "warnings": result["warnings"],
#         })


# class BulkValidateView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]
#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def post(self, request):

#         require_permission(
#             request.user,
#             "bulk_validate",
#         )

#         serializer = BulkAssetSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         assets = list_draft_assets().filter(
#             id__in=serializer.validated_data[
#                 "asset_ids"
#             ]
#         )

#         source_ip, device = _request_context(
#             request
#         )

#         results = bulk_validate(
#             assets=assets,
#             user=request.user,
#             source_ip=source_ip,
#             device=device,
#         )

#         return Response({
#             "results": results
#         })


# class AssetCapitalizeView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]
#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def post(self, request, pk):

#         require_permission(
#             request.user,
#             "capitalize",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         source_ip, device = _request_context(
#             request
#         )

#         try:
#             capitalization = capitalize_asset(
#                 asset=asset,
#                 user=request.user,
#                 source_ip=source_ip,
#                 device=device,
#             )

#         except ValidationError as exc:
#             return Response(
#                 {"detail": exc.messages},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         return Response({
#             "detail": (
#                 "Asset has been capitalized successfully."
#             ),
#             "transaction_reference": (
#                 capitalization.transaction_reference
#             ),
#             "asset_id": capitalization.asset_id,
#         })


# class BulkCapitalizeView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#             [AllowAny]
#             if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#             else [IsAuthenticated]
#         )

#     def post(self, request):

#         require_permission(
#             request.user,
#             "bulk_capitalize",
#         )

#         serializer = BulkCapitalizeSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         assets = get_capitalization_candidates(
#             serializer.validated_data["asset_ids"]
#         )

#         source_ip, device = _request_context(
#             request
#         )

#         results = []

#         for asset in assets:

#             try:

#                 capitalization = capitalize_asset(
#                     asset=asset,
#                     user=request.user,
#                     source_ip=source_ip,
#                     device=device,
#                 )

#                 results.append({
#                     "asset_id": asset.id,
#                     "status": "CAPITALIZED",
#                     "transaction_reference": (
#                         capitalization.transaction_reference
#                     ),
#                 })

#             except ValidationError as exc:

#                 results.append({
#                     "asset_id": asset.id,
#                     "status": "ERROR",
#                     "errors": exc.messages,
#                 })

#         return Response({
#             "results": results
#         })


# class BulkDeleteView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def post(self, request):

#         require_permission(
#             request.user,
#             "bulk_delete",
#         )

#         serializer = BulkDeleteSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         assets = list_draft_assets().filter(
#             id__in=serializer.validated_data[
#                 "asset_ids"
#             ]
#         )

#         source_ip, device = _request_context(
#             request
#         )

#         results = bulk_delete(
#             assets=assets,
#             user=request.user,
#             reason=serializer.validated_data["reason"],
#             source_ip=source_ip,
#             device=device,
#         )

#         return Response({
#             "results": results
#         })


# class AssetApprovalPdfView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def get(self, request, pk):

#         require_permission(
#             request.user,
#             "print",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         source_ip, device = _request_context(
#             request
#         )

#         return generate_approval_pdf(
#             asset=asset,
#             user=request.user,
#             source_ip=source_ip,
#             device=device,
#         )


# class BulkApprovalPdfView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def post(self, request):

#         require_permission(
#             request.user,
#             "print",
#         )

#         serializer = BulkAssetSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         assets = list_draft_assets().filter(
#             id__in=serializer.validated_data[
#                 "asset_ids"
#             ]
#         )

#         source_ip, device = _request_context(
#             request
#         )

#         return generate_bulk_approval_pdf(
#             assets=assets,
#             user=request.user,
#             source_ip=source_ip,
#             device=device,
#         )


# class AssetApprovalActionView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def post(self, request, pk):

#         require_permission(
#             request.user,
#             "approve",
#         )

#         serializer = ApprovalActionSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         source_ip, device = _request_context(
#             request
#         )

#         try:
#             asset = approval_action(
#                 asset=asset,
#                 user=request.user,
#                 action=serializer.validated_data["action"],
#                 reason=serializer.validated_data.get(
#                     "reason",
#                     "",
#                 ),
#                 source_ip=source_ip,
#                 device=device,
#             )

#         except ValidationError as exc:
#             return Response(
#                 {"detail": exc.messages},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         return Response(
#             AssetCoreSerializer(asset).data
#         )


# class AssetDocumentListCreateView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     parser_classes = [
#         MultiPartParser,
#         FormParser,
#     ]

#     def get(self, request, pk):

#         require_permission(
#             request.user,
#             "view",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         return Response(
#             AssetDocumentSerializer(
#                 asset.documents.all(),
#                 many=True,
#             ).data
#         )

#     def post(self, request, pk):

#         require_permission(
#             request.user,
#             "edit",
#         )

#         asset = get_asset(pk)

#         if not asset:
#             return Response(
#                 {"detail": "Asset not found."},
#                 status=status.HTTP_404_NOT_FOUND,
#             )

#         serializer = AssetDocumentSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         document = serializer.save(
#             asset=asset,
#             uploaded_by=request.user,
#         )

#         return Response(
#             AssetDocumentSerializer(document).data,
#             status=status.HTTP_201_CREATED,
#         )


# class AssetImportView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     parser_classes = [
#         MultiPartParser,
#         FormParser,
#     ]

#     def post(self, request):

#         if not request.user.is_authenticated:
#             return Response(
#                 {"detail": "Authentication required."},
#                 status=status.HTTP_401_UNAUTHORIZED,
#             )

#         require_permission(
#             request.user,
#             "create",
#         )

#         serializer = AssetCreateSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         source_ip, device = _request_context(request)

#         asset = create_asset(
#             user=request.user,
#             validated_data=serializer.validated_data,
#             source_ip=source_ip,
#             device=device,
#         )

#         return Response(
#             AssetCoreSerializer(asset).data,
#             status=status.HTTP_201_CREATED,
#         )


# class WipTransferView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def post(self, request):

#         require_permission(
#             request.user,
#             "wip_transfer",
#         )

#         serializer = WipTransferSerializer(
#             data=request.data
#         )

#         serializer.is_valid(
#             raise_exception=True
#         )

#         source_ip, device = _request_context(
#             request
#         )

#         try:
#             result = transfer_wip_to_assets(
#                 user=request.user,
#                 validated_data=serializer.validated_data,
#                 source_ip=source_ip,
#                 device=device,
#             )

#         except ValidationError as exc:
#             return Response(
#                 {"detail": exc.messages},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         return Response({
#             "created_asset_ids": [
#                 asset.id
#                 for asset in result["assets"]
#             ],
#             "total_allocated": str(
#                 result["total_allocated"]
#             ),
#             "remaining_balance": str(
#                 result["remaining_balance"]
#             ),
#         }, status=status.HTTP_201_CREATED)


# class AssetExportView(APIView):

#     # permission_classes = [
#     #     IsAuthenticated
#     # ]

#     permission_classes = (
#         [AllowAny]
#         if getattr(settings, "FAR_DISABLE_AUTH_FOR_TESTING", False)
#         else [IsAuthenticated]
#     )

#     def get(self, request):

#         require_permission(
#             request.user,
#             "export",
#         )

#         filters = {
#             key: request.query_params.get(key)
#             for key in [
#                 "draft_date_from",
#                 "draft_date_to",
#                 "acquisition_date_from",
#                 "acquisition_date_to",
#                 "asset_class",
#                 "asset_category",
#                 "asset_type",
#                 "source",
#                 "company",
#                 "branch",
#                 "department",
#                 "supplier",
#                 "validation_status",
#                 "keyword",
#             ]
#         }

#         filters = {
#             key: value
#             for key, value in filters.items()
#             if value not in (None, "")
#         }

#         queryset = list_draft_assets(
#             filters
#         )

#         export_format = request.query_params.get(
#             "format",
#             "xlsx",
#         ).lower()

#         if export_format == "pdf":
#             return export_pdf(queryset)

#         return export_xlsx(queryset)


from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from core_entity_django.constants.constants import (
    ActionType,
    SourceType,
    LifecycleStatus,
    ValidationStatus,
    ApprovalStatus,
)
from core_entity_django.models import (
    AssetCore,
    AssetBasicInfo,
    AssetClassification,
    AssetLocationInfo,
    AssetFinancialInfo,
    AssetSupplierAcquisition,
    AssetResponsibility,
    AssetAuditLog,
    CapitalizationTransaction,
)
from core_entity_django.domain_policies.asset_core_domain_policy import (
    validate_draft_editable,
    validate_draft_deletable,
    validate_capitalization_eligibility,
    validate_positive_quantity,
    validate_positive_cost,
    validate_useful_life,
    validate_warranty_dates,
)
from core_entity_django.repositories.asset_core_repository import (
    AssetRepository,
)


def _snapshot(asset):
    data = {
        "id": asset.id,
        "draft_asset_number": asset.draft_asset_number,
        "asset_code": asset.asset_code,
        "component_asset": asset.component_asset,
        "parent_asset_id": asset.parent_asset_id,
        "lifecycle_status": asset.lifecycle_status,
        "validation_status": asset.validation_status,
        "capitalization_eligible": asset.capitalization_eligible,
        "approval_status": asset.approval_status,
        "is_deleted": asset.is_deleted,
    }

    if hasattr(asset, "basic_info"):
        data["asset_name"] = asset.basic_info.asset_name
        data["serial_number"] = asset.basic_info.serial_number
        data["quantity"] = str(asset.basic_info.quantity)

    if hasattr(asset, "financial_info"):
        data["purchase_cost"] = str(
            asset.financial_info.purchase_cost
        )
        data["total_capitalizable_cost"] = str(
            asset.financial_info.total_capitalizable_cost
        )

    return data


def _audit(
    *,
    asset,
    user,
    action_type,
    old_value=None,
    new_value=None,
    reason="",
    batch_number="",
    source_ip=None,
    device="",
):
    AssetAuditLog.objects.create(
        asset=asset,
        action_type=action_type,
        user=user,
        old_value=old_value,
        new_value=new_value,
        reason=reason,
        batch_number=batch_number,
        source_ip=source_ip,
        device=device,
    )


def _calculate_totals(financial):
    purchase_cost = (
        Decimal(str(financial.purchase_cost))
        if financial.purchase_cost is not None
        else Decimal("0.00")
    )

    other_cost = (
        Decimal(str(financial.other_directly_attributable_cost))
        if financial.other_directly_attributable_cost is not None
        else Decimal("0.00")
    )

    financial.total_capitalizable_cost = purchase_cost + other_cost

    if financial.exchange_rate is not None:
        exchange_rate = Decimal(str(financial.exchange_rate))
        financial.functional_currency_amount = (
            financial.total_capitalizable_cost * exchange_rate
        )
    else:
        financial.functional_currency_amount = None

    return financial


def _validate_asset_data(asset):
    errors = []
    warnings = []

    if not hasattr(asset, "basic_info"):
        errors.append("Basic asset information is required.")
    else:
        basic = asset.basic_info

        if not basic.asset_name:
            errors.append("Asset name is required.")

        if not basic.asset_type:
            errors.append("Asset type is required.")

        if not basic.unit_of_measure:
            errors.append("Unit of measure is required.")

        try:
            validate_positive_quantity(basic.quantity)
        except ValidationError as exc:
            errors.extend(exc.messages)

    if not hasattr(asset, "classification"):
        errors.append("Classification information is required.")
    else:
        classification = asset.classification

        if not classification.asset_class:
            errors.append("Asset class is required.")

        if not classification.asset_category:
            errors.append("Asset category is required.")

        try:
            validate_useful_life(classification.useful_life)
        except ValidationError as exc:
            errors.extend(exc.messages)

        if (
            classification.depreciation_policy_group
            and not classification.useful_life
        ):
            errors.append("Useful life is required for depreciable asset.")

        if (
            classification.depreciation_policy_group
            and not classification.depreciation_method
        ):
            errors.append("Depreciation method is required.")

    if not hasattr(asset, "location_info"):
        errors.append("Location information is required.")
    elif not asset.location_info.legal_entity_id:
        errors.append("Company/legal entity is required.")

    if not hasattr(asset, "financial_info"):
        errors.append("Financial information is required.")
    else:
        financial = asset.financial_info

        if not financial.currency:
            errors.append("Currency is required.")

        try:
            validate_positive_cost(financial.purchase_cost)
        except ValidationError as exc:
            errors.extend(exc.messages)

        try:
            if (
                financial.other_directly_attributable_cost
                and financial.other_directly_attributable_cost < 0
            ):
                raise ValidationError(
                    "Other directly attributable cost cannot be negative."
                )
        except ValidationError as exc:
            errors.extend(exc.messages)

        if (
            financial.exchange_rate is not None
            and financial.exchange_rate <= 0
        ):
            errors.append("Exchange rate must be greater than zero.")

        if not financial.capitalization_date:
            warnings.append("Capitalization date has not been entered.")

        if not financial.gl_asset_account_id:
            warnings.append("GL asset account has not been entered.")

    if not hasattr(asset, "responsibility"):
        errors.append("Responsibility information is required.")

    if hasattr(asset, "supplier_info"):
        try:
            validate_warranty_dates(
                asset.supplier_info.warranty_start_date,
                asset.supplier_info.warranty_end_date,
            )
        except ValidationError as exc:
            errors.extend(exc.messages)

    if (
        hasattr(asset, "basic_info")
        and asset.basic_info.serial_number
    ):
        duplicate = (
            AssetBasicInfo.objects
            .filter(serial_number=asset.basic_info.serial_number)
            .exclude(asset_id=asset.id)
            .exists()
        )

        if duplicate:
            errors.append("Duplicate serial number exists.")

    return errors, warnings


@transaction.atomic
def create_asset(
    *,
    user,
    validated_data,
    source_ip=None,
    device="",
    batch_number="",
):
    asset = AssetRepository.create_core(
        user=user,
        draft_date=validated_data["draft_date"],
        entry_source=validated_data.get(
            "entry_source",
            SourceType.MANUAL,
        ),
    )

    parent_asset = validated_data.get("parent_asset")
    asset.parent_asset = parent_asset
    asset.component_asset = validated_data.get(
        "component_asset",
        parent_asset is not None,
    )
    asset.asset_code = validated_data.get("asset_code")
    asset.remarks = validated_data.get("remarks", "")

    asset.save(
        update_fields=[
            "component_asset",
            "asset_code",
            "parent_asset",
            "remarks",
            "last_updated_date",
        ]
    )

    AssetBasicInfo.objects.create(
        asset=asset,
        **validated_data["basic_info"],
    )

    AssetClassification.objects.create(
        asset=asset,
        **validated_data["classification"],
    )

    AssetLocationInfo.objects.create(
        asset=asset,
        **validated_data["location_info"],
    )

    financial = AssetFinancialInfo.objects.create(
        asset=asset,
        **validated_data["financial_info"],
    )

    _calculate_totals(financial)
    financial.save()

    AssetSupplierAcquisition.objects.create(
        asset=asset,
        **validated_data.get("supplier_info", {}),
    )

    AssetResponsibility.objects.create(
        asset=asset,
        **validated_data.get("responsibility", {}),
    )

    _audit(
        asset=asset,
        user=user,
        action_type=ActionType.CREATE,
        new_value=_snapshot(asset),
        batch_number=batch_number,
        source_ip=source_ip,
        device=device,
    )

    return asset


@transaction.atomic
def update_asset(
    *,
    asset,
    user,
    validated_data,
    source_ip=None,
    device="",
):
    validate_draft_editable(asset)

    old_value = _snapshot(asset)

    if "draft_date" in validated_data:
        asset.draft_date = validated_data["draft_date"]

    if "asset_code" in validated_data:
        asset.asset_code = validated_data["asset_code"]

    if "parent_asset" in validated_data:
        asset.parent_asset = validated_data["parent_asset"]
        if "component_asset" not in validated_data:
            asset.component_asset = validated_data["parent_asset"] is not None

    if "component_asset" in validated_data:
        asset.component_asset = validated_data["component_asset"]

    if "remarks" in validated_data:
        asset.remarks = validated_data["remarks"]

    relation_map = {
        "basic_info": "basic_info",
        "classification": "classification",
        "location_info": "location_info",
        "financial_info": "financial_info",
        "supplier_info": "supplier_info",
        "responsibility": "responsibility",
    }

    for field_name, values in validated_data.items():
        relation_name = relation_map.get(field_name)

        if not relation_name:
            continue

        related = getattr(asset, relation_name, None)

        if related is None:
            continue

        for key, value in values.items():
            if key in (
                "total_capitalizable_cost",
                "functional_currency_amount",
            ):
                continue

            setattr(related, key, value)

        if field_name == "financial_info":
            _calculate_totals(related)

        related.save()

    asset.validation_status = ValidationStatus.INCOMPLETE
    asset.capitalization_eligible = False
    asset.approval_status = ApprovalStatus.NOT_SUBMITTED
    asset.last_updated_by = user

    asset.save()

    _audit(
        asset=asset,
        user=user,
        action_type=AssetAuditLog.ActionType.EDIT,
        old_value=old_value,
        new_value=_snapshot(asset),
        source_ip=source_ip,
        device=device,
    )

    return asset


@transaction.atomic
def validate_asset(
    *,
    asset,
    user,
    source_ip=None,
    device="",
):
    if asset.is_deleted:
        raise ValidationError("Deleted asset cannot be validated.")

    errors, warnings = _validate_asset_data(asset)

    if errors:
        asset.validation_status = ValidationStatus.ERROR
        asset.capitalization_eligible = False
    elif warnings:
        asset.validation_status = ValidationStatus.WARNING
        asset.capitalization_eligible = True
    else:
        asset.validation_status = ValidationStatus.COMPLETE
        asset.capitalization_eligible = True

    asset.last_updated_by = user

    asset.save(
        update_fields=[
            "validation_status",
            "capitalization_eligible",
            "last_updated_by",
            "last_updated_date",
        ]
    )

    _audit(
        asset=asset,
        user=user,
        action_type=AssetAuditLog.ActionType.VALIDATE,
        new_value={
            "validation_status": asset.validation_status,
            "capitalization_eligible": asset.capitalization_eligible,
            "errors": errors,
            "warnings": warnings,
        },
        source_ip=source_ip,
        device=device,
    )

    return {
        "asset": asset,
        "errors": errors,
        "warnings": warnings,
    }


@transaction.atomic
def delete_asset(
    *,
    asset,
    user,
    reason,
    source_ip=None,
    device="",
):
    validate_draft_deletable(asset)

    old_value = _snapshot(asset)

    AssetRepository.soft_delete(
        asset,
        user=user,
        reason=reason,
    )

    _audit(
        asset=asset,
        user=user,
        action_type=AssetAuditLog.ActionType.DELETE,
        old_value=old_value,
        new_value={
            "is_deleted": True,
            "deletion_reason": reason,
        },
        reason=reason,
        source_ip=source_ip,
        device=device,
    )

    return asset


@transaction.atomic
def capitalize_asset(
    *,
    asset,
    user,
    source_ip=None,
    device="",
):
    validate_capitalization_eligibility(asset)

    financial = asset.financial_info

    if not asset.asset_code:
        asset.asset_code = AssetRepository.generate_asset_code()

    transaction_reference = f"CAP-{asset.draft_asset_number}"

    capitalization = CapitalizationTransaction.objects.create(
        asset=asset,
        capitalization_date=financial.capitalization_date,
        amount=financial.total_capitalizable_cost,
        currency=financial.currency,
        gl_asset_account=financial.gl_asset_account,
        transaction_reference=transaction_reference,
        capitalized_by=user,
    )

    old_value = _snapshot(asset)

    asset.lifecycle_status = LifecycleStatus.CAPITALIZED
    asset.capitalization_eligible = False
    asset.last_updated_by = user

    asset.save()

    _audit(
        asset=asset,
        user=user,
        action_type=AssetAuditLog.ActionType.CAPITALIZE,
        old_value=old_value,
        new_value=_snapshot(asset),
        source_ip=source_ip,
        device=device,
    )

    return capitalization
