from models.contact_model import ContactModel
from models.log_model import LogModel
from utils.validators import validate_email, validate_phone
from utils.backup_exporter import export_to_csv, import_from_csv, export_to_vcf, import_from_vcf
import os

class ContactController:
    def __init__(self, contact_model: ContactModel, log_model: LogModel):
        self.contact_model = contact_model
        self.log_model = log_model

    def validate_contact_inputs(self, fullName, primaryPhone, email):
        """Validates standard inputs. Raises ValueError if invalid."""
        fullName = fullName.strip()
        primaryPhone = primaryPhone.strip()
        email = email.strip() if email else ""

        if not fullName:
            raise ValueError("Full Name is a mandatory field.")
        if not primaryPhone:
            raise ValueError("Primary Phone Number is a mandatory field.")
        
        if not validate_phone(primaryPhone):
            raise ValueError("Invalid phone number format. Must contain 10-11 digits (numeric only).")
            
        if email and not validate_email(email):
            raise ValueError("Invalid email format (e.g. name@domain.com).")

    def pre_save_check(self, userId, fullName, primaryPhone, contactId=None):
        """
        Performs the duplicate check before saving or updating.
        Returns:
            - ("DUPLICATE_PHONE", existing_contact_dict) -> Scenario 1 (Same Phone, Different Name)
            - ("DUPLICATE_NAME", existing_contact_dict) -> Scenario 2 (Same Name, Different Phone)
            - ("OK", None) -> No duplicates
        """
        fullName = fullName.strip()
        primaryPhone = primaryPhone.strip()

        # 1. Check Scenario 1: Same Phone, Different Name (Critical)
        duplicate_phone = self.contact_model.check_duplicate_phone(userId, primaryPhone, contactId)
        if duplicate_phone and duplicate_phone["fullName"].lower() != fullName.lower():
            return "DUPLICATE_PHONE", duplicate_phone

        # 2. Check Scenario 2: Same Name, Different Phone (Reminder)
        duplicate_name = self.contact_model.check_duplicate_name(userId, fullName, contactId)
        if duplicate_name and duplicate_name["primaryPhone"] != primaryPhone:
            return "DUPLICATE_NAME", duplicate_name

        return "OK", None

    def save_contact(self, userId, fullName, primaryPhone, email, address, notes, groupId, contactId=None):
        """
        Saves a contact (creates a new one or updates an existing one).
        Applies validation before saving.
        """
        fullName = fullName.strip()
        primaryPhone = primaryPhone.strip()
        email = email.strip() if email else None
        address = address.strip() if address else None
        notes = notes.strip() if notes else None

        self.validate_contact_inputs(fullName, primaryPhone, email)

        if contactId:
            # Edit Mode
            self.contact_model.update_contact(contactId, fullName, primaryPhone, email, address, notes, groupId)
            self.log_model.log_action(
                actor_userId=userId,
                actionType="UPDATE CONTACT",
                actionDetail=f"Updated contact: {fullName} ({primaryPhone}).",
                targetId=contactId
            )
        else:
            # Add Mode
            new_id = self.contact_model.create_contact(userId, fullName, primaryPhone, email, address, notes, groupId)
            self.log_model.log_action(
                actor_userId=userId,
                actionType="ADD CONTACT",
                actionDetail=f"Added contact: {fullName} ({primaryPhone}).",
                targetId=new_id
            )
            return new_id

    def overwrite_contact_name(self, userId, contactId, new_fullName, phone):
        """
        Overwrites the name of an existing contact (Scenario 1 handling).
        """
        contact = self.contact_model.get_contact_details(contactId)
        if not contact:
            raise ValueError("Contact to overwrite not found.")
            
        old_name = contact["fullName"]
        self.contact_model.update_contact(
            contactId=contactId,
            fullName=new_fullName.strip(),
            primaryPhone=contact["primaryPhone"],
            email=contact["email"],
            address=contact["address"],
            notes=contact["notes"],
            groupId=contact["groupId"]
        )

        self.log_model.log_action(
            actor_userId=userId,
            actionType="OVERWRITE CONTACT NAME",
            actionDetail=f"Overwrote name for phone {phone} from '{old_name}' to '{new_fullName}'.",
            targetId=contactId
        )

    def merge_contact_phone(self, userId, contactId, new_phone):
        """
        Appends the new phone number to notes as a 'Secondary Phone' (Scenario 2 handling).
        """
        contact = self.contact_model.get_contact_details(contactId)
        if not contact:
            raise ValueError("Contact to merge not found.")

        current_notes = contact["notes"] or ""
        merge_text = f"Secondary Phone: {new_phone}"
        
        if current_notes:
            updated_notes = f"{current_notes}\n{merge_text}"
        else:
            updated_notes = merge_text

        self.contact_model.update_contact(
            contactId=contactId,
            fullName=contact["fullName"],
            primaryPhone=contact["primaryPhone"],
            email=contact["email"],
            address=contact["address"],
            notes=updated_notes,
            groupId=contact["groupId"]
        )

        self.log_model.log_action(
            actor_userId=userId,
            actionType="MERGE CONTACT",
            actionDetail=f"Merged new phone {new_phone} into existing contact '{contact['fullName']}' notes.",
            targetId=contactId
        )

    def delete_contacts(self, userId, contactIds):
        """Deletes one or multiple contacts and logs the action."""
        if not contactIds:
            return
            
        # Get details before delete for logging
        details = []
        for cid in contactIds:
            c = self.contact_model.get_contact_details(cid)
            if c:
                details.append(f"{c['fullName']} ({c['primaryPhone']})")

        self.contact_model.delete_contacts(contactIds)
        
        self.log_model.log_action(
            actor_userId=userId,
            actionType="DELETE CONTACT",
            actionDetail=f"Deleted {len(contactIds)} contact(s): {', '.join(details)}.",
            targetId=contactIds[0] if contactIds else None
        )

    def get_contacts(self, userId, search_keyword=None, group_name=None, sort_field="fullName", sort_order="ASC"):
        """Gets the list of contacts based on filters and sorting."""
        return self.contact_model.get_contacts_by_user(userId, search_keyword, group_name, sort_field, sort_order)

    def get_all_groups(self):
        """Gets all default/available groups."""
        return self.contact_model.get_all_groups()

    # --- Backup & Restore (FR-11) ---

    def export_backup(self, userId, filepath, format_type):
        """Exports the user's contacts to a CSV or VCF file."""
        contacts = self.contact_model.get_contacts_by_user(userId)
        
        if not contacts:
            return False, "You have no contacts to export."

        filename = os.path.basename(filepath)
        if format_type.lower() == "csv":
            success, msg = export_to_csv(filepath, contacts)
        elif format_type.lower() == "vcf":
            success, msg = export_to_vcf(filepath, contacts)
        else:
            return False, "Unsupported export format."

        if success:
            self.log_model.log_action(
                actor_userId=userId,
                actionType="EXPORT BACKUP",
                actionDetail=f"Exported {len(contacts)} contacts to file: {filename}.",
                targetId=userId
            )
        return success, msg

    def import_backup(self, userId, filepath, format_type):
        """
        Imports contacts from a CSV or VCF file.
        Performs logical checks: does not import exact duplicates (same name and phone).
        If a phone number exists but under a different name, it skips it to prevent conflicts.
        """
        if not os.path.exists(filepath):
            return False, "Import file does not exist."

        filename = os.path.basename(filepath)
        if format_type.lower() == "csv":
            success, result = import_from_csv(filepath)
        elif format_type.lower() == "vcf":
            success, result = import_from_vcf(filepath)
        else:
            return False, "Unsupported import format."

        if not success:
            return False, result  # error message

        imported_count = 0
        skipped_count = 0

        # Load available groups
        groups_list = self.contact_model.get_all_groups()
        groups_map = {g["groupName"].lower(): g["groupId"] for g in groups_list}

        for c in result:
            name = c["fullName"].strip()
            phone = c["primaryPhone"].strip()
            email = c.get("email", "").strip() or None
            address = c.get("address", "").strip() or None
            notes = c.get("notes", "").strip() or None
            grp_name = c.get("groupName", "").strip()

            # Find matching groupId or default to None
            group_id = None
            if grp_name and grp_name.lower() in groups_map:
                group_id = groups_map[grp_name.lower()]

            # Validate name and phone
            if not name or not phone or not validate_phone(phone):
                skipped_count += 1
                continue

            # Duplicate check for imports (Skip if phone exists to prevent corruption)
            duplicate_phone = self.contact_model.check_duplicate_phone(userId, phone)
            if duplicate_phone:
                skipped_count += 1
                continue

            try:
                self.contact_model.create_contact(userId, name, phone, email, address, notes, group_id)
                imported_count += 1
            except Exception:
                skipped_count += 1

        if imported_count > 0:
            self.log_model.log_action(
                actor_userId=userId,
                actionType="IMPORT BACKUP",
                actionDetail=f"Imported {imported_count} contacts from {filename} (skipped {skipped_count} invalid/duplicate records).",
                targetId=userId
            )
            return True, f"Successfully imported {imported_count} contacts (skipped {skipped_count} duplicate/invalid rows)."
        
        return False, "No new contacts were imported (all entries were duplicates or invalid)."
