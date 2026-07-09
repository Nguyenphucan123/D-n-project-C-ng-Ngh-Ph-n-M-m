import os
from db_manager import DatabaseManager
from models.domain import Member, Admin, Contact, ContactGroup, SystemLog
from utils.validators import DataValidator

def run_test():
    print("=== STARTING DOMAIN UNIQUE ID TESTS ===")
    
    # 1. Initialize DB Manager and clean database
    db_path = "test_ids.db"
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except Exception:
            pass
        
    import config
    orig_config = config.load_config()
    test_config = {
        "db_type": "sqlite",
        "sqlite": {
            "database_path": db_path
        }
    }
    config.save_config(test_config)
    
    db = DatabaseManager()
    db.initialize_database()
    
    print("\n--- Seeding check ---")
    groups = db.fetch_all("SELECT * FROM contactGroups")
    print(f"Seeded contact groups in DB: {groups}")
    for g in groups:
        assert DataValidator.validate_group_id(g["groupId"]), f"Invalid group ID generated: {g['groupId']}"
    
    # 2. Test User/Member/Admin instantiation and ID generation
    print("\n--- Testing User ID (userId) ---")
    # First user: Admin
    admin1 = Admin(fullName="John Admin", email="admin@example.com", phone="0987654321", passwordHash="hash123", db_manager=db)
    print(f"Admin 1 ID: {admin1.userId} (Length: {len(admin1.userId)}, Role: {admin1.role})")
    assert admin1.userId == "ADM0000001", f"Expected ADM0000001, got {admin1.userId}"
    assert DataValidator.validate_user_id(admin1.userId), "DataValidator rejected Admin 1 ID"

    # Insert admin1 to database manually
    db.execute_query(
        "INSERT INTO users (userId, fullName, email, phone, passwordHash, role) VALUES (%s, %s, %s, %s, %s, %s)",
        (admin1.userId, admin1.fullName, admin1.email, admin1.phone, admin1.passwordHash, admin1.role)
    )

    # Next admin user should be ADM0000002
    admin2 = Admin(fullName="Jane Admin", email="admin2@example.com", phone="0987654322", passwordHash="hash123", db_manager=db)
    print(f"Admin 2 ID: {admin2.userId} (Length: {len(admin2.userId)}, Role: {admin2.role})")
    assert admin2.userId == "ADM0000002", f"Expected ADM0000002, got {admin2.userId}"
    assert DataValidator.validate_user_id(admin2.userId), "DataValidator rejected Admin 2 ID"

    # First member: Member
    member1 = Member(fullName="Bob Member", email="bob@example.com", phone="0123456789", passwordHash="hash456", db_manager=db)
    print(f"Member 1 ID: {member1.userId} (Length: {len(member1.userId)}, Role: {member1.role})")
    assert member1.userId == "MEM0000001", f"Expected MEM0000001, got {member1.userId}"
    assert DataValidator.validate_user_id(member1.userId), "DataValidator rejected Member 1 ID"

    # Insert member1 to database manually
    db.execute_query(
        "INSERT INTO users (userId, fullName, email, phone, passwordHash, role) VALUES (%s, %s, %s, %s, %s, %s)",
        (member1.userId, member1.fullName, member1.email, member1.phone, member1.passwordHash, member1.role)
    )


    # 3. Test Contact ID generation
    print("\n--- Testing Contact ID (contactId) ---")
    contact1 = Contact(userId=member1.userId, fullName="Friend 1", primaryPhone="0911223344", db_manager=db)
    print(f"Contact 1 ID: {contact1.contactId} (Length: {len(contact1.contactId)})")
    assert contact1.contactId == "CONT0001", f"Expected CONT0001, got {contact1.contactId}"
    assert DataValidator.validate_contact_id(contact1.contactId), "DataValidator rejected Contact 1 ID"

    # Insert contact1 to database
    db.execute_query(
        "INSERT INTO contacts (contactId, userId, fullName, primaryPhone) VALUES (%s, %s, %s, %s)",
        (contact1.contactId, contact1.userId, contact1.fullName, contact1.primaryPhone)
    )

    # Next contact should be CONT0002
    contact2 = Contact(userId=member1.userId, fullName="Friend 2", primaryPhone="0911223345", db_manager=db)
    print(f"Contact 2 ID: {contact2.contactId} (Length: {len(contact2.contactId)})")
    assert contact2.contactId == "CONT0002", f"Expected CONT0002, got {contact2.contactId}"
    assert DataValidator.validate_contact_id(contact2.contactId), "DataValidator rejected Contact 2 ID"

    # 4. Test Group ID generation
    print("\n--- Testing Group ID (groupId) ---")
    group_custom = ContactGroup(groupName="Custom Group", db_manager=db)
    print(f"Custom Group ID: {group_custom.groupId} (Length: {len(group_custom.groupId)})")
    # There are 3 seeded groups (GRP00001, GRP00002, GRP00003), so custom group should be GRP00004
    assert group_custom.groupId == "GRP00004", f"Expected GRP00004, got {group_custom.groupId}"
    assert DataValidator.validate_group_id(group_custom.groupId), "DataValidator rejected Group ID"

    # 5. Test Log ID generation
    print("\n--- Testing Log ID (logId) ---")
    log1 = SystemLog(actor_userId=admin1.userId, actionType="TEST", actionDetail="Tested ID generation", targetId=member1.userId, db_manager=db)
    print(f"Log 1 ID: {log1.logId} (Length: {len(log1.logId)}, Target ID: {log1.targetId})")
    assert log1.logId == "LOG00001", f"Expected LOG00001, got {log1.logId}"
    assert log1.targetId == member1.userId, f"Expected {member1.userId}, got {log1.targetId}"
    assert DataValidator.validate_log_id(log1.logId), "DataValidator rejected Log ID"


    # Cleanup
    config.save_config(orig_config)
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except Exception:
            pass
    print("\n=== ALL TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    run_test()
