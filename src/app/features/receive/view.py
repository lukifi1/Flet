import asyncio
import mimetypes

import cv2
import flet as ft
import flet_camera as fc
import flet_permission_handler as fph
import numpy as np

from app.core.constants import (
    UI_ACCENT,
    UI_BUTTON_RADIUS,
    UI_INPUT_BG,
    UI_PAGE_BG,
    UI_TEXT_DARK,
    UI_TEXT_LIGHT,
    UI_TEXT_MUTED,
)
from app.core.transfer.chunker import (
    MAX_TRANSFER_SIZE,
    IntegrityError,
    Reassembler,
    TransferSizeError,
)
from app.core.transfer.payload import PayloadError


def _get_receiver(page: ft.Page) -> Reassembler:
    receiver = getattr(page, "transfer_receiver", None)
    if receiver is None:
        receiver = Reassembler()
        page.transfer_receiver = receiver
    if not hasattr(page, "transfer_verified"):
        page.transfer_verified = False
    if not hasattr(page, "receive_status"):
        page.receive_status = None
    return receiver


def _decode_qr(encoded_image: bytes, detector: cv2.QRCodeDetector) -> str | None:
    image = cv2.imdecode(np.frombuffer(encoded_image, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return None

    # The guide rectangle covers the center of the camera preview. Searching
    # only that square reduces the work and discourages poorly framed scans.
    height, width = image.shape[:2]
    side = int(min(height, width) * 0.72)
    left = (width - side) // 2
    top = (height - side) // 2
    center = image[top:top + side, left:left + side]
    return detector.detectAndDecode(center)[0] or None


def receive_view(page: ft.Page) -> ft.View:
    receiver = _get_receiver(page)
    progress = ft.ProgressBar(value=0, width=420, color=UI_ACCENT)
    count = ft.Text("0 packets received", color=UI_TEXT_DARK)
    status = ft.Text(
        getattr(page, "receive_status", None)
        or "Start the live scan and align the QR code within the frame.",
        color=UI_TEXT_MUTED,
    )
    missing = ft.Text("", selectable=True, size=12, color=UI_TEXT_MUTED)
    save_button = ft.Button(
        "Save file",
        height=44,
        color=UI_TEXT_MUTED,
        bgcolor=UI_INPUT_BG,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=UI_BUTTON_RADIUS),
        ),
        disabled=True,
    )
    open_button = ft.Button(
        "Open in another app",
        height=44,
        color=UI_TEXT_LIGHT,
        bgcolor=UI_ACCENT,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=UI_BUTTON_RADIUS),
        ),
        disabled=True,
    )
    picker = ft.FilePicker()
    page.services.append(picker)
    share = ft.Share()

    def refresh_progress():
        total = receiver.total or 0
        count.value = f"{receiver.received}/{total} packets received" if total else f"{receiver.received} packets received"
        progress.value = receiver.received / total if total else 0
        absent = receiver.missing()
        if absent:
            sample = ", ".join(str(i) for i in absent[:30])
            suffix = " …" if len(absent) > 30 else ""
            missing.value = f"Missing packet numbers (starting at 0): {sample}{suffix}"
        else:
            missing.value = ""
        save_button.disabled = not page.transfer_verified
        open_button.disabled = not page.transfer_verified

    async def start_scan(_):
        await page.push_route("/receive/scan")

    async def save_file(_):
        if not receiver.is_complete:
            return
        try:
            data = receiver.assemble()
            filename = receiver.meta.filename.replace("\\", "/").split("/")[-1] or "received-file.bin"
            target = await picker.save_file(
                dialog_title="Save received file",
                file_name=filename,
                src_bytes=data,
            )
            if target:
                status.value = f"File saved: {target}"
            page.update()
        except (IntegrityError, OSError) as exc:
            status.value = f"Could not save file: {exc}"
            page.update()

    async def open_in_app(_):
        if not receiver.is_complete or not page.transfer_verified:
            return
        try:
            data = receiver.assemble()
            filename = receiver.meta.filename.replace("\\", "/").split("/")[-1] or "received-file.bin"
            mime_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
            shared_file = ft.ShareFile.from_bytes(
                data,
                mime_type=mime_type,
                name=filename,
            )
            await share.share_files(
                [shared_file],
                title="Open file with",
                text="Choose an app to open the received file.",
            )
            status.value = "Choose an app from the Android menu."
        except Exception as exc:
            status.value = f"Could not open file: {exc}"
        page.update()

    def reset(_):
        nonlocal receiver
        receiver = Reassembler()
        page.transfer_receiver = receiver
        page.transfer_verified = False
        page.receive_status = None
        start_button.disabled = False
        refresh_progress()
        status.value = "Receiver reset."
        page.update()

    start_button = ft.Button(
        "Start live scan",
        height=44,
        color=UI_TEXT_LIGHT,
        bgcolor=UI_ACCENT,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=UI_BUTTON_RADIUS),
        ),
        on_click=start_scan,
    )
    start_button.disabled = page.transfer_verified
    save_button.on_click = save_file
    open_button.on_click = open_in_app

    refresh_progress()
    return ft.View(
        route="/receive",
        bgcolor=UI_PAGE_BG,
        controls=[
            ft.SafeArea(
                ft.Container(
                    expand=True,
                    padding=24,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        [
                            ft.Text("Receive file", size=24, weight=ft.FontWeight.W_700, color=UI_TEXT_DARK),
                            ft.Text("Scan a QR sequence to reconstruct the file.", size=14, color=UI_TEXT_MUTED),
                            start_button,
                            progress,
                            count,
                            status,
                            missing,
                            open_button,
                            ft.Text(
                                "You can open the file in another Android app without saving it first.",
                                size=12,
                                color=UI_TEXT_MUTED,
                                text_align=ft.TextAlign.CENTER,
                            ),
                            save_button,
                            ft.TextButton("Reset receiver", on_click=reset),
                            ft.Text(f"File size limit: {MAX_TRANSFER_SIZE // (1024 * 1024)} MiB.", size=12, color=UI_TEXT_MUTED),
                        ],
                        spacing=12,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
                expand=True,
            )
        ],
    )


def scan_view(page: ft.Page) -> ft.View:
    receiver = _get_receiver(page)
    camera_running = False
    camera_initialized = False
    leaving = False

    # Let the native camera preview keep its own aspect ratio. The camera still
    # fills the fullscreen SafeArea; the scan controls remain a separate overlay.
    camera = fc.Camera(expand=True, preview_enabled=True)
    qr_detector = cv2.QRCodeDetector()
    permission_handler = fph.PermissionHandler()
    page.services.append(permission_handler)

    status = ft.Text("Requesting camera access…", color=ft.Colors.WHITE, size=13)
    count = ft.Text("0 packets", color=ft.Colors.WHITE, size=15, weight=ft.FontWeight.W_600)
    progress = ft.ProgressBar(value=0, width=150, color=UI_ACCENT, bgcolor="#66FFFFFF")

    async def focus_qr(_e=None):
        if not camera_initialized:
            status.value = "Starting camera…"
            page.update()
            return
        try:
            await camera.set_focus_mode(fc.FocusMode.AUTO)
            await camera.set_focus_point(ft.Offset(0.5, 0.5))
            status.value = "Autofocus started"
        except Exception:
            status.value = "This camera does not support manual focus control."
        page.update()

    def update_progress():
        total = receiver.total or 0
        count.value = f"{receiver.received}/{total} packets" if total else f"{receiver.received} packets"
        progress.value = receiver.received / total if total else 0

    def accept(text: str):
        try:
            if receiver.add(text):
                update_progress()
                if receiver.is_complete:
                    receiver.assemble()
                    status.value = f"{receiver.meta.filename} received · SHA-256 verified"
                    page.transfer_verified = True
                    page.receive_status = "All packets received. SHA-256 verified. The camera has stopped."
                else:
                    status.value = "Packet received. Keep the QR sequence playing."
                page.update()
        except TransferSizeError:
            raise
        except (PayloadError, IntegrityError) as exc:
            status.value = f"Scan error: {exc}"
            page.update()

    async def leave_scan(message=None):
        nonlocal camera_running, leaving
        if leaving or page.route != "/receive/scan":
            return
        leaving = True
        camera_running = False
        if message is not None:
            page.receive_status = message
        if camera_initialized:
            try:
                await camera.pause_preview()
            except Exception:
                pass
        if page.route == "/receive/scan":
            await page.push_route("/receive")

    async def scan_loop():
        nonlocal camera_running
        nonlocal camera_initialized
        try:
            permission = await permission_handler.request(fph.Permission.CAMERA)
            if leaving or page.route != "/receive/scan":
                return
            if permission != fph.PermissionStatus.GRANTED:
                await leave_scan(
                    "Camera access denied. Allow access in the app or site settings, then start the scan again."
                )
                return

            if not camera_initialized:
                cameras = await camera.get_available_cameras()
                if not cameras:
                    raise RuntimeError("No camera was found on this device.")
                selected_camera = next(
                    (item for item in cameras if item.lens_direction == fc.CameraLensDirection.BACK),
                    cameras[0],
                )
                await camera.initialize(
                    description=selected_camera,
                    resolution_preset=fc.ResolutionPreset.MEDIUM,
                    enable_audio=False,
                    image_format_group=fc.ImageFormatGroup.JPEG,
                )
                try:
                    await camera.set_focus_mode(fc.FocusMode.AUTO)
                    await camera.set_focus_point(ft.Offset(0.5, 0.5))
                except Exception:
                    pass
                camera_initialized = True

            if leaving or page.route != "/receive/scan":
                return
            camera_running = True
            status.value = "Hold the QR code steady within the frame."
            page.update()

            # Keep the camera preview local and smooth. Only request occasional
            # still frames for decoding instead of streaming every frame over Wi-Fi.
            while camera_running and page.route == "/receive/scan":
                image_bytes = await camera.take_picture()
                text = await asyncio.to_thread(_decode_qr, image_bytes, qr_detector)
                if leaving or page.route != "/receive/scan":
                    return
                if text:
                    accept(text)
                if page.transfer_verified:
                    await leave_scan()
                    return
                await asyncio.sleep(0.05)
        except TransferSizeError as exc:
            page.transfer_receiver = Reassembler()
            await leave_scan(str(exc))
        except Exception as exc:
            await leave_scan(f"Camera error: {exc}")
        finally:
            camera_running = False

    async def finish_scan(_):
        message = None
        if not page.transfer_verified:
            message = "Transfer canceled."
            if receiver.received:
                message += " Start the scan again to resume with the packets already received."
        await leave_scan(message)

    guide = ft.GestureDetector(
        on_tap=focus_qr,
        content=ft.Container(
            width=270,
            height=270,
            border=ft.Border.all(3, ft.Colors.WHITE),
            border_radius=16,
        ),
    )
    overlay = ft.Stack(
        expand=True,
        controls=[
            ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                content=guide,
            ),
            ft.Container(
                left=12,
                top=12,
                bgcolor="#AA000000",
                border_radius=24,
                content=ft.IconButton(
                    icon=ft.Icons.ARROW_BACK,
                    icon_color=ft.Colors.WHITE,
                    tooltip="Cancel transfer",
                    on_click=finish_scan,
                ),
            ),
            ft.Container(
                left=64,
                top=18,
                right=12,
                content=ft.Text("Align the QR code and tap the frame to focus.", color=ft.Colors.WHITE, size=13),
            ),
            ft.Container(
                right=12,
                bottom=18,
                bgcolor="#CC000000",
                padding=12,
                border_radius=12,
                content=ft.Column(
                    [count, progress, status],
                    tight=True,
                    spacing=6,
                ),
            ),
        ],
    )

    view = ft.View(
        route="/receive/scan",
        padding=0,
        bgcolor=ft.Colors.BLACK,
        controls=[
            ft.SafeArea(
                expand=True,
                content=ft.Stack(
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    controls=[camera, overlay],
                ),
            )
        ],
    )
    page.run_task(scan_loop)
    return view
