import re

def validate_phone(phone):
    """
    Validates the phone number format.
    Must consist of numeric characters only (with an optional leading '+') and be 10 to 11 digits long.
    """
    if not phone:
        return False
    # Format: optional leading '+', followed by exactly 10 to 11 digits
    pattern = r'^\+?[0-9]{10,11}$'
    return bool(re.match(pattern, phone))

def validate_email(email):
    """
    Validates standard email format (e.g., abc@gmail.com).
    Email is optional in contact fields, so empty email returns True.
    """
    if not email:
        return True
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return bool(re.match(pattern, email))


class DataValidator:
    @staticmethod
    def validate_user_id(user_id: str) -> bool:
        """
        Validates if user_id is char(10) with MEM or ADM prefix followed by 7 digits.
        """
        if not isinstance(user_id, str):
            return False
        return bool(re.match(r'^(MEM|ADM)\d{7}$', user_id))

    @staticmethod
    def validate_contact_id(contact_id: str) -> bool:
        """
        Validates if contact_id is char(8) with CONT prefix followed by 4 digits.
        """
        if not isinstance(contact_id, str):
            return False
        return bool(re.match(r'^CONT\d{4}$', contact_id))

    @staticmethod
    def validate_group_id(group_id: str) -> bool:
        """
        Validates if group_id is char(8) with GRP prefix followed by 5 digits.
        """
        if not isinstance(group_id, str):
            return False
        return bool(re.match(r'^GRP\d{5}$', group_id))

    @staticmethod
    def validate_log_id(log_id: str) -> bool:
        """
        Validates if log_id is char(8) with LOG prefix followed by 5 digits.
        """
        if not isinstance(log_id, str):
            return False
        return bool(re.match(r'^LOG\d{5}$', log_id))

