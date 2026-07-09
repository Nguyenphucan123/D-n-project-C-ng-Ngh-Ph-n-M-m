from models.user_model import UserModel
from models.log_model import LogModel
from utils.validators import validate_email, validate_phone

class AuthController:
    def __init__(self, user_model: UserModel, log_model: LogModel):
        self.user_model = user_model
        self.log_model = log_model
        self.current_user = None

    def register(self, fullName, email, phone, password):
        """Validates input formats and registers a new user."""
        fullName = fullName.strip()
        email = email.strip()
        phone = phone.strip()

        if not fullName or not email or not phone or not password:
            raise ValueError("All registration fields are required.")

        if not validate_email(email):
            raise ValueError("Invalid email format (e.g. name@domain.com).")

        if not validate_phone(phone):
            raise ValueError("Phone number must contain 10-11 digits only (numeric).")

        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long.")

        user_id, role = self.user_model.create_user(fullName, email, phone, password)
        
        # Log registration
        self.log_model.log_action(
            actor_userId=user_id,
            actionType="REGISTER",
            actionDetail=f"New user registered: {fullName} ({phone}), Assigned Role: {role}",
            targetId=user_id
        )
        return user_id, role

    def login(self, phone, password):
        """Authenticates a user and sets the current session."""
        phone = phone.strip()
        if not phone or not password:
            raise ValueError("Phone number and password are required.")

        user = self.user_model.authenticate_user(phone, password)
        if not user:
            raise ValueError("Invalid phone number or password.")

        self.current_user = user
        
        # Log login
        self.log_model.log_action(
            actor_userId=user["userId"],
            actionType="LOGIN",
            actionDetail=f"User {user['fullName']} ({user['phone']}) logged in successfully.",
            targetId=user["userId"]
        )
        return user

    def logout(self):
        """Clears the active session and logs out."""
        if not self.current_user:
            return
        
        # Log logout
        self.log_model.log_action(
            actor_userId=self.current_user["userId"],
            actionType="LOGOUT",
            actionDetail=f"User {self.current_user['fullName']} ({self.current_user['phone']}) logged out.",
            targetId=self.current_user["userId"]
        )
        self.current_user = None

    def update_profile(self, fullName, email, phone):
        """Updates profile details for the currently logged-in user."""
        if not self.current_user:
            raise PermissionError("No active user session.")

        fullName = fullName.strip()
        email = email.strip()
        phone = phone.strip()

        if not fullName or not email or not phone:
            raise ValueError("Full Name, Email, and Phone Number are required.")

        if not validate_email(email):
            raise ValueError("Invalid email format.")

        if not validate_phone(phone):
            raise ValueError("Phone number must contain 10-11 digits only.")

        userId = self.current_user["userId"]
        
        # Save updates
        self.user_model.update_profile(userId, fullName, email, phone)
        
        # Log profile update
        self.log_model.log_action(
            actor_userId=userId,
            actionType="UPDATE PROFILE",
            actionDetail=f"Profile updated: {fullName}, {email}, {phone}.",
            targetId=userId
        )
        
        # Refresh current session data
        self.current_user = self.user_model.get_user_by_id(userId)
        return self.current_user

    def change_password(self, old_password, new_password):
        """Changes user's password after validating their old password."""
        if not self.current_user:
            raise PermissionError("No active user session.")

        if not old_password or not new_password:
            raise ValueError("Old password and new password are required.")

        if len(new_password) < 6:
            raise ValueError("New password must be at least 6 characters long.")

        userId = self.current_user["userId"]
        
        # Re-authenticate with old password
        user = self.user_model.get_user_by_id(userId)
        hashed_old = UserModel.hash_password(old_password)
        if user["passwordHash"] != hashed_old:
            raise ValueError("Incorrect current password.")

        self.user_model.update_password(userId, new_password)
        
        # Log password change
        self.log_model.log_action(
            actor_userId=userId,
            actionType="CHANGE PASSWORD",
            actionDetail=f"User {user['fullName']} changed their password.",
            targetId=userId
        )

    def forgot_password(self, email, phone, new_password):
        """Resets the password for a verified email and phone number."""
        email = email.strip()
        phone = phone.strip()

        if not email or not phone or not new_password:
            raise ValueError("Email, phone, and new password are required.")

        if len(new_password) < 6:
            raise ValueError("New password must be at least 6 characters long.")

        userId = self.user_model.reset_password(email, phone, new_password)
        
        # Log password reset
        self.log_model.log_action(
            actor_userId=userId,
            actionType="RESET PASSWORD",
            actionDetail=f"Password self-reset completed for account with phone: {phone}.",
            targetId=userId
        )
