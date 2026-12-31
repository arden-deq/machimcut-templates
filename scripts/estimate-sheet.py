#!/usr/bin/env python3
"""Generate the blank two-tab quote form used in the public download."""

import os
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ORIGIN = "https://machimcut.jdnam.chatgpt.site"
DEST = ROOT / "web/public/examples/estimate.xlsx"
ENTRY, PRINT = "견적 입력", "고객용 견적서"
TYPES = ["입주청소", "이사청소", "거주청소", "정기청소", "청소"]
METHODS = ["총액 입력", "평당 계산"]
BASIS = ["공급면적", "전용면적"]
START, END = 15, 34
MAX_WON = 99999999
INK, MUTED, GREEN = "#112723", "#455E55", "#006449"
WASH, INPUT, PINE, RULE = "#F0F6F3", "#E4F5EE", "#004732", "#C8DCD3"


def style(book, **options):
    return book.add_format(
        {
            "font_name": "Malgun Gothic",
            "font_size": 11,
            "font_color": INK,
            "valign": "vcenter",
            **options,
        }
    )


def setup(sheet, widths, last_row):
    sheet.hide_gridlines(2)
    sheet.set_paper(9)
    sheet.set_portrait()
    sheet.center_horizontally()
    sheet.set_margins(0.32, 0.32, 0.36, 0.32)
    sheet.fit_to_pages(1, 1)
    sheet.print_area(f"A1:D{last_row}")
    sheet.set_zoom(90)
    sheet.set_tab_color(GREEN)
    sheet.set_default_row(23)
    for i, width in enumerate(widths):
        sheet.set_column(i, i, width)


def bounded_number(address, limit=MAX_WON):
    return f"AND(ISNUMBER({address}),{address}=INT({address}),{address}>=1,{address}<={limit})"


def valid_text(address, limit):
    # Avoid hidden newlines in the printed cells. Input validation can be bypassed by pasting.
    return f"OR(ISBLANK({address}),AND(ISTEXT({address}),LEN(TRIM({address}))>0,LEN({address})<={limit},CLEAN({address})={address}))"


def one_of(address, choices):
    return "OR(" + ",".join(f'{address}="{c}"' for c in choices) + ")"


def check(sheet, cell, condition, message):
    sheet.write_formula(
        cell, f'=IFERROR(IF({condition},"","{message}"),"{message}")', None, ""
    )


def rules(sheet, status_format):
    """Hidden columns are calculations only. Refuse to populate a quote when any row is invalid."""
    sheet.set_column("E:G", 19, None, {"hidden": True})
    check(sheet, "F4", valid_text("B4", 32), "업체명 확인")
    check(sheet, "F5", one_of("D4", TYPES), "청소 종류 확인")
    check(
        sheet,
        "F6",
        "OR(ISBLANK(B5),AND(ISNUMBER(B5),B5=INT(B5),B5>=DATE(2000,1,1),B5<=DATE(9999,12,31)))",
        "예정일 확인",
    )
    check(sheet, "F7", one_of("D5", METHODS), "계산 방법 확인")
    check(sheet, "F8", one_of("B6", BASIS), "면적 기준 확인")
    check(
        sheet,
        "F9",
        'OR(AND(D5="총액 입력",ISBLANK(D6)),AND(ISNUMBER(D6),D6>=0.01,D6<=9999.99,ROUND(D6,2)=D6))',
        "평수 확인",
    )
    check(sheet, "F10", f'OR(D5="평당 계산",{bounded_number("B7")})', "기본 요금 확인")
    check(sheet, "F11", f'OR(D5="총액 입력",{bounded_number("D7")})', "평당 단가 확인")
    check(
        sheet,
        "F12",
        f'OR(D5="총액 입력",ISBLANK(B8),{bounded_number("B8")})',
        "최소 요금 확인",
    )
    check(sheet, "F13", valid_text("B10", 75), "포함 항목 확인")
    check(sheet, "F14", valid_text("B11", 56), "제외 항목 확인")
    # Match the browser: round the integer product of hundredths of a pyeong and won.
    sheet.write_formula("E4", "=IFERROR(INT((ROUND(D6*100,0)*D7+50)/100),0)", None, 0)
    sheet.write_formula("E5", '=IFERROR(IF(D5="총액 입력",B7,MAX(E4,B8)),0)', None, 0)
    check(sheet, "F15", bounded_number("E5"), "총액 범위 확인")
    first_error = '""'
    for i in reversed(range(4, 16)):
        first_error = f'IF(F{i}<>"",F{i},{first_error})'
    sheet.write_formula("E6", "=" + first_error, None, "기본 요금 확인")
    for r in range(START, END + 1):
        sheet.write_formula(
            f"E{r}",
            f'=IFERROR(LOWER(SUBSTITUTE(SUBSTITUTE(TRIM(B{r})," ",""),"　","")),"")',
            None,
            "",
        )
        sheet.write_formula(
            f"G{r}", f'=IF(ISNUMBER(C{r}),COUNT(C${START}:C{r}),"")', None, ""
        )
        # Equality inside SUMPRODUCT treats * and ? as literals.
        sheet.write_formula(
            f"D{r}",
            f'=IFERROR(IF(COUNTA(B{r}:C{r})=0,"",IF(OR(NOT({valid_text(f"B{r}", 40)}),E{r}=""),"이름 확인",'
            f'IF(NOT({bounded_number(f"C{r}")}),"금액 확인",IF(SUMPRODUCT(--($E${START}:$E${END}=E{r}))>1,"이름 중복","입력 완료")))),"값 확인")',
            status_format,
            "",
        )


