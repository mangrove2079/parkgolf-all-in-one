# 📱 파크올인원 · 파크골프의 모든 것 — 안드로이드(Capacitor) 패키지 · 비개발자용 가이드

전국 파크골프장 575곳을 검색하고, 내 주변 가까운 구장 거리·7일 안전 체크리스트·스코어 일지까지 담은 미니앱(`www/index.html`)을 **Google Play 스토어에 등록할 수 있는 안드로이드 앱 프로젝트**로 포장한 패키지입니다.

- **런처 이름 (폰 홈 화면 아이콘 밑)**: 파크올인원 (5자, 갤럭시 런처에서 `...` 없이 한 줄)
- **스토어 제목 · 앱 내부 브랜드**: 파크올인원 · 파크골프의 모든 것
- **패키지명(appId)**: `com.khslab.parkgolf`
- **운영자**: 국민건강안전연구소 (KHS_LAB)
- **버전**: 1.2.0 (`versionCode 15`) — **3×3 통합 플랫폼 허브 홈 + 라이트/다크 그린 테마 (`pg_theme_v1`)** (첫 화면 = 3×3 허브 홈: 에메랄드·금장·크림 라이트 기본 / 다크 그린 토글 · 상단 헤더 `파크올인원` / `파크골프의 모든 것 · {지역}` + 라이트/다크 버튼 · 1번 카드 `오늘의 파크골프 지수`(실제 GPS/선택 지역 Open-Meteo 연동) · 2번 CTA `파크골프장 예약`(전국 903곳) · 3×3 단색 SVG 선 아이콘 9개(구장 찾기·스코어카드·AI 자세분석 / 대회 참가·파크퀴즈·파크게임 / 파크골프 여행·용품 쇼핑·파크골프 뉴스) · `스코어카드`·`파크퀴즈`·`파크게임` = 인앱 화면 즉시 열기 + 상단 `단독 앱으로 열기`(딥링크 `intent://` · 플레이 스토어 · 패키지 ID `com.khslab.parkgolfscore`/`com.khslab.parkgolflockquiz`/`com.khslab.parkgame`) · `파크골프 여행`·`용품 쇼핑` = 준비 중 시트 + 기존 관련 기능 연결 · 하단 5탭 `홈 · 예약 · 기록 · 소통 · 내 정보` · `쇼츠 영상관 49편`·`내 메뉴 고르기(pg_custom_menu_v1)`·`글자 크기`·`119`·`사용 안 하는 화면 100% 보존` · `parkgolf-shell-v13`(network-first 유지) · `docs/version.json` 무변경(latestVersionCode 10))
- **만든 날짜**: 2026-12-23

---

## 0. 패키지 구성

```
parkgolf-android-capacitor/
├── README-KO.md                  ← 지금 이 문서 (따라 하기 가이드)
├── PRIVACY-POLICY-TEMPLATE.md    ← Play Console 제출용 개인정보처리방침 초안
├── package.json                  ← Capacitor 의존성·명령어
├── package-lock.json             ← 실제 설치된 버전 고정 (Capacitor 6.2.4 등)
├── capacitor.config.json         ← 앱 ID·이름·웹 폴더 설정
├── .gitignore                    ← 서명키(keystore)·android/ 등 제외 설정
├── .github/
│   └── workflows/
│       └── android-build.yml     ← GitHub Actions 자동 빌드 (Android Studio 없이 APK!)
├── www/                          ← 실제 앱 화면 (웹 자산)
│   ├── index.html                ← 「파크골프의 모든 것」 완전체 (prompt: 링크 0개)
│   ├── manifest.json             ← PWA 매니페스트
│   ├── sw.js                     ← 오프라인 캐시 서비스워커
│   ├── icon-512.png
│   ├── icon-192.png
│   └── icon-maskable-512.png
├── resources/
│   ├── icon.png                  ← 1024×1024 앱 아이콘 원본 (딥그린+골드 깃발+화이트 공)
│   ├── icon-foreground.png       ← 적응형 아이콘 전경 (투명 배경, 엠블럼만)
│   └── icon-background.png       ← 적응형 아이콘 배경 (딥그린 그라데이션)
└── scripts/
    ├── patch-android-manifest.py ← 위치·인터넷 권한 자동 반영 스크립트
    ├── make-icons.py             ← 아이콘 다시 만들 때 쓰는 스크립트 (선택)
    └── verify-package.py         ← 패키지 자동 점검 스크립트 (선택)
```

> **아직 없는 것 (직접 하셔야 하는 일)**
> 1. GitHub 저장소 업로드 → Actions 실행 → APK 설치 테스트
> 2. (릴리스용) 서명 키스토어 생성 + 서명된 `.aab` 빌드
> 3. 개인정보처리방침을 공개 URL에 올리기
> 4. Google Play Console 개발자 계정 가입($25 1회) 및 앱 등록·심사

---

## ① 3분 만에 GitHub Actions로 테스트용 APK 뽑기 (Android Studio 없이!)

컴퓨터에 개발 프로그램을 설치하지 않아도, GitHub가 대신 빌드해서 **설치용 APK 파일**을 만들어 줍니다. 전부 무료입니다.

### 준비물
- GitHub 계정 (무료)
- 안드로이드 스마트폰 (APK를 설치해 볼 기기)

### 단계별 따라 하기

**1) 새 저장소 만들기**
1. https://github.com 로그인 → 오른쪽 위 **+** → **New repository**
2. Repository name: `parkgolf-android` (아무 이름이나 가능)
3. **Private**(비공개) 선택 → **Create repository**

**2) 이 폴더의 내용을 저장소에 올리기**

> ⚠️ **중요:** GitHub 웹사이트의 「Add file → Upload files」로 끌어다 놓으면 **숨김 폴더 `.github` 가 빠질 수 있습니다.** `.github/workflows/android-build.yml` 이 없으면 자동 빌드 버튼이 안 보여요.

가장 쉬운 방법 두 가지 중 하나를 고르세요.

- **방법 A — GitHub Desktop 프로그램 사용 (추천)**
  1. https://desktop.github.com 에서 설치 → GitHub 계정으로 로그인
  2. **File → Clone repository** → 방금 만든 `parkgolf-android` 선택 → 로컬 폴더 지정
  3. 압축을 푼 이 폴더의 **모든 파일·폴더**(`.github` 포함)를 클론된 폴더에 그대로 복사·덮어쓰기
  4. GitHub Desktop 아래 칸에 요약 `first commit` 입력 → **Commit to main** → **Push origin**
- **방법 B — GitHub 웹사이트에서 직접**
  1. 저장소 → **Add file → Upload files** 로 나머지 파일을 모두 올려 커밋
  2. **Add file → Create new file** → 파일 이름 칸에 `.github/workflows/android-build.yml` 입력 → 이 패키지의 `.github/workflows/android-build.yml` 내용을 전체 복사해 붙여넣기 → **Commit changes**

**3) 자동 빌드 실행하기**
1. 저장소 상단 **Actions** 탭 클릭
2. 왼쪽 목록에서 **Android Debug APK Build** 클릭
3. 오른쪽 **Run workflow** 버튼 → Branch: `main` → 초록색 **Run workflow**
   - (main 브랜치에 push만 해도 자동으로 실행됩니다.)
4. 노란 점이 돌다가 **초록 체크(✓)** 로 바뀔 때까지 **3~5분** 기다리세요. (처음엔 7~10분 정도 걸릴 수 있어요.)
   - 빨간 X가 뜨면 로그를 펼쳐 어느 단계에서 멈췄는지 확인하고, 아래 **「⑥ 자주 겪는 문제」** 를 봐 주세요.

**4) APK 내려받기**
1. 완료된 실행 결과 화면 아래 **Artifacts** 칸 → **`parkgolf-all-in-one-debug-apk`** 클릭 → zip 다운로드
2. zip을 풀면 **`app-debug.apk`** 파일이 들어 있어요.

**5) 스마트폰에 설치해 보기**
1. `app-debug.apk` 를 카카오톡 «나에게 보내기» · 이메일 · USB 케이블 등으로 스마트폰에 옮깁니다.
2. 스마트폰에서 파일을 눌러 설치 → **「출처를 알 수 없는 앱 설치 허용」** 이 뜨면 파일 관리자(또는 카카오톡)에 허용을 켜 주고 **설치**.
3. 앱을 열고 확인해 보세요:
   - 구장 탭에서 구장이 보이고 검색·필터가 되는지
   - **내 주변 가까운 구장 TOP 10** → 위치 권한 허용 창이 뜨고 거리순 10곳이 나오는지
   - 구장을 눌렀을 때 **지도 열기 / 운영시간·예약·날씨 검색하기** 버튼이 브라우저로 열리는지
   - **7일 안전 체크리스트** → **기상청 날씨누리** 링크가 열리는지
   - 스코어 일지 저장 → 앱을 껐다 켜도 남아 있는지

