import sys
from PyQt6.QtWidgets import QApplication
from db_manager import DatabaseManager
from models.user_model import UserModel
from models.contact_model import ContactModel
from models.log_model import LogModel
from controllers.auth_controller import AuthController
from controllers.contact_controller import ContactController
from views.login_view import AuthContainer
from views.main_view import MainWindow
from views.styles import get_dark_stylesheet

class AppOrchestrator:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setStyleSheet(get_dark_stylesheet())

        # Initialize Database Manager
        self.db_manager = DatabaseManager()
        self.db_manager.initialize_database()

        # Initialize MVC Models
        self.user_model = UserModel(self.db_manager)
        self.contact_model = ContactModel(self.db_manager)
        self.log_model = LogModel(self.db_manager)

        # Initialize Controllers
        self.auth_controller = AuthController(self.user_model, self.log_model)
        self.contact_controller = ContactController(self.contact_model, self.log_model)

        self.auth_window = None
        self.main_window = None

    def start(self):
        """Launches the auth/login container."""
        self.show_login_screen()
        return self.app.exec()

    def show_login_screen(self):
        """Displays the Login/Register window container."""
        # 1. Instantiate and show auth screen first
        self.auth_window = AuthContainer(self.auth_controller)
        self.auth_window.login_successful.connect(self.on_login_success)
        self.auth_window.show()
        
        # 2. Close main window now
        if self.main_window:
            self.main_window.close()
            self.main_window = None

    def on_login_success(self, user_info):
        """Triggered upon successful user authentication."""
        # 1. Start and show the main dashboard window
        self.main_window = MainWindow(self.auth_controller, self.contact_controller)
        self.main_window.logout_requested.connect(self.on_logout)
        self.main_window.show()

        # 2. Close the auth window now
        if self.auth_window:
            self.auth_window.close()
            self.auth_window = None

    def on_logout(self):
        """Triggered upon user logging out from main dashboard."""
        self.show_login_screen()

def main():
    orchestrator = AppOrchestrator()
    sys.exit(orchestrator.start())

if __name__ == "__main__":
    main()
