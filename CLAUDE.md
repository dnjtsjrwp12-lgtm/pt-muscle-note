# PT 근육노트 — 작업 안내

트레이너용 회원관리·수업일지·3D 근육 해부학 웹앱. GitHub Pages(main 브랜치 루트)로 배포되며,
main에 push하면 1~2분 뒤 https://dnjtsjrwp12-lgtm.github.io/pt-muscle-note/ 에 반영된다.
사용자는 개발자가 아닌 트레이너이므로 설명은 한국어로, 쉬운 말로 한다.

## 구조
- `index.html` 하나에 화면·데이터·3D 코드가 모두 들어 있다 (빌드 도구 없음).
- 라이브러리: three.js 0.147.0 (jsDelivr, OrbitControls·GLTFLoader·meshopt_decoder 포함).
- `anatomy.glb`: Z-Anatomy 기반 근육·뼈 모델. 메시 이름 규칙
  `m:<근육 id>:<l|r>`(앱 근육), `o:<영문명>:<l|r>`(기타 근육), `bone`(뼈대).
  다시 만들 때는 `tools/build_anatomy.py` (Blender `bpy`, `python3 -I`로 실행) 후 gltf-transform `weld` + `meshopt`.
- 근육(`MUSCLES`), 운동(`EXERCISES`), 통증·자세 패턴(`PATTERNS`) 데이터는 index.html 상단에 있다.
  새 근육 id를 추가하면 build 스크립트의 `MAP`과 모델도 같이 맞춰야 3D에 표시된다.

## 데이터
- 서버 없음. 회원(`members`), 일지(`sessions`), 체중·체성분(`body`)은 브라우저 localStorage 키 `pt-muscle-note-v1`에 한 객체로 저장된다.
- 식단 기능은 사용자 요청으로 뺐다(2026-11-27). 잠깐 있던 동안 저장된 `meals` 데이터는 지우지 않고 저장·백업에 그대로 실어 둔다.
- 수업 시간은 30분 단위 선택(05:00~23:30)이다. 1분 단위 입력으로 되돌리지 않는다.
- 수업 요약 문구는 네이버 밴드·카톡에 붙여넣는 평문이다. 마크다운(**, #, 표)을 쓰지 말고 ▶ ✅ ⚠️ ─ 같은 기호와 줄바꿈만 쓴다.
- 이미 쓰는 사람들의 기록이 남아 있으므로, 저장 형식을 바꿀 때는 예전 데이터를 읽을 수 있게 변환 코드를 넣는다. 키를 바꾸거나 기존 필드를 지우지 않는다.
- 백업 파일 형식: `{app:'pt-muscle-note', version:2, members, sessions, body, meals}` (version 1 파일도 불러올 수 있어야 한다).

## 배포 시 꼭 할 일
- 앱 파일을 고치면 `sw.js`의 `VERSION`을 올린다(오프라인 캐시 갱신). 안 올리면 휴대폰에 예전 화면이 남는다.
- 공개 저장소이므로 회원 개인정보나 비밀키를 커밋하지 않는다.
- 3D 모델은 CC BY-SA 4.0: 앱과 README의 출처 표기를 유지한다.

## 확인 방법
`python3 -m http.server`로 띄우고 Playwright(휴대폰 크기)로 홈·회원 등록·수업일지·3D 탭을 열어 본다.
jsDelivr가 막힌 환경이면 `npm i three@0.147.0` 후 `page.route`로 로컬 파일을 대신 제공한다.
