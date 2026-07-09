import unittest
import os
import shutil
import tempfile
from config import save_config, load_config
from db_manager import DatabaseManager
from models.user_model import UserModel
from models.contact_model import ContactModel
from models.log_model import LogModel
from controllers.auth_controller import AuthController
from controllers.contact_controller import ContactController
from utils.validators import validate_email, validate_phone
from utils.backup_exporter import export_to_csv, import_from_csv, export_to_vcf, import_from_vcf
from utils.date_helper import to_vietnam_time

class TestValidatorsAndUtils(unittest.TestCase):
    def test_phone_validator(self):
        # Valid numbers (10 to 11 digits, optional leading +)
        self.assertTrue(validate_phone("0987654321"))
        self.assertTrue(validate_phone("+1234567890"))
        self.assertTrue(validate_phone("01234567890"))
        
        # Invalid numbers
        self.assertFalse(validate_phone("123456789")) # too short
        self.assertFalse(validate_phone("123456789012")) # too long
        self.assertFalse(validate_phone("0987abc321")) # non-numeric
        self.assertFalse(validate_phone("")) # empty

    def test_email_validator(self):
        # Valid emails
        self.assertTrue(validate_email("abc@gmail.com"))
        self.assertTrue(validate_email("john.doe@company.co.uk"))
        self.assertTrue(validate_email("")) # Optional field
        
        # Invalid emails
        self.assertFalse(validate_email("invalid-email"))
        self.assertFalse(validate_email("abc@"))
        self.assertFalse(validate_email("abc@gmail"))

    def test_password_hashing(self):
        passwd = "MySecurePassword123"
        hashed = UserModel.hash_password(passwd)
        self.assertEqual(len(hashed), 64) # SHA-256 is 64 characters in hex
        self.assertEqual(hashed, UserModel.hash_password(passwd))
        self.assertNotEqual(hashed, UserModel.hash_password("different"))

    def test_timezone_conversion(self):
        from datetime import datetime, timezone, timedelta
        # Test basic UTC string conversion (assuming naive string is UTC)
        utc_str = "2026-06-27 12:00:00"
        vietnam_str = to_vietnam_time(utc_str)
        # 12:00:00 UTC should be 19:00:00 in Vietnam Time (UTC+7)
        self.assertEqual(vietnam_str, "2026-06-27 19:00:00")

        # Test ISO string format
        iso_str = "2026-06-27T12:00:00"
        self.assertEqual(to_vietnam_time(iso_str), "2026-06-27 19:00:00")

        # Test with trailing Z (UTC)
        z_str = "2026-06-27T12:00:00Z"
        self.assertEqual(to_vietnam_time(z_str), "2026-06-27 19:00:00")

        # Test naive datetime object (assumes UTC)
        naive_dt = datetime(2026, 6, 27, 12, 0, 0)
        self.assertEqual(to_vietnam_time(naive_dt), "2026-06-27 19:00:00")

        # Test timezone-aware datetime object (e.g. UTC-5 EST)
        est_tz = timezone(timedelta(hours=-5))
        est_dt = datetime(2026, 6, 27, 7, 0, 0, tzinfo=est_tz)
        # 07:00:00 UTC-5 is 12:00:00 UTC, which is 19:00:00 UTC+7
        self.assertEqual(to_vietnam_time(est_dt), "2026-06-27 19:00:00")

        # Test fallback / invalid cases
        self.assertEqual(to_vietnam_time(""), "")
        self.assertEqual(to_vietnam_time(None), "")
        self.assertEqual(to_vietnam_time("invalid date"), "invalid date")



class TestBackupExporter(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.contacts = [
            {"fullName": "John Doe", "primaryPhone": "0123456789", "email": "john@example.com", "address": "123 St", "notes": "Friend", "groupName": "Friends"},
            {"fullName": "Jane Smith", "primaryPhone": "0987654321", "email": "", "address": "", "notes": "Work related\nImportant", "groupName": "Work"}
        ]

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_csv_export_import(self):
        filepath = os.path.join(self.temp_dir, "test.csv")
        # Export
        success, msg = export_to_csv(filepath, self.contacts)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(filepath))

        # Import
        success_import, imported = import_from_csv(filepath)
        self.assertTrue(success_import)
        self.assertEqual(len(imported), 2)
        self.assertEqual(imported[0]["fullName"], "John Doe")
        self.assertEqual(imported[0]["primaryPhone"], "0123456789")
        self.assertEqual(imported[0]["groupName"], "Friends")
        self.assertEqual(imported[1]["notes"], "Work related\nImportant")

    def test_vcf_export_import(self):
        filepath = os.path.join(self.temp_dir, "test.vcf")
        # Export
        success, msg = export_to_vcf(filepath, self.contacts)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(filepath))

        # Import
        success_import, imported = import_from_vcf(filepath)
        self.assertTrue(success_import)
        self.assertEqual(len(imported), 2)
        self.assertEqual(imported[0]["fullName"], "John Doe")
        self.assertEqual(imported[0]["primaryPhone"], "0123456789")
        self.assertEqual(imported[0]["notes"], "Friend")
        self.assertEqual(imported[1]["notes"], "Work related\nImportant")


