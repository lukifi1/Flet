import flet as ft

from app.core.constants import UI_TEXT_DARK, UI_TEXT_MUTED

TUTORIAL_SEEN_KEY = "transfer_tutorial_seen"


def transfer_view(page: ft.Page) -> ft.View:
    async def open_sender(e):
        await page.push_route("/")

    async def open_receiver(e):
        await page.push_route("/receive")

    def show_tutorial(e):
        tutorial.visible = True
        help_button.visible = False
        page.update()

    def close_tutorial(e):
        page.session.store.set(TUTORIAL_SEEN_KEY, True)
        tutorial.visible = False
        help_button.visible = True
        page.update()

    tutorial_seen = bool(page.session.store.get(TUTORIAL_SEEN_KEY))
    help_button = ft.TextButton(
        "Anleitung anzeigen",
        icon=ft.Icons.HELP_OUTLINE,
        on_click=show_tutorial,
        visible=tutorial_seen,
    )
    tutorial = ft.Card(
        visible=not tutorial_seen,
        content=ft.Container(
            width=420,
            padding=16,
            content=ft.Column(
                [
                    ft.Text("So funktioniert der Transfer", size=18, weight=ft.FontWeight.W_600),
                    ft.Text("1. Senden · Teile die Datei unter Android mit QR Maker. Tippe auf Home auf „PLAY SEQUENCE“."),
                    ft.Text("2. Empfangen · Öffne auf dem zweiten Gerät Transfer, wähle „Datei empfangen“ und starte den Live-Scan."),
                    ft.Text("3. Speichern · Halte die Kamera auf die QR-Sequenz, bis alle Pakete empfangen sind. Speichere oder öffne dann die Datei."),
                    ft.TextButton("Verstanden", on_click=close_tutorial),
                ],
                spacing=8,
            ),
        ),
    )

    return ft.View(
        route="/transfer",
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.SafeArea(
                ft.Container(
                    padding=24,
                    alignment=ft.Alignment.TOP_CENTER,
                    content=ft.Column(
                        [
                            ft.Text("Transfer", size=24, weight=ft.FontWeight.W_700, color=UI_TEXT_DARK),
                            tutorial,
                            ft.FilledButton("Datei empfangen", icon=ft.Icons.QR_CODE_SCANNER, on_click=open_receiver),
                            ft.OutlinedButton("QR-Sequenz abspielen", icon=ft.Icons.PLAY_ARROW, on_click=open_sender),
                            ft.Text(
                                "Unter Android kannst du eine Datei über „Teilen“ an QR Maker übergeben.",
                                color=UI_TEXT_MUTED,
                                text_align=ft.TextAlign.CENTER,
                            ),
                            help_button,
                        ],
                        spacing=12,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            ),
        ],
    )