> ℹ️ 이 APK는 **테스트용(디버그)** 이고 Play 스토어에 올릴 수 없습니다. 스토어 제출용은 ②의 **서명된 릴리스 `.aab`** 이 필요합니다.

---

## ② 로컬에서 아이콘 적용 + 서명된 릴리스 `.aab` 만들기

Play 스토어에 올리려면 **내 키로 서명한 Android App Bundle(.aab)** 이 필요합니다. 아래는 PC에서 하는 작업입니다.

### 준비물 (PC)
| 프로그램 | 버전 | 설치 주소 |
|---|---|---|
| Node.js | **20 LTS** | https://nodejs.org (LTS 선택) |
| JDK | **17** (Temurin 등) | https://adoptium.net |
| Android Studio | 최신 (Ladybug 이상 권장) | https://developer.android.com/studio |

> 💡 **왜 Capacitor 6.2.4인가요?**
> 2026-12 기준 Capacitor 최신은 9.x인데, 9.x는 Node 24+ / Java 21+ 가 필요해요. GitHub Actions의 Node 20 + Java 17 구성에서 가장 안정적으로 동작하는 버전이 **Capacitor 6.2.4**(`@capacitor/core`·`cli`·`android` 6.2.4, `@capacitor/geolocation` 6.1.1)입니다. `package.json`에 이 버전으로 고정해 두었어요. 나중에 최신 버전으로 옮기려면 `npm i @capacitor/core@9 @capacitor/cli@9 @capacitor/android@9 @capacitor/geolocation@9` 후 GitHub Actions의 Node를 24, Java를 21로 바꾸면 됩니다.

### 1) 프로젝트 준비 (터미널/명령 프롬프트, 이 폴더에서)

```bash
npm install
npx cap add android        # android/ 폴더 생성 (처음 한 번만)
python3 scripts/patch-android-manifest.py   # 위치·인터넷 권한 자동 추가 (Windows는 python 사용)
npx cap sync android       # www/ 최신 파일 복사
```

`patch-android-manifest.py` 가 `android/app/src/main/AndroidManifest.xml` 에 아래 3줄을 넣어 줍니다.
- `android.permission.INTERNET`
- `android.permission.ACCESS_FINE_LOCATION`
- `android.permission.ACCESS_COARSE_LOCATION`
(그리고 GPS 없는 기기도 설치할 수 있게 `uses-feature ... android:required="false"` 도 함께)

### 2) 앱 아이콘·스플래시 적용

이미 만든 `resources/icon.png`(1024×1024, 딥그린+골드 깃발+화이트 골프공)와 적응형 아이콘용 `resources/icon-foreground.png`(투명 배경 엠블럼)·`resources/icon-background.png`(딥그린 그라데이션)를 한 줄 명령으로 Android 아이콘 전체(mipmap)와 스플래시로 바꿔 줍니다.

```bash
npm run assets
# = npx @capacitor/assets generate --android --iconBackgroundColor '#1e6b4a' --iconBackgroundColorDark '#123a29' --splashBackgroundColor '#1e6b4a' --splashBackgroundColorDark '#0c2419'
```

→ 마지막 줄에 `android: 110 generated` 처럼 나오면 성공입니다. 둥근·스쿼클·원형 마스크(적응형 아이콘)에서도 배경 이음새 없이 깔끔하게 나옵니다.

또는 Android Studio에서: `android/` 폴더를 열고 → 왼쪽 `app` 우클릭 → **New → Image Asset** → Source Asset에 `resources/icon.png` 선택 → Next → Finish.

아이콘을 새로 디자인하고 싶으면 `scripts/make-icons.py` 의 그림 부분을 고친 뒤 `python3 scripts/make-icons.py` 를 다시 실행하면 `resources/icon.png` 와 `www/icon-*.png` 가 한 번에 다시 만들어집니다.

### 3) 서명 키스토어 만들기 (딱 한 번만, 절대 분실 금지!)

```bash
keytool -genkey -v -keystore parkgolf-release.keystore -alias parkgolf -keyalg RSA -keysize 2048 -validity 10000
```
- 비밀번호 2개(스토어 비밀번호, 키 비밀번호)를 묻습니다. **기억할 수 있는 강한 비밀번호**로 정하고 안전한 곳에 메모해 두세요.
- 이름·조직 등은 아무거나 입력해도 되지만, Play Console 개발자 정보와 조직명을 비슷하게 넣으면 좋습니다. (예: `KHS_LAB`, `국민건강안전연구소`)
- **이 `.keystore` 파일과 비밀번호를 잃어버리면 같은 앱을 다시 업데이트할 수 없습니다.** (Play App Signing을 쓰면 키 변경 신청은 가능하지만 번거롭습니다.) 클라우드 개인 보관함에 백업하고, GitHub에는 **절대 올리지 마세요** — `.gitignore`에 이미 막아 두었습니다.

### 4) 서명 설정 파일 두 개 만들기

**`android/key.properties`** (새 파일)
```properties
storePassword=키스토어에서_정한_스토어_비밀번호
keyPassword=키_비밀번호
keyAlias=parkgolf
storeFile=../parkgolf-release.keystore
```
> `storeFile` 은 `android/app/build.gradle` 기준 경로입니다. 키스토어를 `android/` 폴더 바로 위(프로젝트 루트)에 두었다면 `../parkgolf-release.keystore` 그대로 두시면 됩니다.

**`android/app/build.gradle`** — 아래 3군데를 수정합니다. (기존 파일 내용은 지우지 말고 해당 위치에 추가/교체만 하세요.)

① 파일 맨 위 `apply plugin: 'com.android.application'` 아래에 추가:
```groovy
def keystoreProperties = new Properties()
def keystorePropertiesFile = rootProject.file("key.properties")
if (keystorePropertiesFile.exists()) {
    keystoreProperties.load(new FileInputStream(keystorePropertiesFile))
}
```

② `android { ... }` 안에 `defaultConfig { ... }` 다음으로 `signingConfigs` 와 `buildTypes` 의 `release` 를 아래처럼 맞춥니다:
```groovy
    signingConfigs {
        release {
            if (keystorePropertiesFile.exists()) {
                keyAlias keystoreProperties['keyAlias']
                keyPassword keystoreProperties['keyPassword']
                storeFile file(keystoreProperties['storeFile'])
                storePassword keystoreProperties['storePassword']
            }
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android.txt'), 'proguard-rules.pro'
        }
    }
```

③ `defaultConfig` 안의 버전을 확인/올립니다. 앱을 업데이트할 때마다 `versionCode` 를 반드시 1 이상 올려야 합니다.
```groovy
        versionCode 1
        versionName "1.0"      // 원하면 "1.0.0" 으로 바꿔도 됩니다.
```

### 5) `.aab` 빌드하기

**명령어로:**
```bash
cd android
./gradlew bundleRelease      # Windows는 gradlew.bat bundleRelease
```
완료되면 아래 위치에 파일이 생깁니다.
```
android/app/build/outputs/bundle/release/app-release.aab
```

**Android Studio로:** `android/` 폴더 열기 → 메뉴 **Build → Generate Signed App Bundle / APK… → Android App Bundle → release → Finish** → 위와 같은 `app-release.aab` 생성.

> 참고: `./gradlew assembleRelease` 는 스토어 제출용이 아닌 `.apk` 를 만듭니다. Play Console에는 **`.aab`** 를 올리세요. (내부 테스트·프로덕션 모두 `.aab` 지원)

### 6) 웹 파일을 고쳤을 때
`www/index.html` 등을 수정했다면 빌드 전에 항상:
```bash
npx cap sync android
```
을 실행해 안드로이드 프로젝트에 복사한 뒤 다시 빌드하세요. (GitHub Actions는 자동으로 해 줍니다.)

---

## ③ Google Play Console 등록 체크리스트

