import csv
import re
import os

def export_to_csv(filepath, contacts):
    """
    Exports a list of contacts to a CSV file.
    Uses utf-8-sig encoding so Windows Excel handles non-ASCII characters correctly.
    """
    headers = ["Full Name", "Primary Phone", "Email", "Address", "Group", "Notes"]
    try:
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for c in contacts:
                writer.writerow([
                    c.get("fullName", ""),
                    c.get("primaryPhone", ""),
                    c.get("email", "") or "",
                    c.get("address", "") or "",
                    c.get("groupName", "") or "",
                    c.get("notes", "") or ""
                ])
        return True, "Exported successfully to CSV."
    except Exception as e:
        return False, f"Failed to export CSV: {str(e)}"

def import_from_csv(filepath):
    """
    Imports contacts from a CSV file.
    Returns a list of dictionaries with contact information.
    """
    contacts = []
    try:
        with open(filepath, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            headers = [h.strip().lower() for h in next(reader, [])]
            
            # Map headers to internal keys
            # Supporting common variations in columns
            header_map = {
                "full name": "fullName", "name": "fullName",
                "primary phone": "primaryPhone", "phone": "primaryPhone", "phone number": "primaryPhone",
                "email": "email", "email address": "email",
                "address": "address",
                "group": "groupName", "category": "groupName", "group name": "groupName",
                "notes": "notes", "note": "notes"
            }
            
            mapped_indices = {}
            for idx, h in enumerate(headers):
                if h in header_map:
                    mapped_indices[header_map[h]] = idx

            # Fallback if headers are not recognized, use standard positions
            if "fullName" not in mapped_indices or "primaryPhone" not in mapped_indices:
                # Try positional mapping: 0=Name, 1=Phone, 2=Email, 3=Address, 4=Group, 5=Notes
                mapped_indices = {
                    "fullName": 0,
                    "primaryPhone": 1,
                    "email": 2,
                    "address": 3,
                    "groupName": 4,
                    "notes": 5
                }

            for row in reader:
                if not row or len(row) <= max(mapped_indices.values(), default=-1):
                    continue
                
                name_val = row[mapped_indices["fullName"]].strip() if "fullName" in mapped_indices and len(row) > mapped_indices["fullName"] else ""
                phone_val = row[mapped_indices["primaryPhone"]].strip() if "primaryPhone" in mapped_indices and len(row) > mapped_indices["primaryPhone"] else ""
                
                # Must have name and phone at least
                if not name_val or not phone_val:
                    continue

                contact = {
                    "fullName": name_val,
                    "primaryPhone": phone_val,
                    "email": row[mapped_indices["email"]].strip() if "email" in mapped_indices and len(row) > mapped_indices["email"] else "",
                    "address": row[mapped_indices["address"]].strip() if "address" in mapped_indices and len(row) > mapped_indices["address"] else "",
                    "groupName": row[mapped_indices["groupName"]].strip() if "groupName" in mapped_indices and len(row) > mapped_indices["groupName"] else "",
                    "notes": row[mapped_indices["notes"]].strip() if "notes" in mapped_indices and len(row) > mapped_indices["notes"] else ""
                }
                contacts.append(contact)
        return True, contacts
    except Exception as e:
        return False, f"Failed to import CSV: {str(e)}"

def export_to_vcf(filepath, contacts):
    """
    Exports a list of contacts to a VCF (vCard 3.0) file.
    """
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            for c in contacts:
                f.write("BEGIN:VCARD\n")
                f.write("VERSION:3.0\n")
                f.write(f"FN:{c.get('fullName', '')}\n")
                f.write(f"TEL;TYPE=CELL:{c.get('primaryPhone', '')}\n")
                if c.get("email"):
                    f.write(f"EMAIL;TYPE=INTERNET:{c.get('email')}\n")
                if c.get("address"):
                    # vCard requires escaped semicolons
                    addr = c.get("address").replace("\n", " ").replace(";", "\\;")
                    f.write(f"ADR;TYPE=HOME:;;{addr};;;;\n")
                if c.get("notes"):
                    # Escape newlines
                    notes = c.get("notes").replace("\n", "\\n")
                    f.write(f"NOTE:{notes}\n")
                if c.get("groupName"):
                    f.write(f"CATEGORIES:{c.get('groupName')}\n")
                f.write("END:VCARD\n")
        return True, "Exported successfully to VCF."
    except Exception as e:
        return False, f"Failed to export VCF: {str(e)}"

def import_from_vcf(filepath):
    """
    Imports contacts from a VCF file.
    """
    contacts = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            current_contact = {}
            in_vcard = False
            for line in f:
                line = line.strip()
                if not line:
                    continue
                if line == "BEGIN:VCARD":
                    current_contact = {}
                    in_vcard = True
                    continue
                if line == "END:VCARD":
                    if in_vcard and current_contact.get("fullName") and current_contact.get("primaryPhone"):
                        contacts.append(current_contact)
                    in_vcard = False
                    continue
                
                if in_vcard:
                    # Parse lines of format KEY;ATTRIBUTES:VALUE or KEY:VALUE
                    match = re.match(r"^([^:]+):(.*)$", line)
                    if not match:
                        continue
                    key_part, value = match.groups()
                    key = key_part.split(";")[0].upper()

                    if key == "FN":
                        current_contact["fullName"] = value.strip()
                    elif key == "TEL":
                        current_contact["primaryPhone"] = value.strip()
                    elif key == "EMAIL":
                        current_contact["email"] = value.strip()
                    elif key == "ADR":
                        # Clean up address (remove leading/trailing semicolons)
                        parts = [p.replace("\\;", ";").strip() for p in value.split(";")]
                        # Filter out empty fields and join with space/comma
                        addr = ", ".join([p for p in parts if p])
                        current_contact["address"] = addr
                    elif key == "NOTE":
                        current_contact["notes"] = value.replace("\\n", "\n").strip()
                    elif key == "CATEGORIES":
                        current_contact["groupName"] = value.strip()
            
        return True, contacts
    except Exception as e:
        return False, f"Failed to import VCF: {str(e)}"
