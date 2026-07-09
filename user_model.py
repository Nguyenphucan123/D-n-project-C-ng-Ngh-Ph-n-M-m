import hashlib
from db_manager import DatabaseManager

class UserModel:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    @staticmethod
    def hash_password(password):
        """Hashes a password using SHA-256 algorithm."""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def create_user(self, fullName, email, phone, password):
        """
        Creates a new user in the database.
        Automatically designates the first user as 'Admin' to bootstrap the system.
        """
        from models.domain import Member, Admin
        password_hash = self.hash_password(password)
        
        # Check if this is the first user
        user_count = self.db.fetch_one("SELECT COUNT(*) as count FROM users")
        role = "Admin" if user_count and user_count["count"] == 0 else "Member"

        if role == "Admin":
            user_obj = Admin(fullName, email, phone, password_hash, db_manager=self.db)
        else:
            user_obj = Member(fullName, email, phone, password_hash, db_manager=self.db)

        query = """
        INSERT INTO users (userId, fullName, email, phone, passwordHash, role)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        try:
            self.db.execute_query(query, (
                user_obj.userId,
                user_obj.fullName,
                user_obj.email,
                user_obj.phone,
                user_obj.passwordHash,
                user_obj.role
            ))
            return user_obj.userId, user_obj.role
        except Exception as e:
            # Check for unique constraint violation
            err_msg = str(e).lower()
            if "unique" in err_msg or "duplicate" in err_msg:
                if "email" in err_msg:
                    raise ValueError("An account with this email already exists.")
                elif "phone" in err_msg:
                    raise ValueError("An account with this phone number already exists.")
            raise e


    def authenticate_user(self, phone, password):
        """
        Authenticates a user via phone and password.
        Returns the user details dict if successful, else None.
        """
        password_hash = self.hash_password(password)
        query = "SELECT * FROM users WHERE phone = %s"
        user = self.db.fetch_one(query, (phone,))
        
        if user and user["passwordHash"] == password_hash:
            return user
        return None

    def get_user_by_id(self, userId):
        """Retrieves a user by their userId."""
        return self.db.fetch_one("SELECT * FROM users WHERE userId = %s", (userId,))

    def update_profile(self, userId, fullName, email, phone):
        """Updates user's profile details."""
        query = """
        UPDATE users
        SET fullName = %s, email = %s, phone = %s
        WHERE userId = %s
        """
        try:
            self.db.execute_query(query, (fullName, email, phone, userId))
            return True
        except Exception as e:
            err_msg = str(e).lower()
            if "unique" in err_msg or "duplicate" in err_msg:
                if "email" in err_msg:
                    raise ValueError("This email is already in use by another user.")
                elif "phone" in err_msg:
                    raise ValueError("This phone number is already in use by another user.")
            raise e

    def update_password(self, userId, new_password):
        """Updates user's password."""
        password_hash = self.hash_password(new_password)
        query = "UPDATE users SET passwordHash = %s WHERE userId = %s"
        self.db.execute_query(query, (password_hash, userId))

    def reset_password(self, email, phone, new_password):
        """
        Verifies if email and phone match an existing user, then updates the password.
        Used for forgot password recovery.
        """
        query = "SELECT userId FROM users WHERE email = %s AND phone = %s"
        user = self.db.fetch_one(query, (email, phone))
        
        if not user:
            raise ValueError("No user found with the matching Email and Phone Number.")
        
        self.update_password(user["userId"], new_password)
        return user["userId"]

    # --- Admin Only Functions ---

    def get_all_users(self):
        """Retrieves all users in the system."""
        return self.db.fetch_all("SELECT userId, fullName, email, phone, role FROM users ORDER BY role, fullName")

    def update_user_role(self, userId, new_role):
        """Updates user's role (Admin/Member)."""
        if new_role not in ["Admin", "Member"]:
            raise ValueError("Invalid role specified.")
        query = "UPDATE users SET role = %s WHERE userId = %s"
        self.db.execute_query(query, (new_role, userId))

    def delete_user(self, userId):
        """Deletes a user from the system."""
        query = "DELETE FROM users WHERE userId = %s"
        self.db.execute_query(query, (userId,))
