# ⌨ 키보드 청소 도우미 (Keyboard Cleaner)

버튼 하나로 키보드 입력을 잠가서, 컴퓨터가 켜진 상태에서도 안심하고 키보드를 닦을 수 있게 해주는 Windows용 프로그램입니다.

![platform](https://img.shields.io/badge/platform-Windows-blue) ![python](https://img.shields.io/badge/python-3.10+-green)

## 기능

- 🔒 **키보드 잠그기** — 클릭 한 번으로 모든 키 입력 차단
- 🔓 **잠금 해제** — 마우스는 잠기지 않으므로 버튼 클릭으로 언제든 해제
- 잠금 중에는 창이 항상 맨 위에 떠서 해제 버튼을 놓칠 일이 없음
- 창을 닫거나 프로그램이 강제 종료돼도 키보드는 자동으로 복구됨
- `Ctrl+Alt+Del`은 Windows 보안 기능이라 차단되지 않음 (최후의 탈출구)

## 동작 원리

Windows 저수준 키보드 훅(`WH_KEYBOARD_LL`)을 `ctypes`로 직접 등록해서, 키 이벤트가 다른 프로그램에 전달되기 전에 가로채 차단합니다. 외부 라이브러리 의존성이 없고 관리자 권한도 필요 없습니다.

## 실행 방법

### Python으로 실행

```
python keyboard_cleaner.py
```

표준 라이브러리(tkinter, ctypes)만 사용하므로 별도 설치가 필요 없습니다.

### exe로 빌드

```
pip install pyinstaller
pyinstaller --onefile --noconsole --name KeyboardCleaner keyboard_cleaner.py
```

빌드 결과물은 `dist/KeyboardCleaner.exe`에 생성됩니다.

## 요구 사항

- Windows 10 / 11
- Python 3.10 이상 (exe로 빌드하면 Python 없이 실행 가능)
