# Krypcode Desktop — TODO

## 🔴 Critical (배포 전 필수)
- [x] Windows `file://` + js_api 호환성 → OS 감지 분기
- [x] Clipboard fallback (file:// 컨텍스트 대응)
- [x] thread.json 경로 → 사용자 홈 디렉토리로 변경

## 🟡 Recommended
- [x] 앱 아이콘 추가 (Mac `.icns`, Windows `.ico`) → `assets/` 폴더  — `8oFoZ.jpg` 변환
- [x] `min_size=(800, 700)` 설정 추가
- [x] Thread Clear All 확인 다이얼로그
- [x] bridge.py 에러 핸들링 강화 (json.loads 실패 시 에러 메시지 반환)

## 🟢 Optional / Future
- [ ] 다국어 지원 (한/영/일)
- [ ] Thread 검색/필터

## 📦 배포
- [x] Mac 빌드: py2app → `dist/Krypcode.app` (23 MB)
- [x] Mac DMG: create-dmg → `dist/Krypcode.dmg` (18 MB, 압축률 63%)
- [x] setup_mac.py 작성
- [ ] Windows 빌드: PyInstaller → Inno Setup (.exe) — Windows 기기에서 실행 필요
- [ ] krypcode.iss 작성 (Inno Setup 스크립트)
