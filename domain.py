import uuid
from typing import Optional

class IDGenerator:
    @staticmethod
    def _generate_next_id(db_manager, table: str, id_column: str, prefix: str, total_length: int) -> str:
        """
        Generates the next unique incremental ID based on database records.
        If db_manager is not provided or query fails, falls back to a UUID-derived unique ID.
        """
        num_len = total_length - len(prefix)
        
        if not db_manager:
            # Fallback when database is not available: use a portion of a UUID
            # This generates a hex string and truncates it to fit the required length.
            fallback_val = uuid.uuid4().hex[:num_len].upper()
            return f"{prefix}{fallback_val}"

        # Fetch the highest ID matching the prefix
        query = f"SELECT {id_column} FROM {table} WHERE {id_column} LIKE %s ORDER BY {id_column} DESC LIMIT 1"
        try:
            row = db_manager.fetch_one(query, (f"{prefix}%",))
            if row and row[id_column]:
                last_id = row[id_column]
                # Extract numerical suffix
                suffix_str = last_id[len(prefix):]
                if suffix_str.isdigit():
                    next_val = int(suffix_str) + 1
                else:
                    next_val = 1
            else:
                next_val = 1
        except Exception:
            next_val = 1

        next_id = f"{prefix}{str(next_val).zfill(num_len)}"

        # Double check uniqueness in case of race conditions or manually inserted IDs
        check_query = f"SELECT COUNT(*) as count FROM {table} WHERE {id_column} = %s"
        try:
            while True:
                res = db_manager.fetch_one(check_query, (next_id,))
                if res and res["count"] > 0:
                    next_val += 1
                    next_id = f"{prefix}{str(next_val).zfill(num_len)}"
                else:
                    break
        except Exception:
            pass

        return next_id

    @classmethod
    def generate_user_id(cls, db_manager, role: str) -> str:
        prefix = "ADM" if role == "Admin" else "MEM"
        return cls._generate_next_id(db_manager, "users", "userId", prefix, 10)

    @classmethod
    def generate_contact_id(cls, db_manager) -> str:
        return cls._generate_next_id(db_manager, "contacts", "contactId", "CONT", 8)

    @classmethod
    def generate_group_id(cls, db_manager) -> str:
        return cls._generate_next_id(db_manager, "contactGroups", "groupId", "GRP", 8)

    @classmethod
    def generate_log_id(cls, db_manager) -> str:
        return cls._generate_next_id(db_manager, "systemlogs", "logId", "LOG", 8)


class User:
    def __init__(self, fullName: str, email: str, phone: str, passwordHash: str, role: str, 
                 userId: Optional[str] = None, db_manager = None):
        self.fullName = fullName
        self.email = email
        self.phone = phone
        self.passwordHash = passwordHash
        self.role = role
        if userId:
            self.userId = userId
        else:
            self.userId = IDGenerator.generate_user_id(db_manager, self.role)


class Member(User):
    def __init__(self, fullName: str, email: str, phone: str, passwordHash: str, 
                 role: str = "Member", userId: Optional[str] = None, db_manager = None):
        super().__init__(fullName, email, phone, passwordHash, role=role, userId=userId, db_manager=db_manager)


class Admin(Member):
    def __init__(self, fullName: str, email: str, phone: str, passwordHash: str, 
                 userId: Optional[str] = None, db_manager = None):
        super().__init__(fullName, email, phone, passwordHash, role="Admin", userId=userId, db_manager=db_manager)


class Contact:
    def __init__(self, userId: str, fullName: str, primaryPhone: str, email: Optional[str] = None, 
                 address: Optional[str] = None, notes: Optional[str] = None, groupId: Optional[str] = None, 
                 contactId: Optional[str] = None, db_manager = None):
        self.userId = userId
        self.fullName = fullName
        self.primaryPhone = primaryPhone
        self.email = email
        self.address = address
        self.notes = notes
        self.groupId = groupId
        if contactId:
            self.contactId = contactId
        else:
            self.contactId = IDGenerator.generate_contact_id(db_manager)


class ContactGroup:
    def __init__(self, groupName: str, groupId: Optional[str] = None, db_manager = None):
        self.groupName = groupName
        if groupId:
            self.groupId = groupId
        else:
            self.groupId = IDGenerator.generate_group_id(db_manager)


class SystemLog:
    def __init__(self, actor_userId: Optional[str], actionType: str, actionDetail: str, 
                 targetId: Optional[str] = None, timestamp = None, logId: Optional[str] = None, db_manager = None):
        self.actor_userId = actor_userId
        self.actionType = actionType
        self.actionDetail = actionDetail
        self.targetId = targetId
        self.timestamp = timestamp
        if logId:
            self.logId = logId
        else:
            self.logId = IDGenerator.generate_log_id(db_manager)

