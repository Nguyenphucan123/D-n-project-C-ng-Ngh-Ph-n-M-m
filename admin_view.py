from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QTabWidget, QGridLayout, 
                             QComboBox)
from PyQt6.QtCore import Qt
from models.log_model import LogModel
from models.user_model import UserModel
from utils.date_helper import to_vietnam_time

class AdminStatsTab(QWidget):
    def __init__(self, log_model: LogModel, parent=None):
        super().__init__(parent)
        self.log_model = log_model
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(20)
        self.setLayout(self.layout)

        # Title
        title = QLabel("SYSTEM STATISTICS")
        title.setObjectName("sectionTitle")
        self.layout.addWidget(title)

        # Stats Grid (Cards)
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        
        self.member_card = self.create_stat_card("Total Members", "0", "#3B82F6")
        self.contact_card = self.create_stat_card("Total Contacts", "0", "#10B981")
        self.log_card = self.create_stat_card("Total Activity Logs", "0", "#F59E0B")

        self.grid_layout.addWidget(self.member_card, 0, 0)
        self.grid_layout.addWidget(self.contact_card, 0, 1)
        self.grid_layout.addWidget(self.log_card, 0, 2)
        
        self.layout.addLayout(self.grid_layout)

        # Activity Breakdown Section
        breakdown_title = QLabel("Activity Frequency by Category")
        breakdown_title.setObjectName("subsectionTitle")
        self.layout.addWidget(breakdown_title)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Action Category", "Occurrences"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.layout.addWidget(self.table)

    def create_stat_card(self, title, value, color_hex):
        card = QWidget()
        card.setObjectName("statCard")
        card.setStyleSheet(f"""
            QWidget#statCard {{
                background-color: #1F2937;
                border-radius: 8px;
                border-left: 5px solid {color_hex};
            }}
        """)
        
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(15, 15, 15, 15)
        
        t_label = QLabel(title)
        t_label.setStyleSheet("color: #9CA3AF; font-size: 13px; font-weight: bold;")
        
        v_label = QLabel(value)
        v_label.setStyleSheet("color: #FFFFFF; font-size: 28px; font-weight: bold;")
        v_label.setObjectName(f"val_{title.replace(' ', '')}") # Name for updates
        
        card_layout.addWidget(t_label)
        card_layout.addWidget(v_label)
        card.setLayout(card_layout)
        return card

    def refresh_stats(self):
        try:
            stats = self.log_model.get_admin_stats()
            
            # Find and update labels
            self.member_card.findChild(QLabel, "val_TotalMembers").setText(str(stats["total_members"]))
            self.contact_card.findChild(QLabel, "val_TotalContacts").setText(str(stats["total_contacts"]))
            self.log_card.findChild(QLabel, "val_TotalActivityLogs").setText(str(stats["total_logs"]))

            # Populate breakdown table
            breakdown = stats["activity_breakdown"]
            self.table.setRowCount(len(breakdown))
            for i, row in enumerate(breakdown):
                self.table.setItem(i, 0, QTableWidgetItem(row["actionType"]))
                self.table.setItem(i, 1, QTableWidgetItem(str(row["count"])))
        except Exception as e:
            print(f"Error fetching stats: {e}")


