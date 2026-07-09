from db_manager import DatabaseManager

class LogModel:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def log_action(self, actor_userId, actionType, actionDetail, targetId=None):
        """Records an action in the systemlogs table."""
        from models.domain import SystemLog
        log_obj = SystemLog(actor_userId, actionType, actionDetail, targetId, db_manager=self.db)

        query = """
        INSERT INTO systemlogs (logId, actor_userId, actionType, actionDetail, targetId)
        VALUES (%s, %s, %s, %s, %s)
        """
        try:
            self.db.execute_query(query, (
                log_obj.logId,
                log_obj.actor_userId,
                log_obj.actionType,
                log_obj.actionDetail,
                log_obj.targetId
            ))
        except Exception as e:
            # Prevent audit logging failures from crashing the main flow
            print(f"Failed to write audit log: {e}")



    def get_logs(self, limit=100, offset=0):
        """Retrieves system logs with actor names, sorted by timestamp descending."""
        query = """
        SELECT l.*, u.fullName as actorName, u.email as actorEmail
        FROM systemlogs l
        LEFT JOIN users u ON l.actor_userId = u.userId
        ORDER BY l.timestamp DESC, l.logId DESC
        LIMIT %s OFFSET %s
        """
        return self.db.fetch_all(query, (limit, offset))

    def get_logs_count(self):
        """Returns the total number of system logs."""
        result = self.db.fetch_one("SELECT COUNT(*) as count FROM systemlogs")
        return result["count"] if result else 0

    def get_admin_stats(self):
        """
        Retrieves statistical data for the Admin dashboard:
        - Total Members
        - Total Contacts
        - Activity Frequency (Total Logs)
        - Logs breakdown by Action Type (activity frequency details)
        """
        stats = {
            "total_users": 0,
            "total_members": 0,
            "total_admins": 0,
            "total_contacts": 0,
            "total_logs": 0,
            "activity_breakdown": []
        }

        # User counts
        users_query = "SELECT role, COUNT(*) as count FROM users GROUP BY role"
        user_counts = self.db.fetch_all(users_query)
        for row in user_counts:
            stats["total_users"] += row["count"]
            if row["role"] == "Admin":
                stats["total_admins"] = row["count"]
            elif row["role"] == "Member":
                stats["total_members"] = row["count"]

        # Contact counts
        contacts_query = "SELECT COUNT(*) as count FROM contacts"
        contacts_result = self.db.fetch_one(contacts_query)
        if contacts_result:
            stats["total_contacts"] = contacts_result["count"]

        # Total logs
        logs_query = "SELECT COUNT(*) as count FROM systemlogs"
        logs_result = self.db.fetch_one(logs_query)
        if logs_result:
            stats["total_logs"] = logs_result["count"]

        # Activity frequency breakdown
        breakdown_query = """
        SELECT actionType, COUNT(*) as count 
        FROM systemlogs 
        GROUP BY actionType 
        ORDER BY count DESC
        """
        stats["activity_breakdown"] = self.db.fetch_all(breakdown_query)

        return stats
