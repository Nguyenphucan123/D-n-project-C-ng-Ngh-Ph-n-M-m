def get_dark_stylesheet():
    return """
    /* Global Styles */
    QMainWindow, QDialog, QWidget {
        background-color: #0F172A; /* Slate 900 */
        color: #F8FAFC; /* Slate 50 */
        font-family: 'Segoe UI', -apple-system, sans-serif;
    }

    /* Auth Screens Styles */
    QLabel#authTitle {
        font-size: 26px;
        font-weight: 800;
        color: #6366F1; /* Indigo 500 */
        letter-spacing: 1px;
    }

    QLabel#authSubtitle {
        font-size: 13px;
        color: #94A3B8; /* Slate 400 */
    }

    QLineEdit#authInput {
        background-color: #1E293B; /* Slate 800 */
        border: 1px solid #334155; /* Slate 700 */
        border-radius: 6px;
        padding: 10px 14px;
        color: #F8FAFC;
        font-size: 14px;
    }

    QLineEdit#authInput:focus {
        border: 1.5px solid #6366F1;
        background-color: #0F172A;
    }

    QPushButton#authBtnPrimary {
        background-color: #4F46E5; /* Indigo 600 */
        color: #FFFFFF;
        font-size: 14px;
        font-weight: bold;
        border: none;
        border-radius: 6px;
        padding: 12px;
    }

    QPushButton#authBtnPrimary:hover {
        background-color: #4338CA; /* Indigo 700 */
    }

    QPushButton#authBtnPrimary:pressed {
        background-color: #3730A3; /* Indigo 800 */
    }

    QPushButton#authLinkBtn {
        background: transparent;
        border: none;
        color: #94A3B8;
        font-size: 12px;
        text-align: left;
        padding: 2px;
    }

    QPushButton#authLinkBtn:hover {
        color: #F8FAFC;
        text-decoration: underline;
    }

    QPushButton#authLinkBtnHighlight {
        background: transparent;
        border: none;
        color: #6366F1;
        font-size: 13px;
        font-weight: bold;
        padding: 2px;
    }

    QPushButton#authLinkBtnHighlight:hover {
        color: #818CF8;
        text-decoration: underline;
    }

    QLabel#authText {
        color: #94A3B8;
        font-size: 13px;
    }

    /* Main Window Styles */
    QWidget#headerBar {
        background-color: #1E293B; /* Slate 800 */
        border-bottom: 1px solid #334155;
    }

    QLabel#appTitle {
        font-size: 18px;
        font-weight: 900;
        color: #6366F1;
        letter-spacing: 1px;
    }

    QLabel#userLabel {
        font-size: 13px;
        color: #CBD5E1; /* Slate 300 */
    }

    /* Input & Search Fields */
    QLineEdit#searchInput {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 8px 12px;
        color: #F8FAFC;
        font-size: 13px;
    }

    QLineEdit#searchInput:focus {
        border: 1px solid #6366F1;
        background-color: #0F172A;
    }

    QComboBox {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 4px;
        padding: 6px 10px;
        color: #F8FAFC;
    }

    QComboBox:focus {
        border: 1px solid #6366F1;
    }

    QComboBox QAbstractItemView {
        background-color: #1E293B;
        border: 1px solid #334155;
        selection-background-color: #4F46E5;
        color: #F8FAFC;
    }

    /* Contact List widget */
    QListWidget {
        background-color: #0F172A;
        border: 1px solid #334155;
        border-radius: 6px;
    }

    QListWidget::item {
        background-color: #1E293B;
        margin: 4px 6px;
        border-radius: 6px;
        border: 1px solid transparent;
    }

    QListWidget::item:hover {
        background-color: #334155;
        border: 1px solid #475569;
    }

    QListWidget::item:selected {
        background-color: #4F46E5;
        border: 1px solid #6366F1;
    }

    /* Buttons */
    QPushButton#btnHeader, QPushButton#btnHeaderHighlight {
        font-size: 12px;
        font-weight: bold;
        padding: 6px 12px;
        border-radius: 4px;
    }

    QPushButton#btnHeader {
        background-color: #334155;
        color: #E2E8F0;
        border: 1px solid #475569;
    }

    QPushButton#btnHeader:hover {
        background-color: #475569;
        color: #FFFFFF;
    }

    QPushButton#btnHeaderHighlight {
        background-color: #4F46E5;
        color: #FFFFFF;
        border: none;
    }

    QPushButton#btnHeaderHighlight:hover {
        background-color: #4338CA;
    }

    QPushButton#btnAdmin {
        background-color: #10B981; /* Emerald 500 */
        color: #FFFFFF;
        font-weight: bold;
        font-size: 12px;
        border: none;
        border-radius: 4px;
        padding: 6px 12px;
    }

    QPushButton#btnAdmin:hover {
        background-color: #059669;
    }

    QPushButton#btnPrimary, QPushButton#btnSecondary, QPushButton#btnDanger {
        font-weight: bold;
        border-radius: 6px;
        padding: 8px 16px;
        font-size: 13px;
    }

    QPushButton#btnPrimary {
        background-color: #4F46E5;
        color: white;
        border: none;
    }

    QPushButton#btnPrimary:hover {
        background-color: #4338CA;
    }

    QPushButton#btnSecondary {
        background-color: #334155;
        color: #F1F5F9;
        border: 1px solid #475569;
    }

    QPushButton#btnSecondary:hover {
        background-color: #475569;
    }

    QPushButton#btnDanger {
        background-color: #EF4444; /* Red 500 */
        color: white;
        border: none;
    }

    QPushButton#btnDanger:hover {
        background-color: #DC2626;
    }

    QPushButton#btnBackup {
        background-color: #1E293B;
        color: #94A3B8;
        border: 1px dashed #475569;
        border-radius: 4px;
        padding: 6px 14px;
        font-size: 12px;
    }

    QPushButton#btnBackup:hover {
        color: #F8FAFC;
        background-color: #334155;
        border: 1px solid #6366F1;
    }

    /* Detail Panel */
    QWidget#detailWidget {
        background-color: #1E293B;
        border-radius: 8px;
        border: 1px solid #334155;
    }

    QLabel#placeholderLabel {
        color: #64748B;
        font-size: 15px;
        font-style: italic;
    }

    QLabel#detailName {
        font-size: 22px;
        font-weight: 800;
        color: #FFFFFF;
    }

    QLabel#detailGroupTag {
        color: #FFFFFF; 
        background-color: #6366F1; 
        font-size: 11px; 
        font-weight: bold; 
        padding: 4px 10px; 
        border-radius: 12px;
        align-self: flex-start;
    }

    QPushButton#detailLink {
        background: transparent;
        border: none;
        color: #38BDF8; /* Sky 400 */
        font-size: 14px;
        font-weight: bold;
        text-align: left;
        padding: 0px;
    }

    QPushButton#detailLink:hover {
        color: #7DD3FC;
        text-decoration: underline;
    }

    /* Table styles */
    QTableWidget {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 6px;
        gridline-color: #334155;
    }

    QTableWidget::item {
        padding: 8px;
        color: #E2E8F0;
    }

    QTableWidget::item:selected {
        background-color: #4F46E5;
        color: white;
    }

    QHeaderView::section {
        background-color: #0F172A;
        color: #94A3B8;
        padding: 8px;
        font-weight: bold;
        border: 1px solid #334155;
    }

    /* Tabs */
    QTabWidget::pane {
        border: 1px solid #334155;
        background-color: #1E293B;
        border-radius: 6px;
    }

    QTabBar::tab {
        background-color: #0F172A;
        color: #94A3B8;
        padding: 8px 16px;
        margin-right: 4px;
        border-top-left-radius: 4px;
        border-top-right-radius: 4px;
        border: 1px solid #334155;
        border-bottom: none;
    }

    QTabBar::tab:selected {
        background-color: #1E293B;
        color: #FFFFFF;
        border-bottom: 2px solid #6366F1;
    }

    QTabBar::tab:hover {
        background-color: #334155;
        color: #F8FAFC;
    }

    QGroupBox {
        font-weight: bold;
        border: 1px solid #334155;
        border-radius: 6px;
        margin-top: 12px;
        padding-top: 16px;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top left;
        left: 10px;
        padding: 0 5px;
        color: #6366F1;
    }

    /* Scrollbar Styling */
    QScrollBar:vertical {
        border: none;
        background-color: #0F172A;
        width: 10px;
        margin: 0px;
    }

    QScrollBar::handle:vertical {
        background-color: #475569;
        min-height: 20px;
        border-radius: 5px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: #64748B;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        border: none;
        background: none;
    }
    """
