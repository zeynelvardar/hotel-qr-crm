"""Staff model tests: constraints, clean(), save() behavior."""

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from accounts.factories import HotelFactory, StaffFactory
from accounts.models import Staff


class StaffModelTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()

    def test_save_sets_is_staff_true_for_all_roles(self):
        for role in [Staff.Role.SUPERADMIN, Staff.Role.ADMIN, Staff.Role.GUEST_RELATIONS]:
            user = StaffFactory.create(hotel=self.hotel, role=role)
            self.assertTrue(user.is_staff, f"role={role} should set is_staff=True")

    def test_clean_rejects_non_superadmin_without_hotel(self):
        user = Staff(
            username="nohotel",
            email="nohotel@example.com",
            role=Staff.Role.ADMIN,
            hotel=None,
        )
        with self.assertRaises(ValidationError) as ctx:
            user.clean()
        self.assertIn("hotel", ctx.exception.message_dict)

    def test_clean_allows_superadmin_without_hotel(self):
        user = Staff(
            username="root",
            email="root@example.com",
            role=Staff.Role.SUPERADMIN,
            hotel=None,
        )
        # Should not raise
        user.clean()

    def test_clean_rejects_duplicate_username_case_insensitive(self):
        StaffFactory.create(hotel=self.hotel, username="UniqueUser")
        user = Staff(
            username="uniqueuser",  # different case
            email="other@example.com",
            role=Staff.Role.ADMIN,
            hotel=self.hotel,
        )
        with self.assertRaises(ValidationError) as ctx:
            user.clean()
        self.assertIn("username", ctx.exception.message_dict)

    def test_clean_rejects_duplicate_email_case_insensitive(self):
        StaffFactory.create(hotel=self.hotel, email="Dup@Example.com")
        user = Staff(
            username="other",
            email="dup@example.com",  # different case
            role=Staff.Role.ADMIN,
            hotel=self.hotel,
        )
        with self.assertRaises(ValidationError) as ctx:
            user.clean()
        self.assertIn("email", ctx.exception.message_dict)

    def test_db_constraint_lower_username(self):
        StaffFactory.create(hotel=self.hotel, username="CaseTest")
        with self.assertRaises(IntegrityError):
            Staff.objects.create(
                username="casetest",
                email="casetest@example.com",
                role=Staff.Role.ADMIN,
                hotel=self.hotel,
                password="x",
            )

    def test_str_representation(self):
        user = StaffFactory.create(
            hotel=self.hotel, role=Staff.Role.ADMIN,
            first_name="John", last_name="Doe",
        )
        s = str(user)
        self.assertIn("John Doe", s)
        self.assertIn("ADMIN", s)
        self.assertIn(self.hotel.name, s)
