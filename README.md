# 입주청소 견적서와 검수표, 추가 작업 단가표

입주·이사청소를 하는 분을 위한 빈 서식 세 가지입니다. 기본 요금과 선택 작업을 나눠 견적을 내고, 작업 전후에 같은 곳을 찍었는지 표시하세요. 아래 파일은 가입 없이 무료로 받을 수 있습니다.

**[현장도구 한 번에 받기 · ZIP](https://github.com/arden-deq/machimcut-templates/releases/download/v1.1.0/machimcut-field-kit.zip)**　·　[휴대폰 화면으로 따라 하는 사용법 · PDF 6쪽](https://github.com/arden-deq/machimcut-templates/releases/download/v1.1.0/field-manual.pdf)

압축을 풀고 ‘00-시작하기’를 읽어 보세요. 엑셀과 PDF 빈 서식 세 가지, 사용설명서, 35초 영상, 견적서와 전후 사진 예시가 들어 있습니다. 예시 사진은 AI로 만들었고, 금액은 계산 방법을 보여주기 위한 가상 단가입니다.

| 파일 | 사용 방법 |
| --- | --- |
| [청소 견적서 엑셀](web/public/examples/estimate.xlsx?raw=1) | 총액을 적거나 평당 단가로 계산합니다. 입력용과 고객용 시트가 구분돼 있습니다. |
| [입주청소 검수 체크리스트 PDF](web/public/examples/checklist.pdf?raw=1) | A4 한 장입니다. 종이에 출력하거나 양식을 지원하는 PDF 앱에서 체크하세요. |
| [추가 작업 단가표 엑셀](web/public/examples/rates.xlsx?raw=1) | 최대 20개 작업의 이름과 단가를 정리합니다. 빈칸과 중복된 이름을 확인합니다. |

## 엑셀로 견적서 만들기

1. **견적 입력** 시트의 연두색 칸에 적으세요. 계산 방법은 **총액 입력**과 **평당 계산** 중에서 고릅니다. 총액은 기본 요금만 적으면 됩니다. 평당 계산은 면적 기준과 평수, 평당 단가를 확인하고 필요한 경우 최소 요금을 적으세요.
2. 고객과 협의한 포함·제외 항목을 구분하세요. B15~B34에는 선택할 수 있는 작업 이름을, C15~C34에는 각 작업의 금액을 적습니다. 기본 견적 금액에는 선택 작업이 합산되지 않습니다. 최대 20개를 넣을 수 있습니다.
3. **인쇄 가능**이 뜨면 **고객용 견적서** 시트만 골라 PDF로 저장하세요. 인쇄 미리보기에서 금액, 날짜와 줄바꿈을 확인하고, 고객에게는 PDF만 전달하세요. 회색 칸은 현재 계산에 사용하지 않습니다. 양식은 매크로 없이 동작합니다.
4. **선택 작업 확인**이 보이면 이름이 겹치거나 이름과 금액 한쪽이 비어 있는지 확인하세요. 잘못된 값을 붙여 넣으면 고객용 금액을 비웁니다. 앱에 따라 수식 자동 계산을 켜야 할 수 있습니다.

휴대폰에서는 [청소 견적서 만들기](https://machimcut.jdnam.chatgpt.site/estimate?from=github)에서 바로 JPG도 만들 수 있습니다. **추가 작업과 요금 → 단가표 붙여넣기**에 엑셀의 작업 이름과 금액 두 열을 복사하세요. 기본 요금과 청소 범위는 한 번 더 확인해 주세요.

## 검수표 사용법

1. 주방, 욕실, 창틀 등 12개 구역 중 이번 계약에 해당하는 곳만 고르세요. 현장은 주소 대신 팀 안에서 알아볼 수 있는 별칭으로 표시하세요.
2. 청소 전에 구역별로 사진을 찍고, 청소 후에도 같은 위치에서 같은 순서로 찍으세요. 기존 하자나 추가 확인이 필요한 부분은 종이 아래쪽에 적으세요.
3. 사진 두 장이 제대로 짝지어졌는지 확인하고, 다른 집 사진과 얼굴·문패·도어록 번호가 보이는 사진은 골라내세요.

[구역을 골라 전후 사진 만들기](https://machimcut.jdnam.chatgpt.site/photo-guide?from=github#checklist)

[![주방부터 세탁실까지 12개 구역의 사진과 검수 여부를 기록하는 A4 한 장 미리보기](preview.png)](web/public/examples/checklist.pdf?raw=1)

## 단가표 사용법

엑셀에서 B열에는 작업 이름을, C열에는 원 단위 금액을 입력하세요. 구역과 작업 단위를 이름에 함께 적으면 같은 작업을 구별하기 쉽습니다. D열에는 팀 내부용 메모만 적습니다. 중복된 이름이나 잘못된 금액을 고친 뒤 E열의 표시를 확인하세요.

이번 현장에서 안내할 B열과 C열의 행만 복사한 뒤 [추가 요금 안내 문구 만들기](https://machimcut.jdnam.chatgpt.site/extra-fee?from=github#rates)에서 **단가표 붙여넣기**를 누르세요. 기본 요금과 선택 작업을 나눠서 안내하고, 고객의 답장을 받은 뒤 실제로 진행한 작업만 합산하세요.

단가표에는 정해진 표준 요금이 없습니다. 예시 금액은 실제 작업 조건에 맞게 바꿔 주세요. 엑셀 단가표와 검수표는 무료이며, 마침컷에서 별도로 안내하는 로고·단가표 맞춤 제작은 선택 사항입니다.

## 직접 서식을 만들 때

빈 파일을 사용한다면 개발 도구를 설치할 필요가 없습니다. 서식을 직접 생성하려면 아래 작업 중 필요한 것만 실행하세요.

### PDF

Node.js 24 이상을 기준으로 작성했습니다. Chromium은 컴퓨터에서 웹 페이지를 A4 크기로 인쇄하는 데 사용합니다.

```sh
npm ci --ignore-scripts
npx playwright install chromium
npm run checklist
```

[areas.json](web/src/domain/areas.json)의 12개 구역 이름과 안내 문구를 바꿀 수 있습니다. 출력 뒤 페이지가 한 장인지, 글자와 체크칸이 겹치지 않는지 확인하세요. 글꼴은 [Pretendard](https://github.com/orioncactus/pretendard)를 사용합니다. 원본 서체의 [SIL Open Font License](web/public/fonts/pretendard-LICENSE.txt)를 함께 제공합니다.

### 엑셀

Python 3.12와 XlsxWriter를 사용합니다. 매크로나 외부 데이터 연결이 없습니다.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/price-sheet.py
python3 scripts/estimate-sheet.py
```

생성 위치는 `web/public/examples`입니다. 생성 명령은 같은 이름의 파일을 새로 만듭니다. 작성한 파일은 별도 폴더에 보관하세요. 고객이나 거래처 정보가 들어간 파일은 이 저장소에 올리지 마세요.
