# Folder Size Tree Analyzer

특정 폴더 내부의 **모든 하위 폴더 용량을 분석하고 트리 형태로 보여주는 Python GUI 프로그램**입니다.

폴더 용량을 스캔하여 구조를 시각적으로 확인할 수 있으며,
스냅샷을 저장하여 **이전 상태와 비교해 폴더 용량 증가/감소를 확인**할 수 있습니다.

---

# Preview

폴더 용량을 다음과 같은 **트리 구조 형태로 확인할 수 있습니다.**

![Main Screen](docs/images/screenshot1.png)

---

# Features

### 1. Folder Size Tree Viewer

* 선택한 폴더의 모든 하위 폴더 용량을 재귀적으로 계산
* 트리 형태(TreeView)로 폴더 구조 표시
* 사람이 읽기 쉬운 단위(B / KB / MB / GB / TB)로 표시

### 2. Sorting

폴더 용량 기준 정렬 기능

* 오름차순
* 내림차순

### 3. Multi Selection Size Sum

Ctrl 키로 여러 폴더를 선택하면

선택된 폴더들의 **총 용량을 자동 계산하여 표시**

### 4. Snapshot Save

현재 스캔된 결과를 **JSON 스냅샷으로 저장**

예:

```
snapshot_2026-03-11.json
```

### 5. Snapshot Compare

이전에 저장한 스냅샷과 현재 스캔 결과를 비교하여

* 폴더 용량 증가
* 폴더 용량 감소

를 확인할 수 있습니다.

예:

| Folder | Previous | Current | Change  |
| ------ | -------- | ------- | ------- |
| Assets | 2.1 GB   | 2.5 GB  | +400 MB |
| Logs   | 500 MB   | 100 MB  | -400 MB |

---

# Project Structure

```
folder_size_app
│
├─ app.py
│   프로그램 실행 진입점
│
├─ models.py
│   폴더 트리 데이터 모델
│
├─ scanner.py
│   폴더 용량 재귀 스캔 로직
│
├─ storage.py
│   스냅샷 저장 / 로드 처리
│
├─ comparator.py
│   스냅샷 비교 로직
│
├─ utils.py
│   용량 포맷 및 공용 유틸리티
│
└─ ui
    └─ main_window.py
        GUI 구현
```

---

# Requirements

Python 3.9+

외부 라이브러리는 사용하지 않습니다.

사용된 주요 라이브러리

* tkinter
* ttk
* pathlib
* json
* threading

---

# Run

```bash
python app.py
```

---

# Build Executable (Optional)

PyInstaller로 실행 파일을 만들 수 있습니다.

설치

```
pip install pyinstaller
```

빌드

```
pyinstaller --onefile --windowed app.py
```

생성 위치

```
dist/app.exe
```

---

# Example Workflow

1. 폴더 선택
2. **Scan Start**
3. 폴더 용량 트리 확인
4. **Save Snapshot**
5. 며칠 후 다시 스캔
6. **Load Snapshot**
7. 변경된 폴더 확인

---

# Future Improvements

* 파일 단위 용량 분석
* 삭제된 폴더 / 신규 폴더 표시
* 결과 CSV / Excel export
* 그래프 기반 용량 시각화
* 폴더별 히스토리 관리

---

# License

MIT License

---
