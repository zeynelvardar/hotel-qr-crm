# ==============================================================================
# MULTI-TENANT HOTEL ISOLATION FILTER (SaaS Data Security Layer)
# Description: Automatically applies `hotel_id` scoping at the QuerySet level
# to prevent data leakage between different hotels.
# ==============================================================================

from rest_framework import filters  # Import the DRF filtering base classes


class TenantHotelFilter(filters.BaseFilterBackend):
    # Multi-tenant data isolation filter backend

    def filter_queryset(self, request, queryset, view):
        # Main method responsible for filtering the QuerySet based on the request

        user = request.user  # Retrieve the currently authenticated user

        if not user.is_authenticated:
            # Deny access if the user is not authenticated
            return queryset.none()  # Return an empty QuerySet for security

        if getattr(user, "is_superuser", False) or getattr(user, "role", "") == "SUPERADMIN":
            # Check whether the user is a superuser or a system administrator
            return queryset  # Grant unrestricted access to all records

        if getattr(user, "hotel_id", None):
            # Check whether the user is assigned to a hotel
            return queryset.filter(hotel_id=user.hotel_id)
            # Restrict records to the user's assigned hotel

        # Deny access to unauthorized accounts that do not meet any of the above conditions
        return queryset.none()