def entry(book, sheet, origin):
    setup(sheet, [18, 42, 18, 21], 37)
    sheet.freeze_panes(3, 0)
    sheet.set_selection("B4")
    status_format = style(
        book,
        align="center",
        font_color=GREEN,
        font_size=10,
        bottom=1,
        bottom_color=RULE,
    )
    title = style(book, bold=True, font_size=21, font_color=PINE, indent=1)
    small = style(book, font_size=10, font_color=MUTED, indent=1, shrink=True)
    bar = style(book, bold=True, font_color="white", bg_color=PINE, indent=1)
    head = style(book, bold=True, bg_color=WASH, align="center")
    paper = style(
        book,
        font_size=10,
        font_color=MUTED,
        align="center",
        bottom=1,
        bottom_color=RULE,
    )
    red = style(book, bold=True, font_color="#863215", bg_color="#FFF1EA")
    muted = style(book, bg_color="#F4F4F2", font_color="#5C645F")
    link = style(
        book, font_size=10, bold=True, font_color=GREEN, underline=True, indent=1
    )

    def cell(**overrides):
        return style(
            book,
            bg_color=INPUT,
            bottom=1,
            bottom_color="white",
            font_color=PINE,
            indent=1,
            **overrides,
        )

    text = cell(num_format="@", shrink=True)
    # Leave pasted decimals visible. Only display grouping on valid integer input.
    number = cell(num_format="General", align="right")
    date = cell(num_format='yyyy"-"mm"-"dd', align="left")
    dropdown = cell(bold=True)
    status = style(
        book, bold=True, align="center", font_color=GREEN, bg_color=WASH, shrink=True
    )

    def choose(address, choices):
        sheet.write_string(address, choices[0], dropdown)
        sheet.data_validation(
            address,
            {
                "validate": "list",
                "source": choices,
                "error_title": "목록에서 선택",
                "error_message": "화살표를 눌러 목록에서 골라 주세요.",
            },
        )

    def limit(address, kind, lo, hi, label):
        sheet.data_validation(
            address,
            {
                "validate": kind,
                "criteria": "between",
                "minimum": lo,
                "maximum": hi,
                "error_title": "입력 확인",
                "error_message": label,
                "ignore_blank": True,
            },
        )

    for row, h in {
        1: 37,
        2: 24,
        3: 25,
        8: 26,
        9: 33,
        10: 30,
        11: 30,
        12: 23,
        13: 25,
        14: 24,
        35: 24,
        36: 24,
        37: 25,
    }.items():
        sheet.set_row(row - 1, h)
    sheet.merge_range("A1:C1", "청소 견적서 작성", title)
    sheet.write(
        "D1",
        "마침컷",
        style(book, bold=True, font_color=GREEN, align="right", indent=1),
    )
    sheet.merge_range(
        "A2:D2",
        "연두색 칸을 채우세요. ‘인쇄 가능’이 뜨면 두 번째 시트만 PDF로 저장해 고객에게 보내세요.",
        small,
    )
    sheet.merge_range("A3:D3", "기본 요금과 청소 범위", bar)
    for address, label in {
        "A4": "업체명",
        "C4": "청소 종류",
        "A5": "청소 예정일",
        "C5": "계산 방법",
        "A6": "면적 기준",
        "C6": "평수 (평)",
        "A7": "기본 요금 (원)",
        "C7": "평당 단가 (원)",
        "A8": "최소 요금 (원)",
        "C8": "기본 항목",
        "A9": "기본 견적 금액",
        "C9": "고객용 견적서",
        "A10": "포함 항목",
        "A11": "제외 항목",
    }.items():
        sheet.write(address, label, head)
    sheet.write_blank("B4", None, text)
    sheet.write_blank("B5", None, date)
    choose("D4", TYPES)
    choose("D5", METHODS)
    choose("B6", BASIS)
    sheet.write_blank("D6", None, number)
    for pos in ("B7", "D7", "B8"):
        sheet.write_blank(pos, None, number)
        limit(
            pos, "integer", 1, MAX_WON, "1원부터 99,999,999원까지 원 단위로 입력하세요."
        )
    limit("B4", "length", 1, 32, "업체명을 32자 이내로 적으세요.")
    limit(
        "B5",
        "date",
        datetime(2000, 1, 1),
        datetime(9999, 12, 31),
        "날짜를 입력하거나 비워 두세요.",
    )
    limit(
        "D6",
        "decimal",
        0.01,
        9999.99,
        "소수점 둘째 자리까지 0.01~9999.99평으로 입력하세요.",
    )
    for row, size in [(10, 75), (11, 56)]:
        sheet.merge_range(f"B{row}:D{row}", "", text)
        limit(f"B{row}", "length", 1, size, f"{size}자 이내로 적으세요.")
    for pos, mode in [("B7", "평당 계산"), ("B8", "총액 입력"), ("D7", "총액 입력")]:
        sheet.conditional_format(
            pos, {"type": "formula", "criteria": f'=$D$5="{mode}"', "format": muted}
        )
    for zone, first in [
        ("B7:B8", "B7"),
        ("D7", "D7"),
        (f"C{START}:C{END}", f"C{START}"),
    ]:
        sheet.conditional_format(
            zone,
            {
                "type": "formula",
                "criteria": f"=AND(ISNUMBER({first}),{first}=INT({first}))",
                "format": book.add_format({"num_format": "#,##0"}),
            },
        )
    rules(sheet, status_format)
    sheet.write_formula(
        "D8",
        '=IF(COUNTA(B4:B5,B7:B8,D6:D7,B10:B11,B15:C34)=0,"요금 입력 전",IF(E6="","입력 완료",E6))',
        status,
        "요금 입력 전",
    )
    sheet.write_formula(
        "B9",
        '=IF(E6="",E5,"")',
        style(
            book,
            bold=True,
            font_color=GREEN,
            font_size=16,
            align="right",
            indent=1,
            num_format='#,##0"원"',
        ),
        "",
    )
    sheet.write_formula(
        "D9",
        f'=IF(D8="요금 입력 전","작성 중",IF(E6<>"","기본 항목 확인",IF(COUNTA(B{START}:C{END})=2*COUNTIF(D{START}:D{END},"입력 완료"),"인쇄 가능","선택 작업 확인")))',
        status,
        "작성 중",
    )
    for area, rule in [
        ("D8", '=AND(D8<>"입력 완료",D8<>"요금 입력 전")'),
        ("D9", '=AND(D9<>"인쇄 가능",D9<>"작성 중")'),
        (f"D{START}:D{END}", f'=AND(D{START}<>"",D{START}<>"입력 완료")'),
    ]:
        sheet.conditional_format(
            area, {"type": "formula", "criteria": rule, "format": red}
        )
    sheet.merge_range(
        "A12:D12",
        "총액은 기본 요금만 입력하세요. 평당 계산은 평수와 평당 단가를 넣고 필요하면 최소 요금까지 적으세요.",
        small,
    )
    sheet.merge_range("A13:D13", "선택 작업   ·   기본 금액에 합산되지 않습니다", bar)
    for col, title in enumerate(("번호", "작업 이름", "금액 (원)", "입력 확인")):
        sheet.write(13, col, title, head)
    for r in range(START, END + 1):
        sheet.write_number("A" + str(r), r - START + 1, paper)
        sheet.write_blank("B" + str(r), None, text)
        sheet.write_blank("C" + str(r), None, number)
    limit(f"B{START}:B{END}", "length", 1, 40, "작업 이름은 40자 이내로 적으세요.")
    limit(
        f"C{START}:C{END}",
        "integer",
        1,
        MAX_WON,
        "1원부터 99,999,999원까지 원 단위로 입력하세요.",
    )
    sheet.merge_range(
        "A35:D35",
        "청소 예정일은 협의 중이면 비워 두세요. 이 파일에는 고객의 연락처와 주소를 적지 마세요.",
        small,
    )
    sheet.merge_range(
        "A36:D36",
        "웹 견적서에 작업을 옮기려면 B열과 C열의 작업만 복사한 뒤 ‘추가 작업과 요금’에서 ‘단가표 붙여넣기’를 누르세요.",
        small,
    )
    for group, cell, route, label in [
        ("A37:B37", "A37", "/estimate?from=guide", "웹에서 견적서 만들기"),
        ("C37:D37", "C37", "/team?from=guide", "업체용 양식 보기"),
    ]:
        sheet.merge_range(group, "", link)
        sheet.write_url(cell, origin + route, link, label)


