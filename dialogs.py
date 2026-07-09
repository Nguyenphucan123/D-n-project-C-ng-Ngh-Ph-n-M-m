from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QTextEdit, 
                             QMessageBox, QFormLayout, QGroupBox, QFileDialog)
from PyQt6.QtCore import Qt
import os

class DbConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Database Connection Settings")
        self.setMinimumWidth(400)
        self.init_ui()
        self.load_current_settings()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Database Type Select
        self.type_group = QGroupBox("Database Engine Selection")
        type_layout = QFormLayout()
        self.db_type_combo = QComboBox()
        self.db_type_combo.addItems(["SQLite (Local Fallback)", "MySQL"])
        self.db_type_combo.currentTextChanged.connect(self.toggle_db_inputs)
        type_layout.addRow(QLabel("Database Type:"), self.db_type_combo)
        self.type_group.setLayout(type_layout)
        layout.addWidget(self.type_group)

        # MySQL Configuration Group
        self.mysql_group = QGroupBox("MySQL Credentials")
        mysql_layout = QFormLayout()
        
        self.host_input = QLineEdit()
        self.port_input = QLineEdit()
        self.user_input = QLineEdit()
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.db_name_input = QLineEdit()

        mysql_layout.addRow(QLabel("Host:"), self.host_input)
        mysql_layout.addRow(QLabel("Port:"), self.port_input)
        mysql_layout.addRow(QLabel("Username:"), self.user_input)
        mysql_layout.addRow(QLabel("Password:"), self.pass_input)
        mysql_layout.addRow(QLabel("Database Name:"), self.db_name_input)
        
        self.mysql_group.setLayout(mysql_layout)
        layout.addWidget(self.mysql_group)

        # SQLite Configuration Group
        self.sqlite_group = QGroupBox("SQLite File")
        sqlite_layout = QHBoxLayout()
        self.sqlite_path_input = QLineEdit()
        self.sqlite_browse_btn = QPushButton("Browse...")
        self.sqlite_browse_btn.clicked.connect(self.browse_sqlite_file)
        sqlite_layout.addWidget(self.sqlite_path_input)
        sqlite_layout.addWidget(self.sqlite_browse_btn)
        self.sqlite_group.setLayout(sqlite_layout)
        layout.addWidget(self.sqlite_group)

        # Action Buttons
        btn_layout = QHBoxLayout()
        self.test_btn = QPushButton("Test Connection")
        self.test_btn.clicked.connect(self.test_connection)
        self.save_btn = QPushButton("Save Settings")
        self.save_btn.clicked.connect(self.save_settings)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.test_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

    def load_current_settings(self):
        from config import load_config
        cfg = load_config()
        
        db_type = cfg.get("db_type", "sqlite")
        if db_type == "mysql":
            self.db_type_combo.setCurrentIndex(1)
        else:
            self.db_type_combo.setCurrentIndex(0)

        my_cfg = cfg.get("mysql", {})
        self.host_input.setText(my_cfg.get("host", "localhost"))
        self.port_input.setText(str(my_cfg.get("port", 3306)))
        self.user_input.setText(my_cfg.get("user", "root"))
        self.pass_input.setText(my_cfg.get("password", ""))
        self.db_name_input.setText(my_cfg.get("database", "phonebook_db"))

        self.sqlite_path_input.setText(cfg.get("sqlite", {}).get("database_path", "contacts.db"))
        self.toggle_db_inputs(self.db_type_combo.currentText())

    def toggle_db_inputs(self, text):
        if "MySQL" in text:
            self.mysql_group.setEnabled(True)
            self.sqlite_group.setEnabled(False)
        else:
            self.mysql_group.setEnabled(False)
            self.sqlite_group.setEnabled(True)

    def browse_sqlite_file(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Select SQLite File", "", "Database Files (*.db *.sqlite)")
        if filename:
            self.sqlite_path_input.setText(filename)

    def get_form_config(self):
        db_type = "mysql" if self.db_type_combo.currentIndex() == 1 else "sqlite"
        try:
            port = int(self.port_input.text().strip())
        except ValueError:
            port = 3306

        return {
            "db_type": db_type,
            "mysql": {
                "host": self.host_input.text().strip(),
                "port": port,
                "user": self.user_input.text().strip(),
                "password": self.pass_input.text(),
                "database": self.db_name_input.text().strip()
            },
            "sqlite": {
                "database_path": self.sqlite_path_input.text().strip()
            }
        }

    def test_connection(self):
        cfg = self.get_form_config()
        db_type = cfg["db_type"]
        
        if db_type == "sqlite":
            QMessageBox.information(self, "Success", "SQLite database connection is valid (automatically initialized on startup).")
            return

        # Attempt MySQL Connection
        try:
            import mysql.connector
        except ImportError:
            QMessageBox.critical(self, "Error", "MySQL connector module is not installed or available.")
            return

        try:
            my_cfg = cfg["mysql"]
            conn = mysql.connector.connect(
                host=my_cfg["host"],
                port=my_cfg["port"],
                user=my_cfg["user"],
                password=my_cfg["password"],
                connect_timeout=3
            )
            # Check database exists
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {my_cfg['database']}")
            conn.commit()
            cursor.close()
            conn.close()
            QMessageBox.information(self, "Success", "MySQL database connection successful!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"MySQL connection failed: {str(e)}")

    def save_settings(self):
        from config import save_config
        cfg = self.get_form_config()
        if save_config(cfg):
            QMessageBox.information(self, "Success", "Database configuration saved successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to save configuration file.")


class ContactFormDialog(QDialog):
    def __init__(self, controller, userId, contact_data=None, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.userId = userId
        self.contact_data = contact_data
        
        self.setWindowTitle("Add Contact" if contact_data is None else "Edit Contact")
        self.setMinimumWidth(450)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        form_layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.address_input = QLineEdit()
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(100)
        
        self.group_combo = QComboBox()
        self.group_combo.addItem("None", None)
        
        # Populate Groups from Controller
        try:
            groups = self.controller.get_all_groups()
            for g in groups:
                self.group_combo.addItem(g["groupName"], g["groupId"])
        except Exception:
            self.group_combo.addItems(["Family", "Work", "Friends"]) # Fallback

        form_layout.addRow(QLabel("Full Name * :"), self.name_input)
        form_layout.addRow(QLabel("Primary Phone * :"), self.phone_input)
        form_layout.addRow(QLabel("Email Address :"), self.email_input)
        form_layout.addRow(QLabel("Physical Address :"), self.address_input)
        form_layout.addRow(QLabel("Group Category :"), self.group_combo)
        form_layout.addRow(QLabel("Notes :"), self.notes_input)

        layout.addLayout(form_layout)

        # Buttons
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.handle_save)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        # Populate if editing
        if self.contact_data:
            self.name_input.setText(self.contact_data.get("fullName", ""))
            self.phone_input.setText(self.contact_data.get("primaryPhone", ""))
            self.email_input.setText(self.contact_data.get("email", "") or "")
            self.address_input.setText(self.contact_data.get("address", "") or "")
            self.notes_input.setPlainText(self.contact_data.get("notes", "") or "")
            
            # Select group
            group_id = self.contact_data.get("groupId")
            idx = self.group_combo.findData(group_id)
            if idx != -1:
                self.group_combo.setCurrentIndex(idx)

    def handle_save(self):
        fullName = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        address = self.address_input.text().strip()
        notes = self.notes_input.toPlainText().strip()
        group_id = self.group_combo.currentData()

        # 1. Validation
        try:
            self.controller.validate_contact_inputs(fullName, phone, email)
        except ValueError as e:
            QMessageBox.warning(self, "Input Error", str(e))
            return

        contactId = self.contact_data.get("contactId") if self.contact_data else None

        # 2. Duplicate Check
        try:
            dup_status, dup_info = self.controller.pre_save_check(self.userId, fullName, phone, contactId)
            
            if dup_status == "DUPLICATE_PHONE":
                # Scenario 1: Same Phone, Different Name (Critical)
                msg = (f"The phone number '{phone}' already exists under the contact '{dup_info['fullName']}'.\n\n"
                       f"Do you want to overwrite that contact's name with '{fullName}'?")
                reply = QMessageBox.warning(
                    self, 
                    "Duplicate Phone Number Conflict", 
                    msg, 
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                    QMessageBox.StandardButton.Cancel
                )
                if reply == QMessageBox.StandardButton.Yes:
                    self.controller.overwrite_contact_name(self.userId, dup_info["contactId"], fullName, phone)
                    self.accept()
                return

            elif dup_status == "DUPLICATE_NAME":
                # Scenario 2: Same Name, Different Phone (Reminder)
                msg = (f"A contact named '{fullName}' already exists with a different number ('{dup_info['primaryPhone']}').\n\n"
                       f"Please choose an action:")
                
                msg_box = QMessageBox(self)
                msg_box.setWindowTitle("Duplicate Name Found")
                msg_box.setText(msg)
                msg_box.setIcon(QMessageBox.Icon.Question)
                
                merge_btn = msg_box.addButton("Merge (Add as Secondary Number)", QMessageBox.ButtonRole.ActionRole)
                create_btn = msg_box.addButton("Create New Contact", QMessageBox.ButtonRole.ActionRole)
                cancel_btn = msg_box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
                
                msg_box.exec()
                clicked = msg_box.clickedButton()

                if clicked == merge_btn:
                    self.controller.merge_contact_phone(self.userId, dup_info["contactId"], phone)
                    self.accept()
                elif clicked == create_btn:
                    # Save bypassing duplicate checks (force save)
                    new_id = self.controller.save_contact(self.userId, fullName, phone, email, address, notes, group_id, contactId)
                    if not contactId:
                        QMessageBox.information(self, "Success", f"Successfully added {fullName}")
                    else:
                        QMessageBox.information(self, "Success", f"Successfully updated {fullName}")
                    self.accept()
                return
                
            else:
                # No duplicates, save directly
                new_id = self.controller.save_contact(self.userId, fullName, phone, email, address, notes, group_id, contactId)
                if not contactId:
                    QMessageBox.information(self, "Success", f"Successfully added {fullName}")
                else:
                    QMessageBox.information(self, "Success", f"Successfully updated {fullName}")
                self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Error Saving", f"Failed to save contact: {str(e)}")


class ForgotPasswordDialog(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle("Forgot Password Recovery")
        self.setMinimumWidth(400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        form_layout = QFormLayout()
        
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.new_pass_input = QLineEdit()
        self.new_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pass_input = QLineEdit()
        self.confirm_pass_input.setEchoMode(QLineEdit.EchoMode.Password)

        form_layout.addRow(QLabel("Registered Email:"), self.email_input)
        form_layout.addRow(QLabel("Registered Phone:"), self.phone_input)
        form_layout.addRow(QLabel("New Password:"), self.new_pass_input)
        form_layout.addRow(QLabel("Confirm New Password:"), self.confirm_pass_input)
        
        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        self.reset_btn = QPushButton("Reset Password")
        self.reset_btn.clicked.connect(self.handle_reset)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.reset_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

    def handle_reset(self):
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        new_pass = self.new_pass_input.text()
        confirm_pass = self.confirm_pass_input.text()

        if not email or not phone or not new_pass or not confirm_pass:
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        if new_pass != confirm_pass:
            QMessageBox.warning(self, "Input Error", "New password and confirmation do not match.")
            return

        try:
            self.controller.forgot_password(email, phone, new_pass)
            QMessageBox.information(self, "Success", "Your password has been successfully reset. You can now login.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Reset Failed", str(e))


class ChangePasswordDialog(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle("Change Password")
        self.setMinimumWidth(350)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        form_layout = QFormLayout()
        
        self.old_pass_input = QLineEdit()
        self.old_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pass_input = QLineEdit()
        self.new_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pass_input = QLineEdit()
        self.confirm_pass_input.setEchoMode(QLineEdit.EchoMode.Password)

        form_layout.addRow(QLabel("Current Password:"), self.old_pass_input)
        form_layout.addRow(QLabel("New Password:"), self.new_pass_input)
        form_layout.addRow(QLabel("Confirm New Password:"), self.confirm_pass_input)
        
        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Update Password")
        self.save_btn.clicked.connect(self.handle_update)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

    def handle_update(self):
        old_pass = self.old_pass_input.text()
        new_pass = self.new_pass_input.text()
        confirm_pass = self.confirm_pass_input.text()

        if not old_pass or not new_pass or not confirm_pass:
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        if new_pass != confirm_pass:
            QMessageBox.warning(self, "Input Error", "New password and confirmation do not match.")
            return

        try:
            self.controller.change_password(old_pass, new_pass)
            QMessageBox.information(self, "Success", "Password updated successfully!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Update Failed", str(e))
