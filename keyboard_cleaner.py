"""키보드 청소 도우미
버튼 하나로 키보드 입력을 차단해서 안심하고 키보드를 닦을 수 있게 해주는 프로그램.
마우스는 계속 사용할 수 있으므로 '잠금 해제' 버튼으로 언제든 잠금을 풀 수 있다.
"""

import ctypes
import threading
import tkinter as tk
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WH_KEYBOARD_LL = 13
WM_QUIT = 0x0012

LRESULT = ctypes.c_ssize_t
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

user32.SetWindowsHookExW.restype = wintypes.HHOOK
user32.SetWindowsHookExW.argtypes = (ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD)
user32.CallNextHookEx.restype = LRESULT
user32.CallNextHookEx.argtypes = (wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
user32.UnhookWindowsHookEx.argtypes = (wintypes.HHOOK,)


class KeyboardBlocker:
    """저수준 키보드 훅으로 모든 키 입력을 차단한다. (Ctrl+Alt+Del 제외)"""

    def __init__(self):
        self._thread = None
        self._thread_id = None
        self._proc = None  # GC 방지용 콜백 참조
        self._ready = threading.Event()
        self._ok = False

    @property
    def active(self):
        return self._thread is not None and self._thread.is_alive()

    def start(self):
        if self.active:
            return True
        self._ready.clear()
        self._ok = False
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._ready.wait(timeout=3)
        return self._ok

    def stop(self):
        if self.active and self._thread_id:
            user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
            self._thread.join(timeout=3)
        self._thread = None

    def _run(self):
        self._thread_id = kernel32.GetCurrentThreadId()

        def handler(n_code, w_param, l_param):
            if n_code >= 0:
                return 1  # 키 이벤트를 시스템에 전달하지 않음 = 차단
            return user32.CallNextHookEx(None, n_code, w_param, l_param)

        self._proc = HOOKPROC(handler)
        hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._proc, None, 0)
        if not hook:
            self._ready.set()
            return
        self._ok = True
        self._ready.set()

        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0):
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        user32.UnhookWindowsHookEx(hook)


class App:
    BG = "#1e2430"
    ACCENT = "#4f9cf9"
    DANGER = "#e05555"
    TEXT = "#e8ecf3"
    SUB = "#9aa5b5"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.blocker = KeyboardBlocker()

        root.title("키보드 청소 도우미")
        root.geometry("360x300")
        root.resizable(False, False)
        root.configure(bg=self.BG)
        root.protocol("WM_DELETE_WINDOW", self.on_close)

        tk.Label(root, text="⌨  키보드 청소 도우미", font=("맑은 고딕", 16, "bold"),
                 bg=self.BG, fg=self.TEXT).pack(pady=(28, 6))
        self.desc = tk.Label(root, text="키보드를 잠그고 마음 편히 닦으세요.\n마우스는 계속 사용할 수 있습니다.",
                             font=("맑은 고딕", 10), bg=self.BG, fg=self.SUB, justify="center")
        self.desc.pack()

        self.button = tk.Button(root, text="🔒  키보드 잠그기", font=("맑은 고딕", 14, "bold"),
                                bg=self.ACCENT, fg="white", relief="flat",
                                activebackground="#3b82e0", activeforeground="white",
                                padx=24, pady=14, command=self.toggle)
        self.button.pack(pady=24)

        self.status = tk.Label(root, text="", font=("맑은 고딕", 10), bg=self.BG, fg=self.SUB)
        self.status.pack(side="bottom", pady=14)

    def toggle(self):
        if self.blocker.active:
            self.unlock()
        else:
            self.lock()

    def lock(self):
        if not self.blocker.start():
            self.status.config(text="키보드 훅 설치에 실패했습니다.", fg=self.DANGER)
            return
        self.button.config(text="🔓  잠금 해제 (마우스로 클릭)",
                           bg=self.DANGER, activebackground="#c04444")
        self.desc.config(text="🧽 청소 중... 키보드가 잠겨 있습니다.")
        self.status.config(text="", fg=self.SUB)
        self.root.attributes("-topmost", True)  # 해제 버튼이 항상 보이도록

    def unlock(self):
        self.blocker.stop()
        self.root.attributes("-topmost", False)
        self.button.config(text="🔒  키보드 잠그기",
                           bg=self.ACCENT, activebackground="#3b82e0")
        self.desc.config(text="키보드를 잠그고 마음 편히 닦으세요.\n마우스는 계속 사용할 수 있습니다.")
        self.status.config(text="✨ 키보드가 다시 활성화되었습니다.", fg="#6fce8f")

    def on_close(self):
        self.blocker.stop()  # 어떤 경우에도 키보드를 잠근 채 종료하지 않음
        self.root.destroy()


def main():
    try:  # 고해상도 화면에서 흐릿하게 보이는 것 방지
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