def customer(book, sheet):
    setup(sheet, [9, 62, 7, 22], 34)
    sheet.set_tab_color(PINE)
    label = style(book, bold=True, font_color=MUTED, indent=1, shrink=True)
    heading = style(book, bold=True, font_size=23, font_color=INK, indent=1)
    title = style(
        book, bold=True, font_size=14, font_color=GREEN, indent=1, shrink=True
    )
    tag = style(book, font_size=10, font_color=MUTED, align="right", indent=1)
    field = style(book, bottom=1, bottom_color=RULE, shrink=True, indent=1)
    note = style(book, font_size=10, font_color=MUTED, indent=1, shrink=True)
    marker = style(book, align="center", font_color=MUTED, font_size=10)
    work = style(book, font_size=11, shrink=True)
    price = style(
        book, font_size=11, align="right", bold=True, num_format='#,##0"원"', indent=1
    )
    section = style(book, font_color=GREEN, bold=True, font_size=13, indent=1)
    large = style(
        book,
        bold=True,
        font_color=GREEN,
        font_size=22,
        bg_color=WASH,
        align="right",
        indent=1,
        shrink=True,
        num_format='#,##0"원"',
    )
    total = style(book, bold=True, font_size=14, bg_color=WASH, indent=1)
    for row, h in {
        1: 31,
        2: 46,
        3: 5,
        4: 50,
        5: 26,
        6: 32,
        7: 32,
        8: 32,
        9: 34,
        10: 23,
        31: 28,
        32: 22,
        33: 22,
        34: 18,
    }.items():
        sheet.set_row(row - 1, h)

    # Only explicit, validated fields are passed through. Do not print from a partially filled form.
    def output(address, expression, fmt, fallback=""):
        if ":" in address:
            sheet.merge_range(address, "", fmt)
        expression = expression.replace("@", f"'{ENTRY}'!")
        formula = f'=IFERROR(IF(\'{ENTRY}\'!$D$9="인쇄 가능",{expression},"{fallback}"),"{fallback}")'
        sheet.write_formula(address.split(":")[0], formula, fmt, fallback)

    output(
        "A1:C1",
        'IF(ISBLANK(@B4),"청소 비용 안내",@B4)',
        title,
        "견적 입력 시트를 확인해 주세요",
    )
    sheet.write("D1", "마침컷", tag)
    output("A2:D2", '@D4&" 견적서"', heading, "작성 중인 견적서")
    sheet.merge_range("A3:D3", "", style(book, bg_color=GREEN))
    sheet.merge_range("A4:B4", "기본 견적 금액", total)
    output("C4:D4", "@B9", large)
    output(
        "A5:D5",
        'IF(@D5="총액 입력","",@D6&"평 × "&TEXT(@D7,"#,##0")&"원 = "&TEXT(@E4,"#,##0")&"원"&IF(@E4<@B8,"   ·   최소 요금 적용",""))',
        note,
    )
    output(
        "A6:B6",
        '"청소 예정일    "&IF(ISBLANK(@B5),"일정 협의",TEXT(@B5,"yyyy.mm.dd"))',
        field,
    )
    output("C6:D6", 'IF(ISBLANK(@D6),"",@B6&" "&@D6&"평")', field)
    for r, heading_text, src in [(7, "포함", "B10"), (8, "제외", "B11")]:
        sheet.write("A" + str(r), heading_text, label)
        output(
            f"B{r}:D{r}", "IF(ISBLANK(@" + src + '),"별도 협의",@' + src + ")", field
        )
    output("A9:B9", 'IF(COUNT(@C15:C34)>0,"선택 작업","")', section)
    output("C9:D9", 'IF(COUNT(@C15:C34)>0,"기본 견적과 별도","")', tag)
    h = style(
        book, bg_color=WASH, font_color=PINE, align="center", bold=True, font_size=10
    )
    for a, t in [("A10", "번호"), ("B10:C10", "작업 이름"), ("D10", "금액")]:
        output(a, f'IF(COUNT(@C15:C34)>0,"{t}","")', h)
    for r in range(START, END + 1):
        target = 11 + r - START
        pos = r - START + 1
        lookup = f"MATCH({pos},@G${START}:G${END},0)"
        output(f"A{target}", f'IF(COUNT(@C${START}:C${END})>={pos},{pos},"")', marker)
        output(f"B{target}:C{target}", f"INDEX(@B${START}:B${END},{lookup})", work)
        output(f"D{target}", f"INDEX(@C${START}:C${END},{lookup})", price)
    sheet.conditional_format(
        "A11:D30",
        {
            "type": "formula",
            "criteria": "=ISNUMBER($D11)",
            "format": style(book, bottom=1, bottom_color=RULE),
        },
    )
    sheet.merge_range(
        "A31:D31",
        "예약 전 확인해 주세요",
        style(book, bold=True, top=2, top_color=GREEN, indent=1, font_color=GREEN),
    )
    sheet.merge_range(
        "A32:D32",
        "청소 일정과 포함·제외 항목을 함께 확인한 뒤 예약을 확정합니다.",
        note,
    )
    sheet.merge_range(
        "A33:D33",
        "선택 작업은 기본 금액에 더하지 않았습니다. 추가 비용이 드는 작업은 시작 전에 따로 여쭙겠습니다.",
        note,
    )
    sheet.merge_range("A34:D34", "", style(book, bottom=1, bottom_color=RULE))


def build():
    origin = os.environ.get("MACHIM_ORIGIN", DEFAULT_ORIGIN).rstrip("/")
    u = urlsplit(origin)
    if (
        u.scheme != "https"
        or not u.hostname
        or u.username
        or u.password
        or u.path
        or u.query
        or u.fragment
    ):
        raise ValueError("Use a public HTTPS origin for worksheet links")
    DEST.parent.mkdir(exist_ok=True, parents=True)
    with xlsxwriter.Workbook(
        DEST, {"strings_to_urls": False, "strings_to_formulas": False}
    ) as book:
        book.set_properties(
            {
                "title": "청소 견적서",
                "author": "마침컷",
                "comments": "기본 금액과 선택 작업을 구분해 고객용 견적서를 작성합니다.",
                "created": datetime(2027, 1, 1),
            }
        )
        entry(book, book.add_worksheet(ENTRY), origin)
        customer(book, book.add_worksheet(PRINT))


if __name__ == "__main__":
    build()
