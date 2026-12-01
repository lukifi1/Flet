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
        "Show instructions",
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
                    ft.Text("How to transfer a file", size=18, weight=ft.FontWeight.W_600),
                    ft.Text("1. Send. On Android, share the file with QR Maker. On Home, tap PLAY SEQUENCE."),
                    ft.Text("2. Receive. On the second device, open Transfer, select Receive file, and start the live scan."),
                    ft.Text("3. Save. Point the camera at the QR sequence until all packets arrive. Then save or open the file."),
                    ft.TextButton("Got it", on_click=close_tutorial),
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
                            ft.FilledButton("Receive file", icon=ft.Icons.QR_CODE_SCANNER, on_click=open_receiver),
                            ft.OutlinedButton("Play QR sequence", icon=ft.Icons.PLAY_ARROW, on_click=open_sender),
                            ft.Text(
                                "On Android, use the Share menu to send a file to QR Maker.",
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