class TestDatabaseAndMVCFlow(unittest.TestCase):
    def setUp(self):
        # Create temporary database configuration
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_contacts.db")
        
        # Override config settings in application config system
        self.orig_config = load_config()
        test_config = {
            "db_type": "sqlite",
            "sqlite": {
                "database_path": self.db_path
            }
        }
        save_config(test_config)

        # Initialize Database Manager
        self.db_manager = DatabaseManager()
        self.db_manager.initialize_database()

        # Models & Controllers
        self.user_model = UserModel(self.db_manager)
        self.contact_model = ContactModel(self.db_manager)
        self.log_model = LogModel(self.db_manager)
        
        self.auth = AuthController(self.user_model, self.log_model)
        self.contact_ctrl = ContactController(self.contact_model, self.log_model)

    def tearDown(self):
        # Restore configuration and cleanup directories
        save_config(self.orig_config)
        shutil.rmtree(self.temp_dir)

    def test_user_authentication_flow(self):
        # 1. Register first user - should automatically be Admin
        uid1, role1 = self.auth.register("Alice Admin", "alice@example.com", "0987654321", "password123")
        self.assertEqual(role1, "Admin")
        
        # 2. Register second user - should be Member
        uid2, role2 = self.auth.register("Bob Member", "bob@example.com", "0123456789", "password456")
        self.assertEqual(role2, "Member")

        # 3. Duplicate phone registration check
        with self.assertRaises(ValueError):
            self.auth.register("Clone Bob", "clone@example.com", "0123456789", "password789")

        # 4. Login Bob
        user = self.auth.login("0123456789", "password456")
        self.assertIsNotNone(user)
        self.assertEqual(self.auth.current_user["fullName"], "Bob Member")
        self.assertEqual(self.auth.current_user["role"], "Member")

        # 5. Profile Update
        self.auth.update_profile("Bob Smart", "bob.smart@example.com", "0123456789")
        self.assertEqual(self.auth.current_user["fullName"], "Bob Smart")

    def test_contact_management_and_duplicates(self):
        # Setup active user Bob
        uid, _ = self.auth.register("Bob", "bob@example.com", "0123456789", "password123")
        self.auth.login("0123456789", "password123")

        # 1. Add contact
        groups = self.contact_ctrl.get_all_groups()
        family_group = next((g for g in groups if g["groupName"] == "Family"), None)
        self.assertIsNotNone(family_group)
        
        cid1 = self.contact_ctrl.save_contact(uid, "John Doe", "0987654321", "john@doe.com", "123 Main St", "Notes test", family_group["groupId"])
        self.assertIsNotNone(cid1)

        # 2. Verify contact added
        contacts = self.contact_ctrl.get_contacts(uid)
        self.assertEqual(len(contacts), 1)
        self.assertEqual(contacts[0]["fullName"], "John Doe")
        self.assertEqual(contacts[0]["groupName"], "Family")

        # 3. Duplicate checks: Scenario 1 (Same Phone, Different Name)
        status, dup = self.contact_ctrl.pre_save_check(uid, "Clone John", "0987654321")
        self.assertEqual(status, "DUPLICATE_PHONE")
        self.assertEqual(dup["fullName"], "John Doe")

        # Resolve Scenario 1: Overwrite name
        self.contact_ctrl.overwrite_contact_name(uid, dup["contactId"], "Clone John", "0987654321")
        
        contacts_refreshed = self.contact_ctrl.get_contacts(uid)
        self.assertEqual(contacts_refreshed[0]["fullName"], "Clone John")

        # 4. Duplicate checks: Scenario 2 (Same Name, Different Phone)
        status, dup = self.contact_ctrl.pre_save_check(uid, "Clone John", "0555555555")
        self.assertEqual(status, "DUPLICATE_NAME")
        self.assertEqual(dup["primaryPhone"], "0987654321")

        # Resolve Scenario 2: Merge Contact (Appends secondary number to notes)
        self.contact_ctrl.merge_contact_phone(uid, dup["contactId"], "0555555555")
        
        contacts_refreshed = self.contact_ctrl.get_contacts(uid)
        self.assertIn("Secondary Phone: 0555555555", contacts_refreshed[0]["notes"])

    def test_admin_logging_and_statistics(self):
        # 1. Register admin and member
        admin_id, _ = self.auth.register("Alice Admin", "alice@example.com", "0987654321", "admin123")
        member_id, _ = self.auth.register("Bob Member", "bob@example.com", "0123456789", "member123")

        # 2. Add contacts to generate logs
        self.auth.login("0987654321", "admin123")
        self.contact_ctrl.save_contact(admin_id, "Test Contact", "0111222333", "", "", "", None)

        # 3. Fetch Admin Stats Dashboard
        stats = self.log_model.get_admin_stats()
        self.assertEqual(stats["total_members"], 1)
        self.assertEqual(stats["total_admins"], 1)
        self.assertEqual(stats["total_contacts"], 1)
        self.assertGreaterEqual(stats["total_logs"], 3) # Register Admin, Register Member, Add Contact

        # 4. Verify system audit logs detail
        logs = self.log_model.get_logs()
        self.assertGreaterEqual(len(logs), 3)
        self.assertEqual(logs[0]["actionType"], "ADD CONTACT")
        self.assertEqual(logs[0]["actorName"], "Alice Admin")

if __name__ == "__main__":
    unittest.main()
