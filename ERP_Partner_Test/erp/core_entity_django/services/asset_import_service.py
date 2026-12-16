# import uuid

# import pandas as pd
# from django.db import transaction

# from core_entity_django.models import (
#     AssetImportBatch,
#     AssetImportError,
    
# )
# from core_entity_django.services.asset_core_services import create_asset


# class AssetImportService:

#     @staticmethod
#     @transaction.atomic
#     def validate_and_parse_file(uploaded_file, user):
#         try:
#             file_name = uploaded_file.name.lower()

#             if file_name.endswith(".csv"):
#                 df = pd.read_csv(uploaded_file)
#             elif file_name.endswith((".xlsx", ".xls")):
#                 df = pd.read_excel(uploaded_file)
#             else:
#                 raise ValueError(
#                     "Unsupported file format. Please upload CSV or Excel."
#                 )

#         except ValueError:
#             raise
#         except Exception as exc:
#             raise ValueError(f"Invalid file format: {exc}") from exc
#         df.columns = [
#             str(column).strip().lower().replace(" ", "_")
#             for column in df.columns
#         ]
#         required_columns = [
#             "asset_name",
#             "asset_class",
#             "purchase_cost",
#         ]

#         missing_columns = [
#             column for column in required_columns
#             if column not in df.columns
#         ]

#         if missing_columns:
#             raise ValueError(
#                 "Missing required columns: "
#                 + ", ".join(missing_columns)
#             )

#         batch_number = f"IMP-{uuid.uuid4().hex[:8].upper()}"

       
#         batch = AssetImportBatch.objects.create(
#             batch_number=batch_number,
#             file_name=uploaded_file.name,
#             total_rows=len(df),
#             created_by=user,
#         )
#         parsed_rows = []
#         preview_rows = []
#         error_count = 0
#         valid_rows = 0

#         for index, row in df.iterrows():
#             row_num = index + 2

#             asset_name = row.get("asset_name")
#             asset_class = row.get("asset_class")
#             purchase_cost = row.get("purchase_cost")

#             row_errors = []

#             if pd.isna(asset_name) or not str(asset_name).strip():
#                 row_errors.append((
#                     "Asset Name",
#                     "Asset name is required.",
#                     "Blocking",
#                 ))

#             if pd.isna(asset_class) or not str(asset_class).strip():
#                 row_errors.append((
#                     "Asset Class",
#                     "Asset class is required.",
#                     "Blocking",
#                 ))

#             cost = None
#             try:
#                 if pd.isna(purchase_cost):
#                     raise ValueError

#                 cost = float(purchase_cost)

#                 if cost <= 0:
#                     raise ValueError

#             except (TypeError, ValueError):
#                 row_errors.append((
#                     "Purchase Cost",
#                     "Purchase cost must be a positive number.",
#                     "Blocking",
#                 ))

#             if row_errors:
#                 error_count += 1

#                 for column_name, message, error_type in row_errors:
#                     AssetImportError.objects.create(
#                         batch=batch,
#                         row_number=row_num,
#                         column_name=column_name,
#                         error_message=message,
#                         error_type=error_type,
#                     )
#             else:
#                 valid_rows += 1

            
#             if not row_errors:
#                 parsed_row = {}

#                 for column, value in row.items():
#                     if pd.isna(value):
#                         parsed_row[column] = None
#                     elif hasattr(value, "isoformat"):
#                         parsed_row[column] = value.isoformat()
#                     elif hasattr(value, "item"):
#                         parsed_row[column] = value.item()
#                     else:
#                         parsed_row[column] = value

#                 parsed_rows.append(parsed_row)

#             preview_rows.append({
#                 "row_number": row_num,
#                 "asset_name": (
#                     None if pd.isna(asset_name) else str(asset_name)
#                 ),
#                 "asset_class": (
#                     None if pd.isna(asset_class) else str(asset_class)
#                 ),
#                 "purchase_cost": cost,
#                 "status": "Error" if row_errors else "Complete",
#                 "error_message": (
#                     row_errors[0][1] if row_errors else None
#                 ),
#                 "error_type": (
#                     row_errors[0][2] if row_errors else "None"
#                 ),
#             })

