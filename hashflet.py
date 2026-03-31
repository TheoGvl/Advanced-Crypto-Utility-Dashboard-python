import flet as ft
import hashlib
import math
import os
import secrets

def main(page: ft.Page):
    # Window setup
    page.title = "Crypto Utility Dashboard"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 30
    
    # Global state variables for the GUI
    current_file_path = None
    current_otp = None

    # UI: SYSTEM LOGS
    log_area = ft.TextField(
        multiline=True, 
        read_only=True, 
        expand=True, 
        border_radius=10,
        text_size=13,
        label="System Logs (Replaces Terminal Output)"
    )

    def log(message):
        """Helper function to append text to the log area."""
        current_text = log_area.value or ""
        log_area.value = current_text + message + "\n"
        page.update()

    # UI: FILE PICKER
    # uses 'async def' και το FilePicker works independently.
    async def pick_file_click(e):
        nonlocal current_file_path
        try:
            # instant call with await. The FilePicker will handle the file selection and return the result.
            files = await ft.FilePicker().pick_files()
            
            if files and len(files) > 0:
                current_file_path = files[0].path
                file_label.value = f"Selected: {current_file_path}" # type: ignore
                log(f"[SYSTEM] File loaded: {current_file_path}")
            else:
                current_file_path = None
                file_label.value = "No file selected." # type: ignore
            
            page.update()
        except Exception as ex:
            log(f"[ERROR] File Picker Error: {ex}")

    file_label = ft.Text("No file selected.", italic=True, color=ft.Colors.WHITE54)
    pick_btn = ft.Button(
        content=ft.Row([ft.Icon(ft.Icons.FOLDER_OPEN), ft.Text("Browse File")]),
        on_click=pick_file_click
    )

    # LOGIC: HASHING
    def do_hash(e):
        if not current_file_path:
            log("[ERROR] Please select a file first.")
            return
            
        try:
            with open(current_file_path, 'rb') as f:
                file_data = f.read()
        except Exception as ex:
            log(f"[ERROR] Could not read file: {ex}")
            return

        s = os.urandom(16)
        data_with_salt = s + file_data
        
        algo_choice = algo_dropdown.value
        my_algos = []
        if algo_choice == "1": my_algos.append('md5')
        elif algo_choice == "2": my_algos.append('sha1')
        elif algo_choice == "3": my_algos.append('sha256')
        elif algo_choice == "4": my_algos.append('sha3_256')
        elif algo_choice == "5": my_algos.extend(['md5', 'sha1', 'sha256', 'sha3_256'])

        hash_file = f"{current_file_path}.hash"
        try:
            with open(hash_file, 'w') as out_f:
                for a in my_algos:
                    h = hashlib.new(a)
                    h.update(data_with_salt)
                    res = h.hexdigest()
                    log(f"[HASH] {a.upper()}: {res}")
                    out_f.write(f"{a}:{s.hex()}:{res}\n")
            log(f"[SUCCESS] Hashes and salt saved to: {hash_file}")
        except Exception as ex:
            log(f"[ERROR] Could not save hash file: {ex}")

    # LOGIC: 2FA & INTEGRITY CHECK
    def execute_integrity_check():
        if not current_file_path:
            return
        hash_file = f"{current_file_path}.hash"
        try:
            with open(current_file_path, 'rb') as f:
                file_data = f.read()
            with open(hash_file, 'r') as in_f:
                lines = in_f.readlines()
        except FileNotFoundError:
            log("[ERROR] The original file or the .hash file is missing.")
            return

        is_ok = True
        for line in lines:
            if not line.strip(): continue
            parts = line.strip().split(':')
            if len(parts) != 3: continue
            
            a, saved_s_hex, saved_h = parts[0], parts[1], parts[2]
            saved_s = bytes.fromhex(saved_s_hex)

            test_data = saved_s + file_data
            h = hashlib.new(a)
            h.update(test_data)
            
            if h.hexdigest() != saved_h:
                is_ok = False
                break

        if is_ok:
            log("\n[RESULT] The file has NOT been modified.")
        else:
            log("\n[RESULT] ALERT: The file has been ALTERED!")

    def verify_2fa(e):
        if otp_input.value == current_otp:
            log("[2FA] Success: Access granted.")
            otp_dialog.open = False # type: ignore
            otp_input.value = ""
            page.update()
            execute_integrity_check()
        else:
            log("[2FA] Error: Access denied. Incorrect OTP.")
            otp_dialog.open = False # type: ignore
            otp_input.value = ""
            page.update()

    # 2FA Popup Dialog
    otp_input = ft.TextField(label="Enter 6-digit OTP", max_length=6)
    otp_dialog = ft.AlertDialog(
        title=ft.Text("Authentication Required"),
        content=ft.Column([ft.Text("Please enter the OTP sent to your system log."), otp_input], tight=True),
        actions=[ft.Button("Verify", on_click=verify_2fa)]
    )
    page.overlay.append(otp_dialog)

    def initiate_check(e):
        nonlocal current_otp
        if not current_file_path:
            log("[ERROR] Please select a file first.")
            return
        # Generate and "send" the OTP
        current_otp = str(secrets.randbelow(1000000)).zfill(6)
        log(f"\n[SYSTEM EMAIL/SMS] Your OTP is: {current_otp}")
        
        # Open the dialog for user input
        otp_dialog.open = True # type: ignore
        page.update()

    # LOGIC: ENTROPY
    def do_entropy(e):
        if not current_file_path:
            log("[ERROR] Please select a file first.")
            return
        try:
            with open(current_file_path, 'rb') as f:
                file_data = f.read()
        except Exception as ex:
            log(f"[ERROR] {ex}")
            return

        if not file_data:
            log("[ENTROPY] File is empty. Entropy is 0.")
            return

        total = len(file_data)
        counts = {}
        for b in file_data:
            counts[b] = counts.get(b, 0) + 1

        ent = 0.0
        for count in counts.values():
            prob = count / total
            ent -= prob * math.log2(prob)

        log(f"[ENTROPY] Shannon Entropy: {ent:.4f}")

    # LAYOUT ASSEMBLY
    algo_dropdown = ft.Dropdown(
        options=[
            ft.dropdown.Option("1", "MD5"),
            ft.dropdown.Option("2", "SHA-1"),
            ft.dropdown.Option("3", "SHA-256"),
            ft.dropdown.Option("4", "SHA-3 (Keccak)"),
            ft.dropdown.Option("5", "All"),
        ],
        value="3",
        width=200,
        label="Algorithm"
    )

    controls_card = ft.Card(
        content=ft.Container(
            padding=20,
            content=ft.Column([
                ft.Text("File Operations", weight=ft.FontWeight.BOLD, size=18),
                ft.Row([pick_btn, file_label]),
                ft.Divider(color="transparent", height=10),
                ft.Row([
                    algo_dropdown,
                    ft.Button(content=ft.Row([ft.Icon(ft.Icons.LOCK), ft.Text("Hash File")]), on_click=do_hash, bgcolor=ft.Colors.BLUE_900),
                ]),
                ft.Divider(color="transparent", height=10),
                ft.Row([
                    ft.Button(content=ft.Row([ft.Icon(ft.Icons.SHIELD), ft.Text("Check Integrity (2FA)")]), on_click=initiate_check, bgcolor=ft.Colors.GREEN_900),
                    ft.Button(content=ft.Row([ft.Icon(ft.Icons.ANALYTICS), ft.Text("Calculate Entropy")]), on_click=do_entropy, bgcolor=ft.Colors.PURPLE_900),
                ])
            ])
        )
    )

    # Put everything onto the window
    page.add(
        ft.Text("Advanced Crypto Utility", size=28, weight=ft.FontWeight.BOLD),
        controls_card,
        log_area
    )

ft.run(main)