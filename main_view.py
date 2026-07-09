from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QListWidget, 
                             QListWidgetItem, QSplitter, QComboBox, QMessageBox, 
                             QFileDialog, QStatusBar, QInputDialog, QApplication,
                             QDialog)
from PyQt6.QtCore import Qt, pyqtSignal
from views.dialogs import ContactFormDialog, ChangePasswordDialog
from views.admin_view import AdminDashboard
import webbrowser
import os
from utils.date_helper import to_vietnam_time

class ContactListItemWidget(QWidget):
    """Custom widget for rendering contacts in the QListWidget list."""
    def __init__(self, fullName, primaryPhone, groupName=None, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(3)
        self.setLayout(layout)

        name_label = QLabel(fullName)
        name_label.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: bold;")
        
        phone_label = QLabel(primaryPhone)
        phone_label.setStyleSheet("color: #9CA3AF; font-size: 12px;")

        row = QHBoxLayout()
        row.addWidget(name_label)
        row.addStretch()
        
        if groupName:
            group_label = QLabel(groupName)
            group_label.setStyleSheet(f"""
                color: #FFFFFF; 
                background-color: #374151; 
                font-size: 10px; 
                font-weight: bold; 
                padding: 2px 6px; 
                border-radius: 4px;
            """)
            row.addWidget(group_label)
            
        layout.addLayout(row)
        layout.addWidget(phone_label)


class MainWindow(QMainWindow):
    logout_requested = pyqtSignal()

    def __init__(self, auth_controller, contact_controller, parent=None):
        super().__init__(parent)
        self.auth = auth_controller
        self.contact_ctrl = contact_controller
        
        self.setWindowTitle("Phone Book Management System")
        self.setMinimumSize(850, 600)
        self.init_ui()
        self.refresh_contacts()

    def init_ui(self):
        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        central_widget.setLayout(main_layout)

        # Header Bar
        header = QWidget()
        header.setObjectName("headerBar")
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 15, 20, 15)
        header.setLayout(header_layout)

        app_title = QLabel("PHONE BOOK")
        app_title.setObjectName("appTitle")
        header_layout.addWidget(app_title)
        header_layout.addSpacing(20)

        # Greeting & Role
        user_info = self.auth.current_user
        name = user_info.get("fullName", "User")
        role = user_info.get("role", "Member")
        self.user_label = QLabel(f"Hello, <b>{name}</b> ({role})")
        self.user_label.setObjectName("userLabel")
        header_layout.addWidget(self.user_label)
        header_layout.addStretch()

        # Header Buttons
        self.admin_btn = QPushButton("Admin Control")
        self.admin_btn.setObjectName("btnAdmin")
        self.admin_btn.clicked.connect(self.open_admin_panel)
        # Only show admin button for Admin role
        if role != "Admin":
            self.admin_btn.setVisible(False)
        header_layout.addWidget(self.admin_btn)

        self.profile_btn = QPushButton("Edit Profile")
        self.profile_btn.setObjectName("btnHeader")
        self.profile_btn.clicked.connect(self.update_profile)
        header_layout.addWidget(self.profile_btn)

        self.passwd_btn = QPushButton("Security")
        self.passwd_btn.setObjectName("btnHeader")
        self.passwd_btn.clicked.connect(self.change_password)
        header_layout.addWidget(self.passwd_btn)

        self.logout_btn = QPushButton("Sign Out")
        self.logout_btn.setObjectName("btnHeaderHighlight")
        self.logout_btn.clicked.connect(self.handle_logout)
        header_layout.addWidget(self.logout_btn)

        main_layout.addWidget(header)

        # Splitter Layout (resizable left and right panels)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter, 1)

        # ----------------- Left Panel (Contacts list) -----------------
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(20, 15, 10, 15)
        left_layout.setSpacing(10)
        left_panel.setLayout(left_layout)

        # Search Bar (FR-05)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by Name or Phone...")
        self.search_input.setObjectName("searchInput")
        self.search_input.textChanged.connect(self.refresh_contacts) # Instantaneous filter as types
        left_layout.addWidget(self.search_input)

        # Group Category Quick Filters (FR-04)
        filter_layout = QHBoxLayout()
        self.group_filter_combo = QComboBox()
        self.group_filter_combo.addItems(["All Groups", "Family", "Work", "Friends"])
        self.group_filter_combo.currentTextChanged.connect(self.refresh_contacts)
        
        # Sort selection (FR-06)
        self.sort_combo = QComboBox()
        self.sort_combo.addItem("Name (A-Z)", ("fullName", "ASC"))
        self.sort_combo.addItem("Name (Z-A)", ("fullName", "DESC"))
        self.sort_combo.addItem("Date Added", ("createdAt", "DESC"))
        self.sort_combo.addItem("Phone Number", ("primaryPhone", "ASC"))
        self.sort_combo.currentIndexChanged.connect(self.refresh_contacts)

        filter_layout.addWidget(QLabel("Filter:"))
        filter_layout.addWidget(self.group_filter_combo)
        filter_layout.addWidget(QLabel("Sort:"))
        filter_layout.addWidget(self.sort_combo)
        left_layout.addLayout(filter_layout)

        # Contact List
        self.contact_list = QListWidget()
        # Enable multi-selection for delete actions (FR-03)
        self.contact_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.contact_list.currentItemChanged.connect(self.on_contact_selected)
        left_layout.addWidget(self.contact_list)

        # Bottom buttons for Left Panel
        list_actions = QHBoxLayout()
        self.add_btn = QPushButton("Add Contact")
        self.add_btn.setObjectName("btnPrimary")
        self.add_btn.clicked.connect(self.open_add_dialog)
        
        self.del_btn = QPushButton("Delete Selected")
        self.del_btn.setObjectName("btnDanger")
        self.del_btn.clicked.connect(self.delete_selected_contacts)

        list_actions.addWidget(self.add_btn)
        list_actions.addWidget(self.del_btn)
        left_layout.addLayout(list_actions)

        splitter.addWidget(left_panel)

        # ----------------- Right Panel (Contact details view) -----------------
        right_panel = QWidget()
        self.right_layout = QVBoxLayout()
        self.right_layout.setContentsMargins(10, 15, 20, 15)
        right_panel.setLayout(self.right_layout)

        # Placeholder Detail View
        self.placeholder_label = QLabel("Select a contact to view full details")
        self.placeholder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.placeholder_label.setObjectName("placeholderLabel")
        self.right_layout.addWidget(self.placeholder_label)

        # Detail Panel Widget (hidden initially)
        self.detail_widget = QWidget()
        self.detail_widget.setObjectName("detailWidget")
        detail_widget_layout = QVBoxLayout()
        detail_widget_layout.setContentsMargins(20, 20, 20, 20)
        detail_widget_layout.setSpacing(15)
        self.detail_widget.setLayout(detail_widget_layout)

        # Contact Info Labels
        self.detail_name = QLabel()
        self.detail_name.setObjectName("detailName")
        detail_widget_layout.addWidget(self.detail_name)

        self.detail_group = QLabel()
        self.detail_group.setObjectName("detailGroupTag")
        detail_widget_layout.addWidget(self.detail_group)

        # Phone layout (clickable link, FR-12)
        phone_row = QHBoxLayout()
        phone_row.addWidget(QLabel("<b>Phone:</b>"))
        self.detail_phone = QPushButton()
        self.detail_phone.setObjectName("detailLink")
        self.detail_phone.clicked.connect(self.trigger_phone_call)
        phone_row.addWidget(self.detail_phone)
        phone_row.addStretch()
        detail_widget_layout.addLayout(phone_row)

        # Email layout (clickable link, FR-12)
        email_row = QHBoxLayout()
        email_row.addWidget(QLabel("<b>Email:</b>"))
        self.detail_email = QPushButton()
        self.detail_email.setObjectName("detailLink")
        self.detail_email.clicked.connect(self.trigger_email_composer)
        email_row.addWidget(self.detail_email)
        email_row.addStretch()
        detail_widget_layout.addLayout(email_row)

        # Address & Notes
        self.detail_address = QLabel()
        self.detail_address.setWordWrap(True)
        detail_widget_layout.addWidget(self.detail_address)

        self.detail_notes = QLabel()
        self.detail_notes.setWordWrap(True)
        detail_widget_layout.addWidget(self.detail_notes)

        self.detail_created = QLabel()
        self.detail_created.setStyleSheet("color: #9CA3AF; font-size: 11px;")
        detail_widget_layout.addWidget(self.detail_created)
        
        detail_widget_layout.addStretch()

        # Contact specific actions
        contact_actions = QHBoxLayout()
        self.edit_btn = QPushButton("Edit Contact")
        self.edit_btn.setObjectName("btnSecondary")
        self.edit_btn.clicked.connect(self.open_edit_dialog)
        
        self.call_mock_btn = QPushButton("Call")
        self.call_mock_btn.setObjectName("btnPrimary")
        self.call_mock_btn.clicked.connect(self.trigger_phone_call)

        self.email_mock_btn = QPushButton("Send Email")
        self.email_mock_btn.setObjectName("btnPrimary")
        self.email_mock_btn.clicked.connect(self.trigger_email_composer)

        contact_actions.addWidget(self.edit_btn)
        contact_actions.addWidget(self.call_mock_btn)
        contact_actions.addWidget(self.email_mock_btn)
        detail_widget_layout.addLayout(contact_actions)

        self.right_layout.addWidget(self.detail_widget)
        self.detail_widget.setVisible(False)

        splitter.addWidget(right_panel)

        # Set default size percentages (35% list, 65% details)
        splitter.setSizes([300, 550])

        # Bottom Backup/Restore Row (FR-11)
        backup_bar = QWidget()
        backup_bar.setObjectName("backupBar")
        backup_layout = QHBoxLayout()
        backup_layout.setContentsMargins(20, 5, 20, 5)
        backup_bar.setLayout(backup_layout)

        self.export_btn = QPushButton("Export Backup (CSV/VCF)")
        self.export_btn.setObjectName("btnBackup")
        self.export_btn.clicked.connect(self.export_backup)
        backup_layout.addWidget(self.export_btn)

        self.import_btn = QPushButton("Import Backup")
        self.import_btn.setObjectName("btnBackup")
        self.import_btn.clicked.connect(self.import_backup)
        backup_layout.addWidget(self.import_btn)
        backup_layout.addStretch()

        main_layout.addWidget(backup_bar)

        # Status Bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("System Ready")

    # --- UI Controller Integration ---

    def refresh_contacts(self):
        try:
            userId = self.auth.current_user["userId"]
            search_query = self.search_input.text().strip()
            group_filter = self.group_filter_combo.currentText()
            if group_filter == "All Groups":
                group_filter = "All"
                
            sort_data = self.sort_combo.currentData() or ("fullName", "ASC")
            sort_field, sort_order = sort_data

            self.contacts_data = self.contact_ctrl.get_contacts(
                userId=userId,
                search_keyword=search_query,
                group_name=group_filter,
                sort_field=sort_field,
                sort_order=sort_order
            )

            # Store selection index to restore it if possible
            current_row = self.contact_list.currentRow()

            self.contact_list.clear()
            for c in self.contacts_data:
                item = QListWidgetItem()
                # Store contactId inside the item custom roles
                item.setData(Qt.ItemDataRole.UserRole, c["contactId"])
                
                custom_widget = ContactListItemWidget(c["fullName"], c["primaryPhone"], c.get("groupName"))
                item.setSizeHint(custom_widget.sizeHint())
                
                self.contact_list.addItem(item)
                self.contact_list.setItemWidget(item, custom_widget)

            # Restore details panel or hide it
            if self.contact_list.count() == 0:
                self.placeholder_label.setVisible(True)
                self.detail_widget.setVisible(False)
            elif current_row >= 0 and current_row < self.contact_list.count():
                self.contact_list.setCurrentRow(current_row)
            else:
                self.placeholder_label.setVisible(True)
                self.detail_widget.setVisible(False)

        except Exception as e:
            self.statusBar.showMessage(f"Error loading contacts: {str(e)}")

    def on_contact_selected(self, current_item, previous_item):
        if not current_item:
            self.placeholder_label.setVisible(True)
            self.detail_widget.setVisible(False)
            return

        contact_id = current_item.data(Qt.ItemDataRole.UserRole)
        # Find matching contact from data list
        contact = next((c for c in self.contacts_data if c["contactId"] == contact_id), None)
        
        if contact:
            self.selected_contact = contact
            self.placeholder_label.setVisible(False)
            self.detail_widget.setVisible(True)

            self.detail_name.setText(contact["fullName"])
            self.detail_group.setText(contact.get("groupName") or "General Group")
            self.detail_phone.setText(contact["primaryPhone"])
            self.detail_email.setText(contact["email"] or "No Email Provided")
            
            # Address and Notes formatted display
            self.detail_address.setText(f"<b>Address:</b> {contact['address'] or 'N/A'}")
            
            notes = contact["notes"] or ""
            # Highlight secondary phone numbers in notes visually
            notes_html = notes.replace("\n", "<br>")
            self.detail_notes.setText(f"<b>Notes:</b><br>{notes_html or 'N/A'}")
            
            self.detail_created.setText(f"Added On: {to_vietnam_time(contact['createdAt'])}")

    def open_add_dialog(self):
        userId = self.auth.current_user["userId"]
        dialog = ContactFormDialog(self.contact_ctrl, userId, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_contacts()
            self.statusBar.showMessage("Contact added successfully.")

    def open_edit_dialog(self):
        if not hasattr(self, 'selected_contact') or not self.selected_contact:
            return
        
        userId = self.auth.current_user["userId"]
        dialog = ContactFormDialog(self.contact_ctrl, userId, contact_data=self.selected_contact, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # We must refresh the details panel as well by trigger selection re-run
            self.refresh_contacts()
            self.statusBar.showMessage("Contact updated successfully.")

    def delete_selected_contacts(self):
        selected_items = self.contact_list.selectedItems()
        if not selected_items:
            QMessageBox.information(self, "No Selection", "Please select one or more contacts to delete.")
            return

        # Confirm delete (FR-03)
        count = len(selected_items)
        reply = QMessageBox.warning(
            self, 
            "Confirm Deletion", 
            f"Are you sure you want to delete the {count} selected contact(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            userId = self.auth.current_user["userId"]
            contact_ids = [item.data(Qt.ItemDataRole.UserRole) for item in selected_items]
            
            # Retrieve names for natural language feedback
            deleted_names = []
            for cid in contact_ids:
                c = next((item for item in self.contacts_data if item["contactId"] == cid), None)
                if c:
                    deleted_names.append(c["fullName"])
                    
            try:
                self.contact_ctrl.delete_contacts(userId, contact_ids)
                self.refresh_contacts()
                if len(deleted_names) == 1:
                    self.statusBar.showMessage(f"Successfully deleted {deleted_names[0]}.")
                else:
                    self.statusBar.showMessage(f"Successfully deleted {len(deleted_names)} contacts.")
            except Exception as e:
                QMessageBox.critical(self, "Delete Failed", f"Could not delete contacts: {str(e)}")

    def trigger_phone_call(self):
        """Initiates call or copies phone (FR-12)"""
        phone = self.detail_phone.text()
        if not phone or phone == "No Phone":
            return
        
        # Mocks initiating dialer and copy to clipboard
        clipboard = QApplication.clipboard()
        clipboard.setText(phone)
        self.statusBar.showMessage(f"Call Mock: dialing {phone}... (Number copied to clipboard)")
        
        try:
            # Standard Windows protocol handler for making a phone call
            webbrowser.open(f"tel:{phone}")
        except Exception:
            pass

    def trigger_email_composer(self):
        """Launches mail composer (FR-12)"""
        email = self.detail_email.text()
        if not email or email == "No Email Provided":
            return
        
        self.statusBar.showMessage(f"Opening mail composer for: {email}")
        try:
            # Standard email composer protocol handler
            webbrowser.open(f"mailto:{email}")
        except Exception as e:
            QMessageBox.warning(self, "Email Launcher Failed", f"Could not open default mail client: {str(e)}")

    # --- Profile & Account management ---

    def update_profile(self):
        user = self.auth.current_user
        
        # Prompt for Name
        new_name, ok1 = QInputDialog.getText(self, "Update Profile", "Full Name:", text=user["fullName"])
        if not ok1 or not new_name.strip():
            return
            
        # Prompt for Email
        new_email, ok2 = QInputDialog.getText(self, "Update Profile", "Email Address:", text=user["email"])
        if not ok2 or not new_email.strip():
            return
            
        # Prompt for Phone
        new_phone, ok3 = QInputDialog.getText(self, "Update Profile", "Phone Number:", text=user["phone"])
        if not ok3 or not new_phone.strip():
            return

        try:
            updated_user = self.auth.update_profile(new_name, new_email, new_phone)
            self.user_label.setText(f"Hello, <b>{updated_user['fullName']}</b> ({updated_user['role']})")
            QMessageBox.information(self, "Profile Updated", f"Profile updated successfully.")
            self.refresh_contacts()
        except Exception as e:
            QMessageBox.critical(self, "Profile Update Failed", str(e))

    def change_password(self):
        dialog = ChangePasswordDialog(self.auth, self)
        dialog.exec()

    def handle_logout(self):
        reply = QMessageBox.question(
            self, 
            "Sign Out", 
            "Are you sure you want to log out of the Phone Book system?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.auth.logout()
            self.logout_requested.emit()

    # --- Backup & Restore (FR-11) ---

    def export_backup(self):
        # Choose format type via dialog
        items = ["CSV File (*.csv)", "vCard File (*.vcf)"]
        selected_filter, ok = QInputDialog.getItem(self, "Export Format", "Choose export file format:", items, 0, False)
        if not ok:
            return

        is_csv = "csv" in selected_filter.lower()
        ext = "csv" if is_csv else "vcf"
        
        filepath, _ = QFileDialog.getSaveFileName(self, "Save Contact Backup", f"contacts_backup.{ext}", selected_filter)
        if not filepath:
            return

        userId = self.auth.current_user["userId"]
        try:
            success, msg = self.contact_ctrl.export_backup(userId, filepath, ext)
            if success:
                QMessageBox.information(self, "Backup Successful", f"Contacts exported successfully to:\n{os.path.basename(filepath)}")
                self.statusBar.showMessage("Backup exported successfully.")
            else:
                QMessageBox.warning(self, "Export Warning", msg)
        except Exception as e:
            QMessageBox.critical(self, "Backup Failed", f"Export failed: {str(e)}")

    def import_backup(self):
        items = ["CSV File (*.csv)", "vCard File (*.vcf)"]
        selected_filter, ok = QInputDialog.getItem(self, "Import Format", "Choose file type to import:", items, 0, False)
        if not ok:
            return

        is_csv = "csv" in selected_filter.lower()
        ext = "csv" if is_csv else "vcf"

        filepath, _ = QFileDialog.getOpenFileName(self, "Select Backup File to Import", "", selected_filter)
        if not filepath:
            return

        userId = self.auth.current_user["userId"]
        try:
            success, msg = self.contact_ctrl.import_backup(userId, filepath, ext)
            if success:
                QMessageBox.information(self, "Import Successful", msg)
                self.refresh_contacts()
                self.statusBar.showMessage("Backup imported successfully.")
            else:
                QMessageBox.warning(self, "Import Skipped", msg)
        except Exception as e:
            QMessageBox.critical(self, "Import Failed", f"Failed to restore: {str(e)}")

    # --- Admin View navigation ---

    def open_admin_panel(self):
        # Ensure only Admin gets this panel
        if self.auth.current_user["role"] != "Admin":
            QMessageBox.critical(self, "Access Denied", "Only administrators can access this dashboard.")
            return

        # Initialize the admin view
        admin_db = self.auth.user_model.db
        log_model = self.contact_ctrl.log_model
        user_model = self.auth.user_model
        admin_id = self.auth.current_user["userId"]

        # Create self-contained Window
        self.admin_window = AdminDashboard(user_model, log_model, admin_id, parent=self)
        self.admin_window.setWindowModality(Qt.WindowModality.WindowModal)
        self.admin_window.show()