#         batch.error_count = error_count
#         batch.valid_rows = valid_rows
#         batch.error_rows = error_count
#         batch.status = "Validated"
#         batch.parsed_rows = parsed_rows
#         batch.save(update_fields=[
#             "error_count",
#             "valid_rows",
#             "error_rows",
#             "status",
#             "parsed_rows",
#         ])

#         return {
#             "batch_number": batch_number,
#             "total_rows": len(df),
#             "valid_rows": valid_rows,
#             "error_rows": error_count,
#             "error_count": error_count,
#             "preview_rows": preview_rows,
#         }


# @transaction.atomic
# def import_assets(
#     *,
#     user,
#     uploaded_file,
#     template_version,
#     source_ip=None,
#     device="",
# ):
#     result = AssetImportService.validate_and_parse_file(
#         uploaded_file=uploaded_file,
#         user=user,
#     )

#     batch = AssetImportBatch.objects.get(
#         batch_number=result["batch_number"]
#     )

#     if template_version and hasattr(batch, "template_version"):
#         batch.template_version = template_version
#         batch.save(update_fields=["template_version"])

#     return {
#         "batch": batch,
#         "created_assets": [],
#         "errors": [],
#     }


import uuid
import math

import pandas as pd
from django.db import transaction

from core_entity_django.models import (
    AssetImportBatch,
    AssetImportError,
)


