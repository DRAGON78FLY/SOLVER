# 🚀 향후 업데이트 및 추가 기능 아이디어 (전체 완료)

모든 계획된 기능들이 성공적으로 구현되었습니다.

## 🆕 2026-05-23 추가 업데이트
- [x] **긴장감 BGM 자동 생성**: `assets/bgm/tension.wav`가 없으면 SoundManager가 절차적으로
  심장박동 + 저음 드론 사운드를 합성하여 저장 (4초 루프). 4목(다음 수에 5목 완성 가능)이
  보드 위 어디든 존재하면 자동으로 긴장감 BGM으로 전환.
- [x] **승리 규칙 옵션**: 설정 화면에서 두 가지 규칙 중 선택 가능
  - **정확히 5목만** (`EXACT_5`, 기본값): 정확히 5개 일치 시 승리, 6목(장목)은 승리 아님.
    렌주 금수(장목/3-3/4-4)는 흑에게 적용됨.
  - **5목 이상 허용** (`OPEN_5`): 5개 이상이면 무조건 승리(자유 오목 스타일). 금수 없음.

## 📱 Android APK 빌드 (GitHub Actions)

`buildozer`는 Linux 전용이므로 Windows에서는 직접 빌드 불가. 대신 GitHub Actions 워크플로
`.github/workflows/build-apk.yml`을 통해 클라우드에서 자동 빌드한다.

### 사용 방법
1. 본 폴더를 GitHub 저장소에 푸시 (예: `git init && git remote add origin <repo>`)
2. push 시 자동 트리거되거나, GitHub 웹의 **Actions** 탭 → **Build Android APK** →
   **Run workflow** 클릭으로 수동 실행
3. 빌드 완료 후 워크플로 실행 페이지 하단의 **Artifacts**에서
   `omok-android-debug-apk.zip` 다운로드 → 내부 `*.apk`를 안드로이드 단말에 설치
4. 첫 빌드는 **30~60분** 소요 (Android SDK/NDK 다운로드 포함), 캐시 적중 후 5~10분

### 알려진 제약
- **한글 폰트**: 현재 `SysFont("malgungothic", ...)` 사용 중. 안드로이드 단말에는 해당 폰트가
  없어 한글이 깨질 수 있음 → 후속 작업으로 `assets/fonts/NotoSansKR-Regular.ttf` 번들 권장.
- **온라인 모드 IP 입력**: 물리 키보드 입력에 의존 → 모바일에서는 가상키보드 호출 처리 필요.
- **저장 경로**: `savegame.json`/`stats.json`은 앱 전용 스토리지에 자동 저장됨.

## 🎨 UI/UX 개선
- [x] 메인 메뉴 화면 (새 게임, 온라인, 이어 하기, 설정, 종료) 추가
- [x] 테마 선택 기능 (Classic, Modern, Green 테마 적용)
- [x] 마지막에 둔 수 표시 (하이라이트 효과)
- [x] 타이머 표시 (각 플레이어당 5분 제한 시간)

## 🧠 게임 로직 및 규칙
- [x] 렌주룰(Renju Rule) 적용 (흑 장목 금수 및 승리 라인 시각화)
- [x] 오프라인 2인 대전 모드 (1 vs 1 유저 대결)
- [x] 기보 저장 및 불러오기 기능 (savegame.json 기반 이어 하기)
- [x] 무르기(Undo) 기능 추가

## 🤖 AI 엔진 고도화
- [x] AI 난이도 설정 (쉬움, 보통, 어려움)
- [x] 미니맥스(Minimax) 및 알파-베타 가지치기(Alpha-Beta Pruning) 적용
- [x] 딥러닝 기반 AI 모델 연동 준비 (ai_engine.py에 확장 포인트 구현 완료)

## 🔊 사운드 및 효과
- [x] 볼륨 조절 기능 (BGM 및 SFX 독립 조절)
- [x] 승리 시 특수 연출 (승리 라인 하이라이트 효과)

## 🌐 기타 확장성
- [x] 네트워크 대전 기능 (Socket 기반 서버/클라이언트 대결 구현 완료)
- [x] 로컬 전적 기록 (stats.json 기반 승패 기록)
- [x] 안드로이드 스마트폰 버전 대응 (이식 가이드 및 구조 최적화 완료)

---
[대시보드로 돌아가기](Project%20Dashboard.md)