### A. 계정 준비
- [ ] **Google Play Console 개발자 계정** 가입 — **$25(약 3만 5천 원) 1회 결제, 평생** 사용 (https://play.google.com/console)
- [ ] 개인 개발자 신원 확인 (신분증·주소 확인 등 요청 시 진행)
- [ ] Play Console → 설정 → **개발자 프로필**의 개발자 이름·이메일 주소 확인 (스토어에 공개될 연락처)

### B. 앱 만들기 (Console → **앱 만들기**)
- [ ] **앱 이름**: `파크올인원 · 파크골프의 모든 것`
- [ ] **기본 언어**: 한국어
- [ ] **앱 또는 게임**: 앱 / **무료** (무료 앱도 광고·앱 내 결제가 없으면 「무료」)
- [ ] 기본 앱 설정에는 패키지명 `com.khslab.parkgolf` 가 `.aab` 에서 자동 인식됩니다.

### C. 스토어 등록정보 (Console → **앱 페이지 → 스토어 등록정보 → 기본 스토어 등록정보**)
바로 복사해 쓸 수 있게 초안을 준비해 두었습니다.

- **앱 이름 (30자 이내)**: `파크올인원 · 파크골프의 모든 것`

- **간단한 설명 (80자 이내)**:
  > 전국 파크골프장 575곳 검색, 내 주변 구장 거리, 규칙·용품·인증·스코어 일지까지 한 번에!

- **자세한 설명 (4000자 이내)**:
  > 「파크올인원 · 파크골프의 모든 것」은 전국 575곳의 파크골프장 정보를 한 손에 담은 앱입니다.
  >
  > 📍 **전국 파크골프장 575곳**
  > - 시·도별, 규모(홀 수)별로 찾아보고 이름·주소로 바로 검색
  > - 구장별 주소·홀 수·KPGA 공인 여부·좌표 확인
  > - 네이버 지도로 바로 연결되어 길찾기까지 한 번에
  >
  > 🚶 **내 주변 가까운 구장 TOP 10**
  > - 「내 주변 가까운 구장」 버튼을 한 번 누르면 현재 위치에서 직선거리 기준 가까운 구장 10곳을 보여 줍니다. (위치는 기기 안에서만 계산되며 서버로 전송되지 않습니다.)
  >
  > 📅 **7일 안전 체크리스트**
  > - 출발 전·현장에서 꼭 확인해야 할 라운딩 안전 수칙 체크리스트
  > - 기상청 날씨누리로 오늘 날씨·특보 바로 확인
  >
  > 🏌️ **용품 · 인증 · 규칙 · 공략 · 자격증**
  > - 대한파크골프협회 공인 인증업체·자격증 안내
  > - 파크골프 경기 규칙과 PAR 3·4·5 공략, 상황별 실전 기술
  >
  > 📝 **스코어 일지 · 4인 동반 스코어카드**
  > - 날짜·장소·참가자·타수를 기록으로 남기고 언제든 다시 확인
  > - 4인 스코어카드: 티샷 순서 뽑기, 결과 복사, CSV 저장
  >
  > 회원가입도 로그인도 없습니다. 입력한 기록은 내 휴대폰에만 저장되고, 필요한 정보는 기상청 날씨누리와 네이버 검색으로 바로 이어집니다.
  >
  > ※ 구장 정보는 참고용이며, 실제 운영시간·요금·예약은 지자체와 협회 공지를 확인해 주세요.

- **앱 아이콘**: 512×512 PNG → `www/icon-512.png` 업로드
- **상단 그래픽 이미지(Feature graphic)**: 1024×500 PNG — 필요한 경우 `www/icon-512.png` 를 왼쪽에 두고 딥그린(`#1e6b4a`) 배경에 `파크올인원 · 파크골프의 모든 것` 문구를 넣어 간단히 만들 수 있습니다.
- **휴대전화 스크린샷**: 2장 이상 (실제 폰에서 앱을 열어 「구장」 탭 · 「내 주변 구장」 · 「스코어 일지」 화면을 캡처해서 올리세요. 16:9 또는 9:16, 최소 320px, 최대 3840px)
- **카테고리**: 스포츠 / **태그**: 스포츠, 정보
- **연락처 이메일**: `khslab@naver.com`

### D. 앱 콘텐츠 (Console → **앱 콘텐츠**)
- [ ] **개인정보처리방침**: `PRIVACY-POLICY-TEMPLATE.md` 를 공개 URL(GitHub Pages 등)에 올린 뒤 그 주소 입력
  - 올리는 방법은 `PRIVACY-POLICY-TEMPLATE.md` 맨 아래 **부록 B** 를 보세요.
  - 시행일·문의처를 확인해 실제 날짜·이메일로 맞춘 뒤 올리세요.
- [ ] **데이터 보안**: 「앱이 사용자 데이터를 수집하거나 공유합니까?」 → **아니요** (위치는 기기 내에서만 계산, 서버 전송 없음). 자세한 답변 표는 `PRIVACY-POLICY-TEMPLATE.md` **부록 A** 참고.
- [ ] **광고**: 「이 앱에 광고가 포함되어 있습니까?」 → **아니요**
- [ ] **콘텐츠 등급 설문**: 설문 진행 (스포츠 정보 앱, 폭력·성·도박·약물 등 해당 없음 → 보통 **전체 이용가 / 만 3세 이상**)
- [ ] **대상 연령**: 만 13세 이상 또는 전체(아동 대상 아님). 「만 14세 미만 아동에게 부적합」 선택 시 아동 대상 정책 질문은 모두 아니요.
- [ ] **앱 액세스**: 「모든 기능이 제한 없이 액세스 가능합니까?」 → **예** (로그인 없음)
- [ ] **민감한 권한 선언서**: 해당 없음 (위치 권한은 이 선언서 대상이 아닙니다. 위치는 개인정보처리방침·데이터 보안에 명시)

### E. 테스트 → 출시
- [ ] **내부 테스트** (Console → 출시 → 테스트 → **내부 테스트** → 새 버전 만들기): `app-release.aab` 업로드 → 테스트어 목록에 본인 Google 이메일 추가 → 저장 → **출시 시작** → 이메일의 링크로 설치해 최종 확인
- [ ] ⚠️ **신규 개인 개발자 계정은 프로덕션 출시 전 "비공개 테스트" 요건**이 있을 수 있습니다: **테스터 12명 이상 · 14일 이상** 비공개 테스트를 유지해야 프로덕션 출시 신청이 가능해요(2023-11 이후 개인 계정 대상 정책, Console에 요건이 표시됨). 테스터 모집이 필요하면 지인·협회 등에 테스트 링크를 공유하세요.
- [ ] **프로덕션** → 새 버전 만들기 → `app-release.aab` 업로드 → 출시 노트 작성 → **검토 요청**
- [ ] 심사는 보통 **1~7일** 걸립니다. 승인되면 스토어에 공개됩니다.

### F. 나중에 앱을 업데이트할 때
1. `www/index.html` 또는 `www/` 파일 수정 → `npx cap sync android` (GitHub Actions로 빌드하면 자동)
2. `android/app/build.gradle` 의 **`versionCode` 숫자 +1** (필수), `versionName` 도 올리기(예: 1.0.1)
3. 다시 `bundleRelease` → Play Console에 새 `.aab` 업로드 → 검토 요청

---

## ④ 이 패키지에서 바꾼 것 (기술 메모)

| 항목 | 내용 |
|---|---|
| 3×3 허브 홈·라이트/다크(v1.2.0) | **3×3 통합 플랫폼 허브 홈 + 라이트/다크 그린 테마 (`pg_theme_v1`, 기본 light)** — ① 첫 화면(쉬운 화면 홈)을 3×3 허브로 교체: 상단 헤더 `파크올인원` / `파크골프의 모든 것 · {지역}` + `☀ 라이트 / 🌙 다크` 토글(`localStorage pg_theme_v1` 저장) · 1번 카드 `오늘의 파크골프 지수`(`#indexCard`의 실제 GPS/선택 지역 Open-Meteo 점수·날씨와 실시간 동기화: 85+ 매우 좋음·최상! / 70+ 좋음 / 50+ 보통 / 주의) · 2번 CTA `파크골프장 예약`(`전국 903곳 구장 검색 · 실시간 예약 연결` → 야외 575+스크린 328 구장 찾기 화면 + 운영시간·예약·날씨 검색 안내) · 3×3 정사각 타일 9개(단색 SVG 선 아이콘 · 이모지 0): 구장 찾기 · 스코어카드 · AI 자세분석 / 대회 참가 · 파크퀴즈 · 파크게임 / 파크골프 여행 · 용품 쇼핑 · 파크골프 뉴스 · ② 연동: `스코어카드` → 앱 안 점수 기록(play/score) 즉시 열기, `파크퀴즈` → 자격증 문제 풀기 2,057문항, `파크게임` → 3D 파크골프 게임, 각 화면 상단에 `단독 앱으로 열기` 바(딥링크 `intent://…package=…` · `market://details?id=…` · 플레이 스토어 URL, 패키지 ID `com.khslab.parkgolfscore`·`com.khslab.parkgolflockquiz`·`com.khslab.parkgame`) · `파크골프 여행` → 준비 중 시트 + 전국 야외 구장 575곳·골프장 방문 도장(파크골프 여권), `용품 쇼핑` → 준비 중 시트 + 장비 및 공인용품·용품 질문 게시판(깨진/빈 화면 0) · ③ 하단 5탭 `홈 · 예약 · 기록 · 소통 · 내 정보`(기존 기능 매핑: 구장 찾기 · 점수 기록 · 이야기 나누기 · 전체메뉴/더보기) + 홈 도구 줄 `쇼츠 영상관 49편`·`119 긴급 도움`·`내 메뉴 고르기`·`글자 크기` · 안드로이드 세이프에어리어 포함 라벨 잘림 0 · ④ 보존: v1.1.1의 모든 기능(구장 DB·실시간 한줄평·동호회·대회·쇼츠 영상관 49편·2,057문항·3D 게임 BALL_R 0.10·새 버전 알림 팝업·`pg_custom_menu_v1` 42개 메뉴·홈 카드 6종 토글·음성 0건·토스트 즉시 닫기)은 legacy 쉬운 화면(`#hubLegacy`)·일반 화면에 100% 보존 · ⑤ `parkgolf-shell-v13`(network-first 유지) · `docs/version.json` 무변경(`latestVersionCode 10`) · `versionName 1.2.0` / `versionCode 15` |
| 야놀자 복원·가벼운 정돈·쇼츠 영상관(v1.1.1) | **v1.0.10 (vc12) 디자인 100% 복원 + 4가지 다듬기** — ① 1.1.0 리디자인이 망가뜨린 것을 `d487561`(v1.0.10) 그대로 되돌림: 야놀자식 2×3 둥근 아이콘 타일·금장 포인트(`#C9A24B`)·홈 위젯(`오늘의 파크골프 날씨`·`파크골프 최신 소식`·`내 파크골프 기록` ON/OFF)·`⚙️ 내 메뉴 고르기`(42개 기능·홈 카드 6종 토글 `pg_custom_menu_v1`)·상단 제목 **`파크올인원` / `파크골프의 모든 것`**(쉬운 화면)·`파크올인원 · 파크골프의 모든 것`(일반 화면)·3D 게임(초급·중급·고급 3코스 테마·골퍼 Raycaster·BALL_R 0.10)·새 버전 알림 팝업·`sw.js` network-first·음성 0건·2,057문항·`코스 전략`·`119`·`글자 크기` 독립 토글 ② **야놀자 스타일 유지 + 가벼운 정돈** — 과한 그림자(헤더·타일·탭바·카드)를 옅게, 이중 링·겹친 1.5~2px 테두리를 1px 단일 보더로, 답답한 여백(카드·타일·목록 간격)을 살짝 넓혀 눈이 편안한 야놀자 스타일 ③ **토스트 즉시 닫기** — 탭 이동(`showTab`)·서브탭(`setSubTab`)·쉬운 화면 이동(`enterEasyHome`·`exitToScreen`·`showEasySub`·`backFromSub`) 시 남아 있던 토스트(`KPGA 공인 구장만 모아서 보여드려요.` 등)를 즉시 닫음(`__pgA11y.hideToast`) ④ **쇼츠 영상관** — `전체 · 건강 · 안전 · 산업` 4개 필터 탭 + 개수 배지(49/21/17/11): 산업=`1분 파크골프연구` EP.01~11(11편) · 건강=`1분 건강연구`(21편) · 안전=`1분 파크골프 안전교실`(17편) — 모두 국민건강안전연구소(@KHS_lab) 유튜브 공개 쇼츠의 실제 URL(2026-12-26 oEmbed 확인) · 쉬운 화면 `배우기 → 쇼츠 영상관 · 건강·안전 / 산업`, 일반 화면 `전체메뉴 → 건강·안전·산업`·`더보기 → 쇼츠 영상관 49편`·홈 빠른 메뉴 `쇼츠` 로 진입 ⑤ `parkgolf-shell-v12`(network-first 유지) · `docs/version.json` 무변경(latestVersionCode 10) |
| 원본 미니앱 | `miniapps/parkgolf-map/index.html` (146,667 bytes, 구장 575곳·safeList 포함 최종본)을 그대로 기반으로 사용 |
| `prompt:` 링크 정리 | **총 2곳 모두 교체 (잔존 0건)** — ① 안전 체크리스트 카드의 버튼 → **기상청 날씨누리**(`https://www.weather.go.kr/w/index.do`) 새 창 링크, ② 구장 상세 시트의 「운영시간·예약·날씨 검색하기」 버튼 → 구장 이름을 검색어로 하는 **네이버 검색**(`https://search.naver.com/search.naver?query=…`) 새 창 링크. 피클 앱 전용 스킴이 남아 있지 않아 일반 Android WebView(브라우저)에서도 모든 버튼이 동작합니다. |
| `<head>` 추가 | `manifest.json` 연결, `theme-color #1e6b4a`, `icon-192.png`/`apple-touch-icon`, 설명 메타, 모바일 웹앱 메타 |
| 서비스워커 | `www/sw.js` 추가, `index.html` 하단에서 `https://` 이면서 `localhost`(Capacitor WebView의 `https://localhost`)·`127.0.0.1`·`file://` 가 **아닐 때만** 조용히 등록(`try/catch` + `.catch()`) → Capacitor에서는 에러 없이 비활성, 웹(PWA)에서는 오프라인 캐시 동작 |
| 외부 링크 | 모두 `target="_blank" rel="noopener"` → Capacitor Android 에서는 기본 브라우저(외부 앱)로 열립니다 |
| 아이콘 | `resources/icon.png`(1024), `resources/icon-foreground.png`·`resources/icon-background.png`(적응형), `www/icon-512.png`, `www/icon-192.png`, `www/icon-maskable-512.png` — 딥그린 그라데이션 바탕에 골드 깃발·화이트 골프공·그린 언덕. 48px까지 뭉개짐 없이 식별 확인, `@capacitor/assets` 생성 결과(적응형 원형·스쿼클)도 직접 미리보기로 확인 |
| Capacitor | `@capacitor/core`·`@capacitor/cli`·`@capacitor/android` **^6.2.4**, `@capacitor/geolocation` **^6.1.1** (Node 20 / Java 17 호환 안정 버전, 2026-12 기준 최신은 9.2.1 · Node 24/Java 21 필요) |
| 위치 | 기존 `navigator.geolocation` 그대로 사용 + 매니페스트에 `ACCESS_FINE_LOCATION`·`ACCESS_COARSE_LOCATION` 추가 → Android WebView가 시스템 위치 권한 창을 띄움 |
| 3D 게임 시야 개방·조작(v18.3) | 3D 뒤에서 시점: 하단 거대 블러 게이지 박스 제거 → **오른쪽 가장자리 초슬림 세로 파워 게이지(12px)** + **우하단 원형 샷 버튼(지름 68px, touch-action:none)** + **좌하단 1줄 숫자(예: `81% 충전 중… 떼면 샷!`)**. 조작은 **1회 홀드&릴리즈**(`pointerdown` 꾹 누르면 게이지 0→100% 충전 → `pointerup`/`pointercancel` 떼는 순간 바로 스윙·샷, 아주 짧게 눌러도 최소 10% 파워). 정확도는 미세 랜덤 + **거리 마커(필요 파워) ±3.5% 중앙 보너스 = 완벽 스트레이트**. 3D 캔버스 좌우 드래그 조준(-30°~+30°) 유지. 상단 HUD는 2줄(메인 1줄: 홀·거리·조준 + 아이콘 버튼 📋🗺 / 서브 1줄: 타수·합계·지형)로 다이어트 → 골퍼·공·페어웨이 시야 확보 |
| 관리자 전체 콘텐츠 숨김·복구(v18.5) | 관리자 PIN(`ADMIN_PIN_HASH` 솔트+SHA-256 해시 비교) 로그인 시 **뉴스(`news_hide`)·대회(`comp_hide`)·쇼츠(`short_hide`)** 카드마다 `🗑️ 숨기기` → `community_posts` 에 `approved=false` 로 서버 저장(2시간 자동 갱신·전 유저 화면 즉시 제외, `localStorage` 캐시 병행). 관리자 대시보드에 **`🙈 숨김 관리`** 탭 추가 — 숨긴 뉴스·대회·쇼츠 목록과 원클릭 `↩️ 복구`(실제 DELETE). 한줄평·소통 글(전체 게시판)·댓글·공지는 기존 관리자 `🗑 삭제`(실제 DELETE) 유지. 실서버 `community_posts_board_check` 제약이 예약 board 저장을 23514로 막으면 `board=gear`·`approved=false`·`body=v185hide\|<예약board>\|<키>` 마커로 자동 우회(새 SQL·테이블 없음). 예약 board 행은 소통 목록·승인 대기·공지 목록에서 항상 제외 |
| 네이티브 한국어 읽어주기(v18.5) | `@capacitor-community/text-to-speech` **^5.1.0** 추가 — Android WebView에 `window.speechSynthesis` 가 없어 소리가 안 나던 문제 해결. 공용 `speakKo(text)` / `stopSpeakKo()` 헬퍼가 **① `window.Capacitor.Plugins.TextToSpeech`(ko-KR·rate 0.95·pitch 1.0·category ambient·stop 지원) → ② 웹 `speechSynthesis` 폴백 → ③ 미지원 안내** 순으로 동작. 지수·규칙·게임 용어·안전 수칙·초간단 스코어·119 행동요령·쉬운 화면·가이드·자격증 문제·뉴스의 모든 `🔊 읽어주기` 버튼 연결(읽는 중 같은 버튼을 다시 누르면 중지) |
| 읽어주기 자동 정지·라벨 동기화(v18.6) | **긴급 버그 수정** — `뉴스 읽어주기` 등 읽는 중에 다른 탭·서브탭·쉬운 화면·모달로 이동해도 소리가 계속 나오던 문제 해결. ① 하단 메인 탭 5종(`showTab`) · 더보기 서브탭 9종(`setSubTab`) · 쉬운 화면↔일반 화면(`setSeniorMode`) · 모달/시트(구장 상세·인증샷·119·초간단 스코어·파일 대체) 열기/닫기 · 규칙 보기 모드·자격증 문제 유형·소통 게시판 칩 전환 시 **즉시 `stopSpeakKo()`** ② `visibilitychange`(`document.hidden`) · `pagehide` · `window blur` · Capacitor `App.addListener('appStateChange')`(`isActive:false`) + `MainActivity.java` `onPause()`/`onStop()` → `window.stopSpeakKo()` 로 백그라운드·화면 꺼짐·앱 전환 시 즉시 정지 ③ 읽는 동안 버튼 라벨 **`⏹ 읽기 중지`** 유지, 정지·완료 시 원래 라벨(`🔊 뉴스 읽어주기` 등)로 복구 ④ 네이티브 연속 읽기 문장 큐(`ttsSeq` 세대 토큰) — `TextToSpeech.stop()` 과 함께 대기 중인 다음 문장까지 즉시 취소해 정지 후 다음 문장이 절대 튀어나오지 않음(뉴스 읽어주기는 `data-tts-queue="1"` 로 항상 문장 단위 연속 읽기, 140자 초과 글도 문장 청크로 분할) |
| 백그라운드 TTS 정지 네이티브 연동(v18.6) | `@capacitor/app` **^6.0.3** 추가(App `appStateChange` 이벤트 + `backButton` 리스너 — 열린 모달을 먼저 닫고 없으면 기존처럼 `App.exitApp()` 로 앱 종료해 뒤로가기 동작 보존) · `scripts/patch-android-manifest.py` 가 빌드 때 생성되는 `MainActivity.java` 에 `onPause()`/`onStop()` 오버라이드를 넣어 `bridge.eval("window.stopSpeakKo && window.stopSpeakKo()")` 호출(멱등 패치) |
| 네이버·카카오 지도 검색링크 수정(v18.7) | **긴급 버그 수정** — 네이버 지도 버튼이 `구장명 + 긴 도로명/지번 전체 주소`를 합쳐 검색해 `검색 결과가 없습니다`(예: 강릉파크골프장·기린국민체육센터 파크골프장)가 뜨던 문제 해결. ① 네이버 지도는 **구장명 단독**(괄호 부가설명만 제거, 주소·도로명·번지·층수·시/군/구 미부착)으로 검색 — 야외 구장 카드·스크린 매장 카드·내 주변 TOP 10·대회 카드가 모두 공용 `naverMapQuery()` 를 거침. ② 네이버에 구장명 그대로는 0건인 5곳은 실측 확인한 네이버 등록명으로 검색(`NAVER_QUERY_OVERRIDES`: c12 `기린국민체육센터` · c125 `산청군 시천파크골프장` · c357 `금정구 스포원` · c389 `마포구 난지천공원` · s284 `아고스타 무선파크골프스크린&용품`). ③ 카카오맵은 좌표가 있는 566곳 `link/to/이름,위도,경도`(핀 길찾기), 좌표 없는 곳은 `link/search/이름`. ④ 구장 상세 시트 맨 아래에 작은 **`📍 주소로 찾기 (네이버 지도)`** 보조 링크(주소만 단독 검색 — 이름이 바뀐 신설 구장도 잡힘) 추가. |
| 지도 링크 검증(v18.7) | jsdom 신규 116 PASS — 903곳(야외 575+스크린 328) 전수 생성 URL에서 주소·도로명·번지·층수·괄호·숫자 누수 0건, 강릉파크골프장(`강릉파크골프장`)·기린국민체육센터(`기린국민체육센터`) 확인. headless Chrome 실네트워크 16/16 네이버 결과 일치 · 카카오 리다이렉트 16/16 · 모바일 네이버 리다이렉트 쿼리 전달 6/6 · 390×844 스크린샷 확인. |
| 골프픽스급 AI 스윙 분석(v18.8) | **AI 스윙 자세 분석 업그레이드 — 100% 기기 내 JS(유료 GaaS API 0)**. ① **오버레이 캔버스**: 에메랄드·골드·화이트 골격선 + 머리 고정 원(십자선)·어깨/골반 기울기선·척추 기준선·양발 너비 바·손목 스윙 궤적(클럽헤드 트레일) 곡선, 레이어 토글 **🦴 골격선 · 〰️ 궤적 · 📏 중심선** ② **4컷 스윙 시퀀스(어드레스 → 백스윙 탑 → 임팩트 → 팔로스루)**: 영상을 올리면 9개 후보 프레임의 손목 궤적으로 4대 순간을 자동 추출(`v18PickMoments`)해 2×2(넓은 화면 4열) 스트립으로 표시, **컷을 누르면 각도 라벨·궤적과 함께 확대**되고 영상 컷은 ◀ ▶ 0.02초 미세 조정·[현재 화면 위치로 교체] 가능. 사진 1컷은 시퀀스를 숨기고 자세 항목만 계산 ③ **5대 파크골프 지표 스코어카드**: 종합 0~100점 + 등급 **A+/A/B+/B/C+/C**, **① 어드레스 안정성**(무릎 150~170°·척추 20~35°·양발 너비 ×0.9~1.5) **② 머리 고정**(임팩트 구간 상하·좌우 흔들림 %) **③ 스윙 템포·리듬**(백스윙:다운스윙 2~3:1 진자) **④ 팔로스루·피니시 균형**(중심 오프셋·척추 유지·손 높이) **⑤ 스윙 궤적 일관성**(임팩트 이탈·백스윙↔팔로스루 대칭). 각 지표에 근거 배지(**자세 / 영상 모션 / 부분 측정 / 영상 필요**)와 촬영 각도 추정(정면·측면·사선)에 따른 **정직 표기** ④ **원포인트 코칭**: 잘한 점 2 · 핵심 교정 포인트 2(파크골프 우드 클럽·저탄도 굴리기 기준) · 오늘의 연습 드릴 2~3, **🔊 코칭 읽어주기**(기존 `speakKo()`/`stopSpeakKo()` 연결 — 탭 이탈 시 자동 정지) ⑤ **결과 카드 저장/공유**: 4컷 스트립(또는 분석 사진) + 점수·등급 + 5대 지표 + 교정 팁 + `파크올인원` 워터마크 1080px PNG ⑥ **최근 분석 기록**: `localStorage`(`pgAi18History`) 최대 10건·썸네일·직전 대비 개선폭 ⑦ MediaPipe 랜드마크에 머리(코/양귀)·양발·양골반 확장(기존 7관절·4대 각도 계산 100% 보존) |
| 자격증 문제은행 2,057 통합(v1.0.1) | 파크퀴즈 v4.1의 전체 문제은행 **2,057문항**을 자격증 탭에 통합 — 파크골프 1,114(기존 814문항 100% 보존 + 공식 규정 기반 4지선다 300) · 생체·노인·유소년 필기 9과목 4지선다 900 · 국가자격 구술·실기 연습 43. 유형 필터(전체/OX/단답/구술·면접/4지선다) · **🔥 핵심 빈출만 풀기** 토글과 배지(핵심/높음/심화) · 9과목 선택 · 문제은행 전체 검색/펼치기 · 해설/모범답안 읽어주기(v18.6 `ttsSeq` 자동 정지 연동) 추가. 면책: 자체 제작 학습용 문제이며 공식 기출 원문이 아님 |
| 자격증 통합 검증(v1.0.1) | jsdom 신규 160 PASS(2,057 데이터·유형 필터·9과목·핵심 빈출·전체 목록·TTS 자동 정지·JS 오류 0) + 기존 v18.7/v18.8 jsdom 회귀(814→2,057 표기 변경 외 전부 통과) + 실브라우저 390×844 스크린샷 4장 |
| 쉬운 화면 6분류 · 말로 찾기(v1.0.2) | 첫 실행 기본값을 **쉬운 화면**(`pg_senior_mode` 기본 `easy`)으로 바꾸고, 상단 **쉬운 화면 ↔ 일반 화면** 원터치 토글을 유지. 2×3 둥근 타일 6영역 — **01. 골프장 찾기 · 02. 점수 기록**(에메랄드 강조, 먼저 배치) · 03. 대회·경기 · 04. 실력 키우기 · 05. 배우기 · 06. 함께 즐기기(기존 기능 100% 보존, 기능별 큰 pill 서브메뉴 · 모든 화면 `홈`·`뒤로가기`). 상단 **오늘의 파크골프 날씨** 카드(점수·한 줄 조언·기온·체감·강수·바람·`소리로 읽어주기`), **말로 찾기** `SpeechRecognition`(ko-KR) 의도 매칭 + 미지원/권한 거부 시 원터치 예시 버튼 8개·직접 입력. 하단 5탭 `홈·골프장·점수기록·대회·전체메뉴`(아이콘+글자, 64dp). 쉬운 말 사전 14종 라벨 적용 |
| 자격증 문제 풀기 간편 화면(v1.0.2) | 최상단 **민간자격(파크골프 1,114문항) / 국가자격(생체·노인·유소년 943문항)** 2분류 버튼 · 유형 1줄 `전체/OX/단답/구술/4지선다` · 2줄 `🔥 핵심 빈출만` + **`과목 선택 ▾`(기본 접힘 2열 pill 그리드)** · 4지선다 보기 버튼 54px · 첫 문제가 첫 화면에 바로 보이는 컴팩트 헤더. 2,057문항 데이터·검색·`ttsSeq` 읽어주기 자동 정지·오답노트·모의고사·타임어택 100% 보존 |
| 필드테스터 버그 3종 수정(v1.0.2) | ① **실시간 한 줄 평** — 등록 직후 서버 응답을 기다리지 않고 목록 맨 위에 즉시 반영(낙관적 업데이트), 자동 갱신 중 `최신 정보 보기`를 누르면 끝난 뒤 한 번 더 불러오고 결과를 알려줌 ② **구장 선택 검색** — 공백·부분 낱말을 무시하는 공용 `pgCourseMatch()`/정확 일치 우선 `pgCourseRank()` 로 `부주산`·`목포 부주산`·`부주산 국제` 모두 일치 구장이 맨 위에 선택됨 ③ **`우리 동호회·클럽 무료 등록`** 버튼 — 전용 등록 모달(이름·지역·소개·닉네임) → `함께 칠 사람 찾기`(join) 게시판 글쓰기 폼으로 정확히 이동(자유게시판 오연결 제거) |
| 제목·홈 스크롤·3D 스탠스(v1.0.3) | ① 쉬운 화면 홈 헤더를 **`파크올인원` / `파크골프의 모든 것`** 으로 교체(옛 `파크골프 ALL IN ONE` / `홀인원을 위한 올인원` 0건) ② 홈 하단 여백 `calc(140px + env(safe-area-inset-bottom))` + `100dvh`·`height:auto`·`overflow:visible` 로 **내 파크골프 기록 카드까지 하단 5탭 위로 스크롤**(390×844 scrollHeight 861 / maxScrollY 17, 360×740 maxScrollY 121, 기록 카드가 탭 위 91px) ③ 3D 골프 **공 바닥 클램프** `getTerrainHeight()`(지형+페어웨이 0.07·러프 0.03·그린 0.11·티패드 0.10·벙커 돔) + `ballY = max(groundY + BALL_R)`·홀컵(holed)은 컵 원반 +0.18, 그림자·조준 점·골퍼 발도 표면 기준, 공 테두리·밝은 흰 공 ④ 3D 골퍼를 **홈 진행 방향과 수직(-90°) 옆모습 어드레스**로 돌리고 클럽을 **어깨 중심 Z축**(`arm.rotation.z`)으로 백스윙(+2.05) → 임팩트(0) → 팔로스루(-2.0) 스윙
| 날씨 지역 칩·지역 선택(v1.0.4) | ① 쉬운 화면 **오늘의 파크골프 날씨** 카드 제목 줄 바로 아래에 **지역 칩** `📍 내 위치(목포) · 지역 바꾸기 ▾`(에메랄드·골드·크림 pill, `📍` 중복 없이) — `syncWeather()` 가 일반 화면 `#indexLocTxt` 지역명을 실시간 동기화, 위치 확인 중에는 `📍 위치 확인 중…`(로딩 중 `지역 바꾸기` 숨김) ② 칩을 누르면 **지역 선택 바텀시트**(`#easyLocModal`) — 맨 위 `📍 내 위치 자동 확인 (GPS)` + **전국 주요 시·도 17개 지역**(서울·부산·대구·인천·광주·대전·울산·세종·수원/경기·춘천/강원·청주/충북·천안/충남·전주/전북·목포/전남·안동/경북·창원/경남·제주) 3열 버튼, 현재 지역 활성 표시, 배경 탭·× 닫기 ③ 지역을 고르면 기존 Open-Meteo 로더가 그 지역 좌표로 **재조회**해 **쉬운 화면·일반 화면 날씨 카드가 모두 즉시 갱신**되고 `localStorage(pg_index_loc)` 에 저장돼 다음 실행에도 유지(일반 화면 지역 셀렉트·내 위치 버튼과 같은 값) ④ GPS 성공 라벨은 가장 가까운 지역명으로 `내 위치(목포)`(좌표 대신), 로딩 중 다른 지역을 고르면 마지막 선택을 대기열로 이어서 조회(선택이 묻히지 않음) ⑤ v1.0.3 제목·홈 스크롤·3D 공 클램프·옆모습 스탠스 100% 보존 |
| ⚙️ 내 메뉴 고르기(v1.0.5) | 쉬운 화면 홈 하단 `내 파크골프 기록` 아래 · 5탭 위에 **큼직한 에메랄드/골드/크림 버튼 `⚙️ 내 메뉴 고르기 (내가 쓰는 기능만 남기기)`**(#easyMenuCustomizeBtn) + `전체메뉴` 화면 상단 pill(#easyAllCustomizeBtn) ② 체크리스트 모달(#easyMenuCustomModal): 상단 `보이는 메뉴 N / 42개` · `전체 켜기` · `기본값 되돌리기`, **6개 분류 카드 그룹**(01. 골프장 찾기 ~ 06. 함께 즐기기)에 큰 분류 체크박스(전체 ON/OFF · 부분 선택 시 indeterminate) + 켜진 개수(예: 5/8) + 접이식(▾/▸), 분류 안 **42개 기능 전체를 54px 터치 행**으로 체크리스트 표시 · 별도 **`홈 카드 표시` 그룹 3개 토글**(오늘의 파크골프 날씨 · 파크골프 최신 소식 · 내 파크골프 기록) ③ 안내 문구 "핸드폰 홈 화면처럼 자주 쓰는 버튼만 골라 두세요. 뺀 버튼은 언제든 다시 넣을 수 있어요." + "숨겨도 내 기록과 점수는 절대 지워지지 않아요. 언제든 다시 켤 수 있어요." · 하단 고정 `저장하고 홈 보기` → 모달 닫힘 + 홈·분류·전체메뉴 즉시 반영 + 토스트 `내 메뉴 설정이 저장됐어요!` ④ 반영: 분류 기능이 모두 꺼지면 홈 카드 숨김, 일부만 꺼지면 `N개 메뉴 사용 중` 표시 + 분류 화면에서 체크 해제된 기능 숨김, `#easyCategoryGrid` **grid-auto-flow: row dense** 로 빈칸 없이 앞부터 정렬, 남은 타일이 홀수면 마지막 1장을 가로 꽉 찬 `.ez-tile-wide` 카드로 2열 균형 유지 · 홈 카드 3개는 즉시 표시/숨김(날씨 카드는 `syncWeather()` 이후에도 숨김 유지) ⑤ 저장: `localStorage(pg_custom_menu_v1)` 에 숨긴 ID·홈 카드 표시만 JSON 저장(다른 기록·점수·지역 데이터는 절대 삭제·변경하지 않음, 다시 켜면 100% 그대로) · 앱 재실행에도 유지 ⑥ 안전장치: 마지막 1개 기능/분류를 끄려 하면 `최소 1개 메뉴는 남겨 주세요` 토스트로 막음 · 모두 숨겨진 저장값이어도 홈 중앙 **`홈이 비었어요` → ⚙️ 내 메뉴 고르기 복구 버튼**(#easyHomeEmpty) · `전체 켜기`(42개 메뉴만) / `기본값 되돌리기`(홈 카드 포함 기본값 즉시 복구 + 저장값 삭제) · v1.0.4 지역 칩·17개 시·도 바텀시트·헤더·홈 스크롤·3D 스윙·자격증 2분류 100% 보존 |
| 쉬운 하단 탭·홈 누락·아이콘 정렬·3D 공 클램프(v1.0.7) | **실기기 피드백 핫픽스** — "일반에서는 내가분명 메뉴뺏는데 홈에 남아잇구 / 쉬운모드는 내가분명 메뉴뺏는데 가운데 탭들이 살아잇음" + "3d게임 아직도 공이 잔디아래로굴러" ① **쉬운 화면 하단 5탭 연동** — `#easyTabBar` 도 일반 화면과 같은 `pg_custom_menu_v1` 규칙: 홈 항상 · 골프장=`01. 골프장 찾기` · 점수기록=`02. 점수 기록`+스킬·게임 연결 항목(일반 화면 `PLAY_IDS` 와 동일) · 대회=`03. 대회·경기` · 전체메뉴=남은 메뉴가 0개거나 01·02·03 밖 메뉴가 없으면 숨김(빈 홈 복구·`⚙️ 내 메뉴` 는 항상 접근 가능) · 숨긴 탭이 빠지면 남은 탭 `repeat(N, 1fr)` 균등 폭 · 활성 탭이 숨겨지면 쉬운 홈으로 안전 이동 ② **일반 화면 홈 누락 섹션 보완** — `#homeVenueHead`(📍 추천·공인 구장 코스 전략 제목 줄) · `#homeVenueGrid`(6곳 카드 그리드) · `#homeQuickGrid2`(2×2 큰 카드 묶음) · `#homeQuickGrid`(빠른 메뉴 줄)를 `NORMAL_TARGETS` 에 추가(규칙 74→78) · `#panel-home` 직계 자식 15개 전수 감사(누락 0건, 119·글자 크기·첫 실행 환영카드·쉬운 화면 전용 카드만 기본 유틸로 유지) ③ **홈 빠른 아이콘 가로 정렬** — `.home-quick-grid{grid-auto-flow:column;grid-template-rows:repeat(2,auto)}` 라서 2개만 남으면 1열 2행(세로)으로 떨어지던 문제 → 남은 아이콘이 한 줄에 들어가면(`<=4개`) `.is-one-row` 로 1행 배치(왼쪽부터 가로 나란히·spacer 숨김), 한 줄을 넘으면 기존 2행 가로 스크롤 유지, 0개면 줄 자체 숨김 ④ **3D 공 잔디 침하(굴러가는 중) 수정** — 원인: v1.0.3 클램프는 해석적 `getTerrainHeight` 기준인데 실제로 그려지는 러프·페어웨이 리본 메시는 폭 방향 꼭짓점이 좌우 2개뿐이라 폭 15~30m 삼각형 chord 가 해석적 표면보다 위로 솟는 구간이 있음(홀 A 1번 경로 365샘플 중 193곳·최대 +1.22m, 페어웨이 중앙 최대 +0.78m · 실제 티샷 굴러가는 179프레임 중 97프레임이 잔디 아래·최악 -0.46m) → 실제 렌더링 잔디 메시(바닥·러프·페어웨이·그린·티패드·벙커)를 `S.world.surfaces` 로 보관하고 **매 프레임 공 바로 아래로 `THREE.Raycaster` 를 쏘아** 가장 위에 그려진 잔디 표면 y 를 구해 `ball.y = max(기존 클램프, max(해석적, 메쉬) + BALL_R + 0.04)` 로 클램프(컵인 때만 컵 안 자리 유지) · 그림자도 잔디 표면 +0.02 · 굴러가는 179프레임 전부 여유 0.04~0.084m(>=BALL_R) ⑤ v1.0.6 기능·데이터 100% 유지 · `parkgolf-shell-v7` · v107 jsdom 141 PASS · v106 203 PASS · v105 785 PASS · 실브라우저 390×844 스크린샷 4장 |
| 3D 실사풍 업그레이드·공 크기·홈 카드 독립(v1.0.8) | **진짜 Three.js WebGL `3D 뒤에서` 게임을 실사풍 3D 로 업그레이드** (사진 배경 2D 아님) — ① **절차적 실사 텍스처**(CanvasTexture · 외부 이미지·네트워크 0 · 용량 0): 페어웨이 밝은/짙은 에메랄드 **잔디 깎은 줄무늬**(3m 타일) + 잔디결 노이즈 · 그린 고운 4줄 잔디 + 프린지 링 · 러프 거친 풀결 · 바깥 바닥 얼룩 · 벙커 **규사 물결+알갱이**(bump) · 티패드 원형 잔디 매트(흰 페인트 링) · 딤플 공 텍스처 · 하늘 구름 텍스처 · 깃발 홀 번호 텍스처 ② **하늘·조명·원근**: 스카이 돔(반지름 380 · 지평선 연하늘→하늘색 · 흰 구름 · 태양 글로우 스프라이트) · 하늘빛 안개(`Fog(0xd9eaf5, 70, 420)`) · `HemisphereLight`+따뜻한 `DirectionalLight`(그림자 1024 · 공 추적)+`AmbientLight` · ACES 필름 톤매핑 · sRGB · PCFSoft 그림자 · 비등방성 필터 ③ **입체 풍경·오브젝트**: 충돌 나무(`lay.trees` 위치·반지름 100% 보존)와 코스 양옆·먼 숲·그린 뒤편 풍경 나무 71그루(입체 소나무 41·활엽수 29·벚꽃 6) · 3겹 원경 산 능선(150/240/350m)+먼 들판 · 구릉형(부주산) 반짝이는 바다 띠+햇빛 물결 · 금속 홀컵 링·컵 안쪽 벽·깃대 골드 피니얼 · 깃발 꼭짓점 물결(12×4 세그먼트) · 해저드 빨간 깃발 · 반짝이는 `MeshPhysicalMaterial` 공(clearcoat) · 골퍼·나무·말뚝·공 그림자 · 그린 근접 시 카메라가 다가가고 화각 58°→49.5° 부드러운 줌 · 티샷 직후 0.7m 살짝 뜨는 궤적 ④ **실기기 피드백(#28714/#28717)**: `BALL_R` 0.28 → **0.10**(지름 20cm) · 그림자 2.1×·조준 점선 `DOT_R 0.075` · **조준 점선 y = `meshSurfaceYAt` 메쉬 표면 + DOT_R + 0.03**(잔디에 파묻힘 수정) · 그림자 y = surfY + 0.03 · 티마커가 티 매트 위에 올라섬 · **홈 카드 독립**: `#homeNoticeNews`·`#grpHistoryCard`·`#logCountRow`·`#logList` 규칙 `by: []` (카드 토글만으로 일반·쉬운 화면 홈에 독립 표시) ⑤ **v1.0.7 보존**: `surfaces` 6종·`Raycaster` 클램프(`surfY + BALL_R + SURFACE_MARGIN 0.04`)·`getTerrainHeight`·90° 옆모습 스윙·내 메뉴 고르기·쉬운 하단 탭·기록·점수·지역 100% · `parkgolf-shell-v8` · v108 jsdom 96 PASS · 실브라우저 390×844 DSF2 `pageerror 0`·굴러가는 186프레임 전부 여유 >= 0.04m · 데모 영상 `downloads/parkgolf-webgl3d-realistic-demo.mp4`(9.37초) + 스크린샷 3장 |
| 음성 버튼 삭제·일반 화면 숨김 완성·3D 난이도 테마(v1.0.10) | ① **잔존 음성 버튼 0건** — `🎤 말로 구장 찾기`(구장 검색·초간단 스코어) · `🎤 말로 찾기`(쉬운 화면 서브 상단) 버튼과 `#easyVoiceModal` 모달·음성 인식 핸들러 전부 삭제 ② **일반 화면 홈 숨김 완성** — `내 메뉴 고르기 → 홈 카드 표시`에 `추천·공인 구장 코스 전략` · `긴급 도움 (119)` · `글자 크기 조절` 토글 3개 추가(기본 ON · `pg_custom_menu_v1` 저장 · 재실행 유지 · 기존 `날씨/소식/내 기록` 독립 토글 그대로) ③ **3D 게임 난이도 3코스** — 코스 선택을 `초급(봄 공원) · 중급(강변·바닷가) · 고급(가을 산악)` 3개만으로 정리(실제 구장 이름 0건 · 기존 홀 데이터·물리는 그대로 재사용) · 코스별 하늘·원경·나무 비중·지형 테마 차별화 ④ **3D 골퍼 바닥 침하 수정** — 골퍼 발바닥도 공과 같은 Raycaster 실제 메쉬 표면(`sampleGroundY`) 위에 고정(페어웨이·러프 어디서든 침하 0) · `parkgolf-shell-v10` |
| 새 버전 알림 팝업(v1.0.9) | 앱 시작 1.5초 후 `https://mangrove2079.github.io/parkgolf-all-in-one/version.json` 을 비차단(`cache: no-store` · 4초 타임아웃 · 실패 시 조용히 무시)으로 조회 → `latestVersionCode` 가 현재 앱(11)보다 높으면 **어르신 친화 큰 모달** `새 버전이 나왔어요!` (`v{latestVersion}` · `notes` · `기존 점수·기록은 그대로 유지돼요!`) · 주 버튼 `지금 업데이트`(네이티브 `market://details?id=com.khslab.parkgolf` → 실패 시 Play 스토어 URL) · 보조 버튼 `나중에`(`pg_update_dismissed_vc` 저장 후 닫기 · 같은 버전 24시간 숨김 · `minSupportedVersionCode` 가 높으면 강제 업데이트로 `나중에` 숨김) · 이용 가이드 하단 `📱 앱 정보 · 버전` 카드에 `업데이트 확인` 수동 버튼(`최신 버전(1.0.9)을 사용 중이에요!`) · 심사 전이라 `docs/version.json` 은 `latestVersionCode: 10` 유지 |
| 일반 화면 숨김 연동(v1.0.6) | ① **일반 화면 전수 매핑** — 42개 메뉴 → 일반 화면 5탭(`data-tab`: 골프장·점수기록·대회·전체메뉴, 홈은 항상 표시)·4개 서브탭 그룹(구장 3 · 점수 기록 4[점수 기록하기·내 자세 확인·어디로 칠까요?·🎮 게임] · 대회 3 · 전체메뉴 8 · 자격증 3)·홈 빠른 메뉴 11개·큰 카드 4개·홈 "지금 많이 보는" 칩 3개·점수 기록 모드 칩(4인 동반/개인 9홀 일지·기록 통계)·게시판 칩 3개·게임 2.5D/3D 시점 버튼·카드·버튼·시트 버튼(NEAR·KPGA 공인 필터·지도 3종·운영시간·초간단 스코어·인증샷·공유·라운딩 일지·통계·지난 기록·대회 카드 7종 · 더보기 디렉토리 22개 · 여권 · 날씨/소식/대회 띠 등)를 `NORMAL_TARGETS`(규칙 74개)·`NORMAL_CONTROLS`(컨트롤 10그룹)로 매핑 ② 숨김 규칙 — 담당 메뉴가 모두 숨겨지면 카드·버튼 숨김(공유 대상은 하나라도 켜지면 표시), 탭·서브탭·칩은 그룹의 담당 메뉴가 모두 숨겨지면 버튼 자체를 숨김, **활성 탭/서브탭/칩이 숨겨지면 남아 있는 첫 번째 보이는 버튼으로 안전 이동**(하단 탭이 줄면 남은 수만큼 균등 배치) · KPGA 공인 필터가 숨겨진 채 선택돼 있으면 `전체`로 복귀 ③ **일반 화면 상단 `⚙️ 내 메뉴` 버튼**(#normalMenuCustomizeBtn, a11y-bar 바로 아래 에메랄드/골드/크림 바) → 같은 `#easyMenuCustomModal` 열고 저장/되돌리기 즉시 쉬운 화면·일반 화면 양쪽 반영 · 일반 화면에서 저장하면 일반 화면 유지(쉬운 홈으로 안 튐) ④ 홈 카드 3개 토글 확장 — 날씨=`indexCard`, 최신 소식=`homeNoticeNews`·뉴스 빠른 메뉴, 내 기록=`logList`·`logCountRow`·`grpHistoryCard` ⑤ 숨김은 표시 여부(`.hidden`)만 제어 — `pg_custom_menu_v1` 공유, 점수·기록·지역·여권 `localStorage` 절대 삭제/변경 없음 · v1.0.5 기능 100% 유지 |

| 스윙 분석 검증(v18.8) | jsdom 신규 415 PASS(등급 컷·촬영 각도·자동 순간 추출·5대 지표·코칭 분기·레이어 토글·컷 확대·결과 카드 저장/공유·TTS 청크 큐·사진 1컷 폴백·기록 10건/비교/지우기) + 기존 회귀 10종 5,021 PASS(사전 존재 `docs/news.json` 기사 80건 카운트만 85건 자동 갱신으로 2건 실패 — 앱 코드 무관). headless Chrome 390×844 실화면 스크린샷 13장, 페이지 JS 오류 0건 |
| GitHub Actions | `.github/workflows/android-build.yml` — `workflow_dispatch`·`main` push 트리거, Node 20 + Java 17(Temurin) + Android SDK 34, `npm install` → `npx cap add android` → 권한 패치 → `npx cap sync android` → `./gradlew assembleDebug` → APK 아티팩트(`parkgolf-all-in-one-debug-apk`, 30일 보관) |

### 검증 결과 (이 패키지 만들 때 자동 점검)
- `scripts/verify-package.py` 실행 결과 **74건 통과 / 0건 실패**
- `www/index.html` 내 `prompt:` 잔존 **0건**, `피클` 문구 잔존 **0건**
- `document.getElementById()` 로 찾는 모든 ID가 HTML에 존재 (동적 생성되는 `grpCopyArea` 1개만 예외, 원본과 동일) · HTML 중복 `id` 없음
- 인라인 `<script>` 2개 + `sw.js` 를 Node 20 `node --check` 로 문법 검사 통과 (미이스케이프 문자열·중복 선언 없음)
- `manifest.json`·`capacitor.config.json`·`package.json` JSON 파싱 정상, `android-build.yml` YAML 파싱 정상
- 아이콘 1024×1024 / 512×512 / 192×192 / 512×512(maskable) 해상도 확인
- **실제 동작 확인(Node 20.20.2, 이 작업 환경 샌드박스):** `npm install` → `npx cap add android` (Capacitor CLI 6.2.4 — Android 플랫폼 생성, `@capacitor/geolocation@6.1.1` 플러그인 인식) → `python3 scripts/patch-android-manifest.py` (위치 2종·GPS feature 추가, 재실행 시 변경 없음 확인) → `npx cap sync android` (www 자산 복사 확인) → `npm run assets` (110개 리소스 생성) 모두 **성공**
- ⚠️ 이 작업 환경에는 Java(JDK)·Android SDK 가 없어 **`./gradlew assembleDebug` 와 실제 APK 빌드는 실행하지 못했습니다.** GitHub Actions(①) 또는 Android Studio(②)에서 처음 실행할 때 결과를 확인해 주세요.

---

## ⑤ 자주 겪는 문제 & 해결

| 증상 | 해결 |
|---|---|
| Actions 탭에 **Android Debug APK Build** 가 안 보임 | `.github/workflows/android-build.yml` 이 저장소에 없는 경우입니다. GitHub 웹 업로드는 숨김 폴더 `.github` 를 빼먹기 쉬워요 → GitHub Desktop으로 push 하거나, 웹에서 **Add file → Create new file** 로 경로 `.github/workflows/android-build.yml` 을 직접 만드세요. |
| Actions가 **빨간 X** (Step 5 npm install) | 저장소에 `package.json` 이 루트에 있는지 확인. zip을 풀었을 때 `parkgolf-android-capacitor/` 폴더째 올려서 그 안에 `package.json` 이 있는 구조가 아닌지 확인하세요. |
| Step 7 에서 `cap add android` 실패 | 이미 `android/` 폴더가 커밋되어 있는 경우입니다. `.gitignore` 에 `android/` 를 넣어 두었으니 로컬에서 만든 `android/` 폴더는 push 되지 않습니다. 혹시 이미 올라갔다면 저장소에서 `android/` 폴더를 삭제하고 다시 실행하세요. |
| Step 9 Gradle 빌드 실패: `Unsupported class file major version` | JDK 버전 문제입니다. 워크플로가 Java 17(Temurin)을 쓰는지 확인하세요. |
| Step 9: `SDK location not found` / `platforms;android-34` | Step 4 의 sdkmanager 명령이 실행됐는지 로그 확인. GitHub 호스팅 러너는 Android SDK 가 기본 설치되어 있습니다. |
| 앱에서 「내 주변 구장」 눌러도 위치 창이 안 뜸 | 앱 설정 → 권한 → 위치가 허용인지 확인. `AndroidManifest.xml` 에 위치 권한 2개가 있는지 확인(`python3 scripts/patch-android-manifest.py`). 실내에서는 `timeout: 8000` 때문에 실패할 수 있으니 밖에서 다시 시도. |
| 링크(지도·날씨·검색)를 눌러도 이동 안 함 | Capacitor WebView는 `target="_blank"` 또는 허용 목록 외 URL을 **기본 브라우저로** 엽니다. 폰에 브라우저(Chrome/삼성 인터넷)가 설치되어 있는지 확인하세요. |
| 앱 아이콘이 기본 Capacitor 아이콘 그대로 | `npm run assets`(또는 `npx @capacitor/assets generate --android …`) 실행 후 `npx cap sync android` → 다시 빌드. 또는 Android Studio Image Asset Studio 사용. |
| 서명 `.aab` 업로드 시 "이 패키지는 이미 다른 키로 서명됨" | 키스토어를 잘못 만들었거나 다른 키로 서명한 경우입니다. Play Console의 「App Signing」 설정과 사용한 키를 확인하세요. 한 번 등록한 업로드 키는 잃어버리지 마세요. |
| 비공개 테스트 없이 프로덕션 출시가 막힘 | 신규 개인 개발자 계정은 12명 테스터·14일 비공개 테스트 요건이 있습니다(Console 안내 문구 확인). 요건을 채운 뒤 프로덕션 출시 신청하면 됩니다. |

---

## 참고 링크
- Capacitor 문서: https://capacitorjs.com/docs
- @capacitor/geolocation: https://capacitorjs.com/docs/apis/geolocation
- @capacitor/assets: https://www.npmjs.com/package/@capacitor/assets
- Google Play Console: https://play.google.com/console
- Play 개인정보처리방침 가이드: https://support.google.com/googleplay/android-developer/answer/9859350
- 기상청 날씨누리: https://www.weather.go.kr/w/index.do
