# Portfolio v2 — 적용 및 관리 가이드

이 패키지는 기존 GitHub Pages 포트폴리오를 개편하기 위한 **개발 브랜치용 파일**입니다.
운영 URL을 변경하거나 배포 설정을 바꿀 필요가 없습니다.

## 1. 안전하게 적용하기

1. ZIP을 푼 다음 GitHub Desktop에서 `haeyeon-jeong.github.io`를 선택하세요.
2. **Current branch가 develop인지 확인**하세요. Changes 탭에 별도 수정 사항이 있으면 먼저 보존하세요.
3. Repository → Show in Finder를 선택하세요.
4. 압축을 푼 폴더 **안의** 파일 및 폴더를 기존 Repository의 최상위 폴더에 복사하세요.
   - `index.html`, `projects.html`, `experience.html`, `skills.html`, `css/style.css`는 기존 파일 교체.
   - `data/`, `js/`, `build.py`, 이 안내서는 추가.
   - **기존 `images/`, `README.md`, `.git/` 및 기타 파일은 삭제하거나 교체하지 마세요.**
   - Mac Finder에서 기존 css 폴더를 통째로 교체하지 말고 그 안의 style.css만 교체하세요.
5. VS Code에서 index.html을 Live Server로 열고, projects.html도 별도로 확인하세요.
6. GitHub Desktop의 Changes에서 변경 내용을 확인하세요. 사진, 프로젝트 이미지 및 링크를 테스트하세요.
7. 만족스러우면 **develop에서만** Commit하고 Push할 수 있습니다. 기존 운영 사이트(main)는 그대로입니다.
8. main에 병합하기 전 최종 검토하세요. Pull Request 생성/merge는 지금 하지 않아도 됩니다.

## 2. 파일 구조

```text
index.html              # 생성된 홈페이지
projects.html           # 생성된 전체 프로젝트 목록 (기존 이력서 URL)
experience.html         # 기존 경력 URL 유지
skills.html             # 기존 기술 URL 유지
css/style.css
js/main.js              # 프로젝트 검색·필터, 누락 이미지 숨김
data/profile.json       # About, 연락처, 학력 및 수상
data/experience.json    # 경력
data/skills.json        # 기술
data/projects.json      # 전체 프로젝트 및 대표 프로젝트 설정
data/credentials.json   # 자격증, accreditation, 교육 이력
build.py                # JSON으로부터 HTML을 생성
images/                 # 기존 폴더 그대로 보존 (이 ZIP에 미포함)
```

이미 생성된 HTML을 제공하므로 첫 미리보기에는 Python 명령이 필요 없습니다.

**앞으로 JSON에 내용을 바꾼 후에는** VS Code Terminal에서 Repository 최상위 폴더로 이동한 상태로 아래 명령을 한 번 실행하세요.

```bash
python3 build.py
```

HTML 4개가 자동 생성됩니다. Live Server에서 새 내용을 확인하고, GitHub Desktop에서 JSON과 생성된 HTML을 함께 Commit하세요. GitHub Pages에서는 변경된 HTML을 그대로 배포하므로 추가 배포 설정이나 서버, 라이브러리가 필요 없습니다. JavaScript를 비활성화해도 프로젝트 목록과 링크는 보입니다. 검색·필터만 JavaScript가 필요합니다.

HTML 파일의 내용은 생성 시 덮어써지므로 텍스트를 바꾸고 싶다면 JSON을 수정하고, HTML 구조를 바꾸고 싶다면 build.py, 스타일을 바꾸고 싶다면 css/style.css를 수정하세요.

## 3. 프로젝트 추가 및 수정

`data/projects.json`의 기존 항목을 복사하여 수정하세요. JSON 문법에 맞게 쉼표와 큰따옴표를 사용합니다.

- id: 중복되지 않는 영문 소문자 ID (기존 ID는 가능한 한 변경하지 않기)
- title, description: 제목과 설명
- categories: 하나 이상의 카테고리 (새 카테고리는 자동 필터 생성)
- technologies: 기술 태그
- featured: true이면 홈페이지 Selected Projects에 포함
- published: true이면 공개 목록에 포함. false이면 HTML에는 생성되지 않음.
- displayOrder: 숫자가 작을수록 위쪽에 표시
- image / imageAlt: 이미지 경로 및 대체텍스트. 없으면 null
- award: 수상 설명. 없으면 null
- links: github, dashboard, demo, video, paper, poster, slides, details, report 등. 없는 항목은 생략하거나 null.

신규 프로젝트 이미지 예시: 기존 images 폴더 안에 projects 폴더를 만들고 실제 차트 또는 스크린샷을 추가한 뒤 JSON의 image 값을 "images/projects/your-project.png"로 설정하세요.
영상은 YouTube Unlisted 등 외부 링크를 video 항목에 넣는 방식을 지원합니다.

캡스톤과 Delivery Forecasting은 published: false 초안으로 포함했습니다. 실제 공개 가능한 프로젝트 링크와 설명을 확인한 후 true로 변경하세요. 공개 Repository에서는 false인 JSON의 내용도 열람할 수 있으므로, 비공개 자료·회사 데이터·비밀 링크는 JSON에 저장하거나 Push하지 마세요.

현재 공개 프로젝트: 기존 10개, Selected Projects: 4개. 기존 각 프로젝트 URL은 그대로 유지했습니다.

## 4. 자격증 추가

data/credentials.json에 새 항목을 추가합니다.
- type: Certification / Accreditation / Course
- issued, expires: 날짜 또는 null
- url: 검증 링크 또는 null
- image: 공식 배지 이미지 경로 또는 null

현재 Databricks 두 건의 검증 링크를 포함하였습니다. AWS 취득일 및 검증 URL, DataCamp 수료 링크와 배지는 확인 후 추가 가능합니다.
취득 전인 Databricks Data Engineer Associate, PL-300은 미표시합니다.

## 5. 배포 전 점검

- [ ] develop 브랜치
- [ ] Home, projects.html, experience.html, skills.html 주소 모두 동작
- [ ] 사진 및 학교 로고 표시 (기존 images 폴더 보존)
- [ ] 프로젝트 GitHub, Tableau 링크 확인
- [ ] 프로젝트 필터 및 검색, 모바일 화면 확인
- [ ] 새로 추가하는 이미지와 정보의 공개 가능 여부 확인
- [ ] 전화번호, Resume, 이민 신분, 회사 기밀 정보 미공개
- [ ] main에 merge하기 전 최종 확인

HTML와 JSON 자료, 기존 프로젝트 링크 및 필터 로직은 검사했습니다.
작업 환경에 실행 가능한 브라우저가 없어 실제 데스크톱/모바일 렌더링은 사용자 로컬의 Live Server에서 추가 확인이 필요합니다. 기존 이미지 파일은 제공받지 않았으므로 패키지에 담지 않았습니다. 기존 파일을 보존하면 원래 경로를 그대로 활용합니다.