class AssetImportService:
    """
    Validates all uploaded files and stores all valid rows in ONE import batch.
    Existing single-file callers remain supported through uploaded_file.
    """

    REQUIRED_COLUMNS = ("asset_name", "asset_class", "purchase_cost")

    @staticmethod
    def _is_empty(value):
        try:
            return pd.isna(value)
        except (TypeError, ValueError):
            return value is None

    @classmethod
    def _read_file(cls, uploaded_file):
        name = uploaded_file.name
        lower_name = name.lower()
        uploaded_file.seek(0)

        try:
            if lower_name.endswith(".csv"):
                df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
            elif lower_name.endswith((".xlsx", ".xls")):
                df = pd.read_excel(uploaded_file)
            else:
                raise ValueError(
                    f"Unsupported file format: {name}. Upload CSV or Excel."
                )
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Cannot read {name}: {exc}") from exc

        df.columns = [
            str(column).strip().lower().replace(" ", "_")
            for column in df.columns
        ]

        missing = [
            column for column in cls.REQUIRED_COLUMNS
            if column not in df.columns
        ]
        if missing:
            raise ValueError(
                f"{name}: missing required columns: {', '.join(missing)}"
            )
        return df

    @classmethod
    @transaction.atomic
    def validate_and_parse_files(
        cls, uploaded_files, user, template_version=None
    ):
        files = list(uploaded_files or [])
        if not files:
            raise ValueError("No files uploaded.")

       
        file_frames = [(f, cls._read_file(f)) for f in files]

        batch_number = f"IMP-{uuid.uuid4().hex[:8].upper()}"
        file_names = [f.name for f, _ in file_frames]

        batch = AssetImportBatch.objects.create(
            batch_number=batch_number,
            file_name=", ".join(file_names)[:255],
            file_type="CSV" if all(n.lower().endswith(".csv") for n in file_names) else "MIXED",
            template_version=template_version,
            source_files=file_names,
            total_rows=sum(len(df) for _, df in file_frames),
            created_by=user,
            uploaded_by=user,
        )

        parsed_rows = []
        preview_rows = []
        file_summaries = []
        total_valid = 0
        total_error_rows = 0
        total_error_count = 0
        global_row_number = 0

        for uploaded_file, df in file_frames:
            file_valid = 0
            file_error_rows = 0
            file_error_count = 0

            for index, row in df.iterrows():
                source_row_number = int(index) + 2
                global_row_number += 1
                row_errors = []

                asset_name = row.get("asset_name")
                asset_class = row.get("asset_class")
                purchase_cost = row.get("purchase_cost")

                if cls._is_empty(asset_name) or not str(asset_name).strip():
                    row_errors.append((
                        "asset_name", "REQUIRED", "Asset name is required."
                    ))

                if cls._is_empty(asset_class) or not str(asset_class).strip():
                    row_errors.append((
                        "asset_class", "REQUIRED", "Asset class is required."
                    ))

                cost = None
                try:
                    if cls._is_empty(purchase_cost):
                        raise ValueError
                    cost = float(str(purchase_cost).replace(",", "").strip())
                    if not math.isfinite(cost) or cost <= 0:
                        raise ValueError
                except (TypeError, ValueError):
                    row_errors.append((
                        "purchase_cost",
                        "INVALID_PURCHASE_COST",
                        "Purchase cost must be a positive number.",
                    ))

                for field_name, error_code, message in row_errors:
                    AssetImportError.objects.create(
                        batch=batch,
                        row_number=global_row_number,
                        field_name=field_name,
                        error_code=error_code,
                        error_message=message,
                        error_type="BLOCKING",
                        source_file=uploaded_file.name,
                    )

                if row_errors:
                    file_error_rows += 1
                    file_error_count += len(row_errors)
                    total_error_rows += 1
                    total_error_count += len(row_errors)
                else:
                    file_valid += 1
                    total_valid += 1
                    parsed_row = {}
                    for column, value in row.items():
                        if cls._is_empty(value):
                            parsed_row[column] = None
                        elif hasattr(value, "isoformat"):
                            parsed_row[column] = value.isoformat()
                        elif hasattr(value, "item"):
                            parsed_row[column] = value.item()
                        else:
                            parsed_row[column] = value
                    parsed_row["_source_file"] = uploaded_file.name
                    parsed_row["_source_row_number"] = source_row_number
                    parsed_rows.append(parsed_row)

                preview_rows.append({
                    "row_number": global_row_number,
                    "source_row_number": source_row_number,
                    "source_file": uploaded_file.name,
                    "asset_name": (
                        None if cls._is_empty(asset_name) else str(asset_name)
                    ),
                    "asset_class": (
                        None if cls._is_empty(asset_class) else str(asset_class)
                    ),
                    "purchase_cost": cost,
                    "status": "Error" if row_errors else "Complete",
                    "errors": [
                        {
                            "field": field,
                            "code": code,
                            "message": message,
                        }
                        for field, code, message in row_errors
                    ],
                    "error_message": row_errors[0][2] if row_errors else None,
                })

            file_summaries.append({
                "file_name": uploaded_file.name,
                "total_rows": len(df),
                "valid_rows": file_valid,
                "error_rows": file_error_rows,
                "error_count": file_error_count,
            })

        batch.valid_rows = total_valid
        batch.error_rows = total_error_rows
        batch.error_count = total_error_count
        batch.parsed_rows = parsed_rows
        batch.status = "VALIDATED"
        batch.save(update_fields=[
            "valid_rows", "error_rows", "error_count",
            "parsed_rows", "status",
        ])

        return {
            "batch_number": batch.batch_number,
            "status": batch.status,
            "file_count": len(file_names),
            "files": file_summaries,
            "file_names": file_names,
            "total_rows": batch.total_rows,
            "valid_rows": total_valid,
            "error_rows": total_error_rows,
            "error_count": total_error_count,
            "preview_rows": preview_rows,
        }

    @classmethod
    def validate_and_parse_file(
        cls, uploaded_file, user, template_version=None
    ):
        """Backward-compatible wrapper for the old single-file API."""
        return cls.validate_and_parse_files(
            [uploaded_file], user, template_version=template_version
        )
