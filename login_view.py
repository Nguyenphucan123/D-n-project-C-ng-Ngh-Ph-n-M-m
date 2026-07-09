from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QStackedWidget, QMessageBox)
from PyQt6.QtCore import pyqtSignal, Qt
from views.dialogs import ForgotPasswordDialog, DbConfigDialog

class LoginWidget(QWidget):
    login_success = pyqtSignal(dict)
    switch_to_register = pyqtSignal()

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(15)
        self.setLayout(layout)

        # Title/Logo header
        title_label = QLabel("PHONE BOOK")
        title_label.setObjectName("authTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        subtitle_label = QLabel("Secure Directory Management")
        subtitle_label.setObjectName("authSubtitle")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addSpacing(10)

        # Inputs
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Phone Number (Username)")
        self.phone_input.setObjectName("authInput")
        layout.addWidget(self.phone_input)

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setObjectName("authInput")
        # Allow hitting Enter to login
        self.pass_input.returnPressed.connect(self.handle_login)
        layout.addWidget(self.pass_input)

        # Action Buttons
        self.login_btn = QPushButton("Sign In")
        self.login_btn.setObjectName("authBtnPrimary")
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)

        # Recovery and Config Row
        links_layout = QHBoxLayout()
        
        self.forgot_btn = QPushButton("Forgot Password?")
        self.forgot_btn.setObjectName("authLinkBtn")
        self.forgot_btn.clicked.connect(self.open_forgot_dialog)
        
        self.db_config_btn = QPushButton("DB Config")
        self.db_config_btn.setObjectName("authLinkBtn")
        self.db_config_btn.clicked.connect(self.open_db_config)

        links_layout.addWidget(self.forgot_btn)
        links_layout.addStretch()
        links_layout.addWidget(self.db_config_btn)
        layout.addLayout(links_layout)

        layout.addSpacing(15)
        
        # Registration redirect
        reg_layout = QHBoxLayout()
        reg_label = QLabel("Don't have an account?")
        reg_label.setObjectName("authText")
        self.register_btn = QPushButton("Sign Up")
        self.register_btn.setObjectName("authLinkBtnHighlight")
        self.register_btn.clicked.connect(self.switch_to_register.emit)
        
        reg_layout.addStretch()
        reg_layout.addWidget(reg_label)
        reg_layout.addWidget(self.register_btn)
        reg_layout.addStretch()
        layout.addLayout(reg_layout)

    def handle_login(self):
        phone = self.phone_input.text().strip()
        password = self.pass_input.text()

        try:
            user = self.controller.login(phone, password)
            self.login_success.emit(user)
        except ValueError as e:
            QMessageBox.warning(self, "Login Error", str(e))
        except Exception as e:
            QMessageBox.critical(self, "System Error", f"Database connection error or crash: {str(e)}\n\nCheck your DB configuration.")

    def open_forgot_dialog(self):
        dialog = ForgotPasswordDialog(self.controller, self)
        dialog.exec()

    def open_db_config(self):
        dialog = DbConfigDialog(self)
        dialog.exec()


class RegisterWidget(QWidget):
    switch_to_login = pyqtSignal()
    register_success = pyqtSignal(dict) # Automatically login upon successful registration

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(15)
        self.setLayout(layout)

        # Title
        title_label = QLabel("CREATE ACCOUNT")
        title_label.setObjectName("authTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        subtitle_label = QLabel("Join to start managing contacts")
        subtitle_label.setObjectName("authSubtitle")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addSpacing(10)

        # Inputs
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")
        self.name_input.setObjectName("authInput")
        layout.addWidget(self.name_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email Address")
        self.email_input.setObjectName("authInput")
        layout.addWidget(self.email_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Phone Number (Username)")
        self.phone_input.setObjectName("authInput")
        layout.addWidget(self.phone_input)

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password (min 6 characters)")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setObjectName("authInput")
        layout.addWidget(self.pass_input)

        self.confirm_pass_input = QLineEdit()
        self.confirm_pass_input.setPlaceholderText("Confirm Password")
        self.confirm_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pass_input.setObjectName("authInput")
        layout.addWidget(self.confirm_pass_input)

        # Buttons
        self.register_btn = QPushButton("Sign Up")
        self.register_btn.setObjectName("authBtnPrimary")
        self.register_btn.clicked.connect(self.handle_register)
        layout.addWidget(self.register_btn)

        layout.addSpacing(10)

        # Redirect to login
        login_layout = QHBoxLayout()
        login_label = QLabel("Already have an account?")
        login_label.setObjectName("authText")
        self.back_to_login_btn = QPushButton("Sign In")
        self.back_to_login_btn.setObjectName("authLinkBtnHighlight")
        self.back_to_login_btn.clicked.connect(self.switch_to_login.emit)

        login_layout.addStretch()
        login_layout.addWidget(login_label)
        login_layout.addWidget(self.back_to_login_btn)
        login_layout.addStretch()
        layout.addLayout(login_layout)

    def handle_register(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        password = self.pass_input.text()
        confirm = self.confirm_pass_input.text()

        if not name or not email or not phone or not password or not confirm:
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        if password != confirm:
            QMessageBox.warning(self, "Input Error", "Passwords do not match.")
            return

        try:
            # Register user
            user_id, role = self.controller.register(name, email, phone, password)
            
            # Auto login user immediately
            user = self.controller.login(phone, password)
            
            QMessageBox.information(
                self, 
                "Success", 
                f"Successfully registered account for {name}!"
            )
            self.register_success.emit(user)
        except ValueError as e:
            QMessageBox.warning(self, "Registration Error", str(e))
        except Exception as e:
            QMessageBox.critical(self, "System Error", f"Registration failed: {str(e)}")



class AuthContainer(QWidget):
    login_successful = pyqtSignal(dict)

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle("Phone Book Management System")
        self.setMinimumSize(420, 520)
        self.setMaximumSize(500, 650)
        
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.main_layout)

        self.stacked_widget = QStackedWidget()
        
        self.login_widget = LoginWidget(self.controller, self)
        self.register_widget = RegisterWidget(self.controller, self)

        # Signals
        self.login_widget.login_success.connect(self.login_successful.emit)
        self.login_widget.switch_to_register.connect(lambda: self.stacked_widget.setCurrentIndex(1))

        self.register_widget.register_success.connect(self.login_successful.emit)
        self.register_widget.switch_to_login.connect(lambda: self.stacked_widget.setCurrentIndex(0))

        self.stacked_widget.addWidget(self.login_widget)
        self.stacked_widget.addWidget(self.register_widget)

        self.main_layout.addWidget(self.stacked_widget)
