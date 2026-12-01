"""Settings menu (gear icon) and its three pages: privacy, about, imprint."""

import flet as ft

from app.core.constants import (
    APP_CONTACT_EMAIL,
    APP_NAME,
    APP_PUBLISHER_NAME,
    APP_VERSION,
    UI_PAGE_BG,
    UI_TEXT_DARK,
)

from .widgets import (
    RETURN_ROUTE_KEY,
    SETTINGS_ROUTES,
    email_link,
    is_settings_route,
    muted,
    name_value_rows,
    paragraph,
    section,
    settings_page,
    title_text,
    web_link,
)

DEVELOPER_TEAM = [
    "Lukas Fink",
    "Elsherif Ibrahim",
    "Noman Hadi",
    "Stangelberger Simon",
    "Emre Kilic",
]

# Read from the installed package metadata / font file (Flet 1.0.5, qrcode 8.2, Pillow 13.0,
# opencv-python 5.0, NumPy, certifi). Re-check when dependencies change.
OPEN_SOURCE_LICENSES = [
    ("Flet, flet-camera, flet-permission-handler", "Apache-2.0"),
    ("Flutter", "BSD-3-Clause"),
    ("qrcode", "BSD"),
    ("Pillow", "MIT-CMU"),
    ("OpenCV (opencv-python)", "Apache-2.0"),
    ("NumPy", "BSD-3-Clause"),
    ("certifi", "MPL-2.0"),
    ("Inter (font), © The Inter Project Authors", "SIL OFL 1.1"),
]


# ================== APP BAR WITH GEAR MENU ==================


def settings_menu_button(page: ft.Page) -> ft.PopupMenuButton:
    """Small gear icon that opens the three settings entries."""

    def open_page(key: str):
        async def handler(_e=None):
            if not is_settings_route(page.route):
                page.session.store.set(RETURN_ROUTE_KEY, page.route or "/")
            await page.push_route(SETTINGS_ROUTES[key])

        return handler

    return ft.PopupMenuButton(
        icon=ft.Icons.SETTINGS_OUTLINED,
        icon_size=20,
        icon_color=UI_TEXT_DARK,
        tooltip="Settings",
        bgcolor=ft.Colors.WHITE,
        items=[
            ft.PopupMenuItem(
                content="Privacy Policy",
                icon=ft.Icons.PRIVACY_TIP_OUTLINED,
                on_click=open_page("privacy"),
            ),
            ft.PopupMenuItem(
                content="About",
                icon=ft.Icons.INFO_OUTLINE,
                on_click=open_page("about"),
            ),
            ft.PopupMenuItem(
                content="Legal Notice",
                icon=ft.Icons.GAVEL_OUTLINED,
                on_click=open_page("imprint"),
            ),
        ],
    )


def main_appbar(page: ft.Page) -> ft.AppBar:
    """Slim app bar for the main tabs; only holds the gear in the top right."""
    return ft.AppBar(
        bgcolor=UI_PAGE_BG,
        elevation=0,
        toolbar_height=44,
        automatically_imply_leading=False,
        actions=[settings_menu_button(page), ft.Container(width=8)],
    )


# ================== PRIVACY ==================


def privacy_view(page: ft.Page) -> ft.View:
    return settings_page(
        page,
        route=SETTINGS_ROUTES["privacy"],
        title=title_text(("PRIVACY", ft.FontWeight.W_700), ("POLICY", ft.FontWeight.W_300)),
        sections=[
            section(
                "Overview",
                paragraph(
                    f"{APP_NAME} does not use accounts, advertising, or analytics. "
                    "The app does not send data to servers or third parties. "
                    "The app processes data on your device for its own features."
                ),
            ),
            section(
                "Stored data",
                paragraph(
                    "The app saves a QR code locally only when you choose SAVE or Save sequence. "
                    "It stores the content, type, image, category, favorite status, and timestamp."
                ),
            ),
            section(
                "Camera",
                paragraph(
                    "The app uses the camera only to scan QR codes under Receive file. "
                    "The app requests camera access, which you can revoke at any time in your device settings. "
                    "The app processes images on your device without storing or transmitting them. "
                    "The app does not record audio."
                ),
            ),
            section(
                "QR code transfers",
                paragraph(
                    "The sending device displays a sequence of QR codes, and the receiving device scans them with its camera. "
                    "The transfer does not use a network. "
                    "The app saves a received file when you choose Save file. "
                    "When you choose SHARE or Open in another app, the selected app receives the data. "
                    "That app’s privacy policy applies."
                ),
            ),
            section(
                "Deleting data",
                paragraph(
                    "Use the trash icon in My Codes to delete individual saved QR codes. "
                    "Clear the app’s data or uninstall it to remove all other data."
                ),
            ),
            section(
                "Contact and your rights",
                paragraph(
                    "Under the GDPR, you have the right to access, correct, or erase your data, restrict its processing, "
                    "request data portability, object to processing, and lodge a complaint with the relevant supervisory authority. "
                    "In Austria, this is the Austrian Data Protection Authority."
                ),
                web_link("dsb.gv.at", "https://www.dsb.gv.at"),
                paragraph("Contact us with any questions."),
                email_link(APP_CONTACT_EMAIL),
            ),
            section(
                "Data controller",
                paragraph(APP_PUBLISHER_NAME),
            ),
        ],
    )


# ================== ABOUT ==================


def about_view(page: ft.Page) -> ft.View:
    return settings_page(
        page,
        route=SETTINGS_ROUTES["about"],
        title=title_text(("ABOUT", ft.FontWeight.W_700), ("THE APP", ft.FontWeight.W_300)),
        sections=[
            section(
                APP_NAME,
                paragraph(
                    f"{APP_NAME} creates QR codes from text, saves them locally, and transfers files "
                    "between two devices using a sequence of QR codes."
                ),
                muted(f"Version {APP_VERSION}"),
            ),
            section(
                "Development team",
                *[paragraph(name) for name in DEVELOPER_TEAM],
            ),
            section(
                "Open-source licenses",
                paragraph(f"{APP_NAME} uses the following open-source software."),
                name_value_rows(OPEN_SOURCE_LICENSES),
            ),
        ],
    )


# ================== IMPRINT ==================


def imprint_view(page: ft.Page) -> ft.View:
    return settings_page(
        page,
        route=SETTINGS_ROUTES["imprint"],
        title=title_text(("LEGAL NOTICE", ft.FontWeight.W_700)),
        sections=[
            section(
                "Publisher",
                paragraph(APP_PUBLISHER_NAME),
            ),
            section(
                "Contact",
                email_link(APP_CONTACT_EMAIL),
            ),
            section(
                "Project",
                paragraph(
                    f"{APP_NAME} is published as part of a school project at FH Technikum Wien. "
                    "The project is noncommercial and has no company affiliation."
                ),
            ),
        ],
    )