class AdminLogsTab(QWidget):
    def __init__(self, log_model: LogModel, parent=None):
        super().__init__(parent)
        self.log_model = log_model
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        self.setLayout(layout)

        # Title Row with Refresh button
        header_layout = QHBoxLayout()
        title = QLabel("SYSTEM AUDIT LOGS (FR-19)")
        title.setObjectName("sectionTitle")
        
        self.refresh_btn = QPushButton("Refresh Logs")
        self.refresh_btn.setObjectName("btnRefresh")
        self.refresh_btn.clicked.connect(self.refresh_logs)

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.refresh_btn)
        layout.addLayout(header_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Log ID", "Timestamp", "Actor Email", "Actor Name", "Action Type", "Target ID", "Details"])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)

        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

    def refresh_logs(self):
        try:
            logs = self.log_model.get_logs(limit=100)
            self.table.setRowCount(len(logs))
            for idx, log in enumerate(logs):
                # Log ID
                self.table.setItem(idx, 0, QTableWidgetItem(log["logId"]))
                # Timestamp
                self.table.setItem(idx, 1, QTableWidgetItem(to_vietnam_time(log["timestamp"])))
                # Email
                email = log["actorEmail"] or "System"
                self.table.setItem(idx, 2, QTableWidgetItem(email))
                # Name
                name = log["actorName"] or "System"
                self.table.setItem(idx, 3, QTableWidgetItem(name))
                # Type
                self.table.setItem(idx, 4, QTableWidgetItem(log["actionType"]))
                # Target ID
                target = log["targetId"] or "N/A"
                self.table.setItem(idx, 5, QTableWidgetItem(target))
                # Details
                self.table.setItem(idx, 6, QTableWidgetItem(log["actionDetail"]))
        except Exception as e:
            print(f"Error fetching logs: {e}")



class AdminUsersTab(QWidget):
    def __init__(self, user_model: UserModel, current_admin_id, log_model: LogModel, parent=None):
        super().__init__(parent)
        self.user_model = user_model
        self.current_admin_id = current_admin_id
        self.log_model = log_model
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        self.setLayout(layout)

        # Title Row
        header_layout = QHBoxLayout()
        title = QLabel("USER ACCOUNT MANAGEMENT (FR-15)")
        title.setObjectName("sectionTitle")
        
        self.refresh_btn = QPushButton("Refresh List")
        self.refresh_btn.setObjectName("btnRefresh")
        self.refresh_btn.clicked.connect(self.refresh_users)

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.refresh_btn)
        layout.addLayout(header_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["User ID", "Name", "Email", "Phone", "Role Settings", "Actions"])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

    def refresh_users(self):
        try:
            users = self.user_model.get_all_users()
            self.table.setRowCount(len(users))
            for idx, user in enumerate(users):
                # User ID (read-only)
                self.table.setItem(idx, 0, QTableWidgetItem(user["userId"]))
                self.table.setItem(idx, 1, QTableWidgetItem(user["fullName"]))
                self.table.setItem(idx, 2, QTableWidgetItem(user["email"]))
                self.table.setItem(idx, 3, QTableWidgetItem(user["phone"]))
                
                # Role combo
                role_combo = QComboBox()
                role_combo.addItems(["Admin", "Member"])
                role_combo.setCurrentText(user["role"])
                
                # Safety feature: Prevent current admin from demoting themselves
                if user["userId"] == self.current_admin_id:
                    role_combo.setEnabled(False)
                else:
                    # Capture userId in lambda closure correctly using default arguments
                    role_combo.currentTextChanged.connect(
                        lambda new_role, u_id=user["userId"], name=user["fullName"]: self.change_role(u_id, name, new_role)
                    )
                self.table.setCellWidget(idx, 4, role_combo)

                # Delete action button
                del_btn = QPushButton("Delete")
                del_btn.setObjectName("btnDeleteUser")
                del_btn.setStyleSheet("background-color: #EF4444; color: white; padding: 4px 8px; font-weight: bold; border-radius: 4px;")
                
                if user["userId"] == self.current_admin_id:
                    del_btn.setEnabled(False)
                    del_btn.setToolTip("You cannot delete your own account while logged in.")
                else:
                    del_btn.clicked.connect(
                        lambda checked, u_id=user["userId"], name=user["fullName"]: self.delete_user(u_id, name)
                    )
                
                self.table.setCellWidget(idx, 5, del_btn)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh user list: {str(e)}")

    def change_role(self, userId, fullName, new_role):
        try:
            self.user_model.update_user_role(userId, new_role)
            self.log_model.log_action(
                actor_userId=self.current_admin_id,
                actionType="ADMIN ROLE CHANGE",
                actionDetail=f"Admin changed role of user '{fullName}' (ID: {userId}) to '{new_role}'.",
                targetId=userId
            )
            QMessageBox.information(self, "Role Updated", f"Successfully updated '{fullName}' to role '{new_role}'.")
            self.refresh_users()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update role: {str(e)}")

    def delete_user(self, userId, fullName):
        reply = QMessageBox.warning(
            self, 
            "Confirm Delete User", 
            f"Are you sure you want to delete user account '{fullName}'?\n\nAll contacts belonging to this user will be deleted permanently.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.user_model.delete_user(userId)
                self.log_model.log_action(
                    actor_userId=self.current_admin_id,
                    actionType="ADMIN DELETE USER",
                    actionDetail=f"Admin deleted user account '{fullName}' (ID: {userId}).",
                    targetId=userId
                )
                QMessageBox.information(self, "User Deleted", f"User '{fullName}' deleted successfully.")

                self.refresh_users()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete user: {str(e)}")


class AdminDashboard(QTabWidget):
    def __init__(self, user_model: UserModel, log_model: LogModel, current_admin_id, parent=None):
        super().__init__(parent)
        self.user_model = user_model
        self.log_model = log_model
        self.current_admin_id = current_admin_id
        
        self.setWindowTitle("System Administration Panel")
        self.resize(800, 600)
        self.init_ui()

    def init_ui(self):
        # Create tabs
        self.stats_tab = AdminStatsTab(self.log_model, self)
        self.logs_tab = AdminLogsTab(self.log_model, self)
        self.users_tab = AdminUsersTab(self.user_model, self.current_admin_id, self.log_model, self)
        
        self.addTab(self.stats_tab, "Dashboard Statistics")
        self.addTab(self.logs_tab, "Activity Logs")
        self.addTab(self.users_tab, "User Management")
        
        # Connect tab change signal to automatically refresh the active tab
        self.currentChanged.connect(self.refresh_active_tab)
        
        self.refresh_active_tab(0)

    def refresh_active_tab(self, index):
        if index == 0:
            self.stats_tab.refresh_stats()
        elif index == 1:
            self.logs_tab.refresh_logs()
        elif index == 2:
            self.users_tab.refresh_users()
