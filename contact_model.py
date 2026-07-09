from db_manager import DatabaseManager

class ContactModel:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def get_all_groups(self):
        """Retrieves all contact groups."""
        return self.db.fetch_all("SELECT * FROM contactGroups ORDER BY groupName")

    def get_group_by_name(self, groupName):
        """Gets group details by group name."""
        return self.db.fetch_one("SELECT * FROM contactGroups WHERE groupName = %s", (groupName,))

    def get_contacts_by_user(self, userId, search_keyword=None, group_name=None, sort_field="fullName", sort_order="ASC"):
        """
        Retrieves contacts for a specific user.
        Supports quick search (by name or phone number) and group filtering.
        Sorts results by a specified column (fullName, createdAt) in ASC or DESC order.
        """
        query = """
        SELECT c.*, g.groupName
        FROM contacts c
        LEFT JOIN contactGroups g ON c.groupId = g.groupId
        WHERE c.userId = %s
        """
        params = [userId]

        if search_keyword:
            query += " AND (c.fullName LIKE %s OR c.primaryPhone LIKE %s)"
            params.append(f"%{search_keyword}%")
            params.append(f"%{search_keyword}%")

        if group_name and group_name != "All":
            query += " AND g.groupName = %s"
            params.append(group_name)

        # Validate sorting inputs to prevent SQL Injection
        valid_sort_fields = {"fullName": "c.fullName", "createdAt": "c.createdAt", "primaryPhone": "c.primaryPhone"}
        valid_sort_orders = {"ASC", "DESC"}
        
        sort_col = valid_sort_fields.get(sort_field, "c.fullName")
        order = sort_order if sort_order in valid_sort_orders else "ASC"
        
        query += f" ORDER BY {sort_col} {order}"

        return self.db.fetch_all(query, params)

    def get_contact_details(self, contactId):
        """Retrieves details of a contact including group name."""
        query = """
        SELECT c.*, g.groupName
        FROM contacts c
        LEFT JOIN contactGroups g ON c.groupId = g.groupId
        WHERE c.contactId = %s
        """
        return self.db.fetch_one(query, (contactId,))

    def create_contact(self, userId, fullName, primaryPhone, email, address, notes, groupId):
        """Creates a new contact."""
        from models.domain import Contact
        contact_obj = Contact(userId, fullName, primaryPhone, email, address, notes, groupId, db_manager=self.db)

        query = """
        INSERT INTO contacts (contactId, userId, groupId, fullName, primaryPhone, email, address, notes)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        self.db.execute_query(query, (
            contact_obj.contactId,
            contact_obj.userId,
            contact_obj.groupId,
            contact_obj.fullName,
            contact_obj.primaryPhone,
            contact_obj.email,
            contact_obj.address,
            contact_obj.notes
        ))
        return contact_obj.contactId


    def update_contact(self, contactId, fullName, primaryPhone, email, address, notes, groupId):
        """Updates contact details."""
        query = """
        UPDATE contacts
        SET fullName = %s, primaryPhone = %s, email = %s, address = %s, notes = %s, groupId = %s
        WHERE contactId = %s
        """
        self.db.execute_query(query, (fullName, primaryPhone, email, address, notes, groupId, contactId))

    def delete_contacts(self, contactIds):
        """Deletes one or multiple contacts."""
        if not contactIds:
            return
        placeholders = ",".join(["%s"] * len(contactIds))
        query = f"DELETE FROM contacts WHERE contactId IN ({placeholders})"
        self.db.execute_query(query, tuple(contactIds))

    # --- Duplicate Contact Handling Checks (FR-10) ---

    def check_duplicate_phone(self, userId, primaryPhone, current_contact_id=None):
        """
        Checks for Scenario 1: Same Phone Number, Different Name.
        Finds if any contact owned by this user has this phone number, but under a different name.
        """
        if current_contact_id:
            query = """
            SELECT * FROM contacts 
            WHERE userId = %s AND primaryPhone = %s AND contactId != %s
            """
            params = (userId, primaryPhone, current_contact_id)
        else:
            query = """
            SELECT * FROM contacts 
            WHERE userId = %s AND primaryPhone = %s
            """
            params = (userId, primaryPhone)
            
        duplicate = self.db.fetch_one(query, params)
        return duplicate

    def check_duplicate_name(self, userId, fullName, current_contact_id=None):
        """
        Checks for Scenario 2: Same Name, Different Phone Number.
        Finds if any contact owned by this user has this name, but under a different phone number.
        """
        if current_contact_id:
            query = """
            SELECT * FROM contacts 
            WHERE userId = %s AND fullName = %s AND contactId != %s
            """
            params = (userId, fullName, current_contact_id)
        else:
            query = """
            SELECT * FROM contacts 
            WHERE userId = %s AND fullName = %s
            """
            params = (userId, fullName)
            
        duplicate = self.db.fetch_one(query, params)
        return duplicate
