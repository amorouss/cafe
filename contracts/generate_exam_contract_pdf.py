#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Persian freelance contract PDF for an online exam/test panel."""

from pathlib import Path

from arabic_reshaper import reshape
from bidi.algorithm import get_display
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONT_REG = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
pdfmetrics.registerFont(TTFont("Naskh", FONT_REG))
pdfmetrics.registerFont(TTFont("NaskhBold", FONT_BOLD))

PAGE_W, PAGE_H = A4
MARGIN_R = 2.0 * cm
MARGIN_L = 2.0 * cm
MARGIN_T = 1.9 * cm
MARGIN_B = 2.0 * cm
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R

ACCENT = HexColor("#1F4B5A")
ACCENT_SOFT = HexColor("#E8F1F3")
LINE = HexColor("#C9D5D9")
TEXT = HexColor("#1A1A1A")
MUTED = HexColor("#5A6A70")


def clean(text: str) -> str:
    for a, b in {"—": "-", "–": "-", "«": '"', "»": '"', "…": "...", "٪": "%"}.items():
        text = text.replace(a, b)
    return text


def rtl(text: str) -> str:
    text = clean(text)
    if not text or not text.strip():
        return text
    return get_display(reshape(text))


def draw_header(c: canvas.Canvas, page_num: int, total: int):
    c.setFillColor(ACCENT)
    c.rect(0, PAGE_H - 1.15 * cm, PAGE_W, 1.15 * cm, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("NaskhBold", 9.5)
    c.drawRightString(
        PAGE_W - MARGIN_R,
        PAGE_H - 0.75 * cm,
        rtl("قرارداد طراحی و پیاده سازی پنل تست آنلاین"),
    )
    c.setFont("Naskh", 8)
    c.drawString(MARGIN_L, PAGE_H - 0.75 * cm, f"{page_num}/{total} ")
    c.drawString(
        MARGIN_L + c.stringWidth(f"{page_num}/{total} ", "Naskh", 8),
        PAGE_H - 0.75 * cm,
        rtl("صفحه"),
    )


def draw_footer(c: canvas.Canvas):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    y = 1.2 * cm
    c.line(MARGIN_L, y + 0.45 * cm, PAGE_W - MARGIN_R, y + 0.45 * cm)
    c.setFillColor(MUTED)
    c.setFont("Naskh", 7.5)
    c.drawCentredString(
        PAGE_W / 2,
        y,
        rtl("نسخه فریلنسری - پس از تکمیل مشخصات طرفین و مبلغ، معتبر برای امضا"),
    )


class DocWriter:
    def __init__(self, path: str, total_pages: int = 4):
        self.c = canvas.Canvas(path, pagesize=A4)
        self.y = PAGE_H - MARGIN_T - 0.35 * cm
        self.page_num = 1
        self.total_pages_hint = total_pages

    def new_page(self):
        draw_footer(self.c)
        draw_header(self.c, self.page_num, self.total_pages_hint)
        self.c.showPage()
        self.page_num += 1
        self.y = PAGE_H - MARGIN_T - 0.35 * cm

    def ensure_space(self, needed: float):
        if self.y - needed < MARGIN_B + 0.8 * cm:
            self.new_page()

    def heading(self, text: str, size: float = 12.5):
        self.ensure_space(1.15 * cm)
        self.y -= 0.3 * cm
        self.c.setFillColor(ACCENT_SOFT)
        self.c.roundRect(MARGIN_L, self.y - 0.32 * cm, CONTENT_W, 0.82 * cm, 3, fill=1, stroke=0)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", size)
        self.c.drawRightString(PAGE_W - MARGIN_R - 3 * mm, self.y, rtl(text))
        self.y -= 0.72 * cm

    def subheading(self, text: str):
        self.ensure_space(0.65 * cm)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", 10)
        self.c.drawRightString(PAGE_W - MARGIN_R, self.y, rtl(text))
        self.y -= 0.5 * cm

    def _wrap(self, text: str, font: str, size: float, max_w: float):
        text = clean(text)
        words = text.split(" ")
        lines, cur = [], ""
        for w in words:
            trial = f"{cur} {w}".strip() if cur else w
            if self.c.stringWidth(rtl(trial), font, size) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines or [""]

    def para(self, text: str, size: float = 9.3, leading: float = 14.5, indent: float = 0):
        self.c.setFillColor(TEXT)
        self.c.setFont("Naskh", size)
        for line in self._wrap(text, "Naskh", size, CONTENT_W - indent):
            self.ensure_space(leading)
            self.c.drawRightString(PAGE_W - MARGIN_R - indent, self.y, rtl(line))
            self.y -= leading

    def bullet(self, text: str, size: float = 9.0, leading: float = 14.0):
        self.c.setFillColor(TEXT)
        self.c.setFont("Naskh", size)
        lines = self._wrap(text, "Naskh", size, CONTENT_W - 0.55 * cm)
        for i, line in enumerate(lines):
            self.ensure_space(leading)
            if i == 0:
                self.c.drawRightString(PAGE_W - MARGIN_R, self.y, rtl("• " + line))
            else:
                self.c.drawRightString(PAGE_W - MARGIN_R - 0.45 * cm, self.y, rtl(line))
            self.y -= leading

    def blank(self, h: float = 0.22 * cm):
        self.y -= h

    def field_row(self, label: str, value_hint: str = "........................"):
        self.ensure_space(0.5 * cm)
        self.c.setFillColor(TEXT)
        self.c.setFont("Naskh", 9.3)
        self.c.drawRightString(PAGE_W - MARGIN_R, self.y, rtl(f"{label}: {value_hint}"))
        self.y -= 0.48 * cm

    def signature_block(self):
        self.ensure_space(4.2 * cm)
        self.blank(0.35 * cm)
        box_w = (CONTENT_W - 0.8 * cm) / 2
        box_h = 3.4 * cm
        y0 = self.y - box_h
        self.c.setStrokeColor(LINE)
        self.c.setLineWidth(1)
        self.c.setFillColor(HexColor("#FAFCFC"))
        self.c.roundRect(PAGE_W - MARGIN_R - box_w, y0, box_w, box_h, 4, fill=1, stroke=1)
        self.c.roundRect(MARGIN_L, y0, box_w, box_h, 4, fill=1, stroke=1)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", 10)
        self.c.drawCentredString(PAGE_W - MARGIN_R - box_w / 2, y0 + box_h - 0.55 * cm, rtl("امضای کارفرما"))
        self.c.drawCentredString(MARGIN_L + box_w / 2, y0 + box_h - 0.55 * cm, rtl("امضای پیمانکار"))
        self.c.setFillColor(MUTED)
        self.c.setFont("Naskh", 8.5)
        for box_x in (PAGE_W - MARGIN_R - box_w, MARGIN_L):
            cx = box_x + box_w / 2
            self.c.drawCentredString(cx, y0 + box_h - 1.15 * cm, rtl("نام و نام خانوادگی: ............"))
            self.c.drawCentredString(cx, y0 + box_h - 1.7 * cm, rtl("تاریخ: ............"))
            self.c.drawCentredString(cx, y0 + box_h - 2.25 * cm, rtl("امضا و اثر انگشت:"))
            self.c.setStrokeColor(LINE)
            self.c.line(box_x + 0.5 * cm, y0 + 0.7 * cm, box_x + box_w - 0.5 * cm, y0 + 0.7 * cm)
        self.y = y0 - 0.3 * cm

    def close_last(self):
        draw_footer(self.c)
        draw_header(self.c, self.page_num, self.total_pages_hint)
        self.c.save()
        return self.page_num


def write_all(path: str, total: int) -> int:
    w = DocWriter(path, total_pages=total)

    w.blank(0.1 * cm)
    w.c.setFillColor(ACCENT)
    w.c.setFont("NaskhBold", 15)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("بسمه تعالی"))
    w.y -= 0.65 * cm
    w.c.setFont("NaskhBold", 13)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("قرارداد طراحی و پیاده سازی"))
    w.y -= 0.5 * cm
    w.c.setFont("NaskhBold", 12)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("پنل تست و آزمون آنلاین"))
    w.y -= 0.42 * cm
    w.c.setFillColor(MUTED)
    w.c.setFont("Naskh", 9)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("نسخه فریلنسری - قابل تکمیل و امضا توسط طرفین"))
    w.y -= 0.5 * cm

    w.para(
        "این قرارداد بین طرفین زیر منعقد می گردد و پس از امضا برای طرفین لازم الاجرا است. "
        "موضوع پروژه، طراحی و پیاده سازی یک پنل تحت وب برای ثبت نام، پرداخت، برگزاری تست زمان دار، "
        "محاسبه نتیجه و ارائه خروجی است که کنار سایت وردپرسی موجود کارفرما و روی دامنه جداگانه بارگذاری می شود."
    )
    w.blank(0.12 * cm)

    w.heading("ماده 1 - طرفین قرارداد")
    w.subheading("1-1. کارفرما")
    for label in [
        "نام و نام خانوادگی / نام شرکت",
        "کد ملی / شناسه ملی",
        "شماره تماس",
        "نشانی",
        "ایمیل",
    ]:
        w.field_row(label)
    w.blank(0.08 * cm)
    w.subheading("1-2. پیمانکار (فریلنسر)")
    for label in ["نام و نام خانوادگی", "کد ملی", "شماره تماس", "نشانی", "ایمیل"]:
        w.field_row(label)
    w.para(
        'از این پس در این قرارداد، کارفرما و پیمانکار مجتمعا "طرفین" و منفردا "طرف" نامیده می شوند.'
    )

    w.heading("ماده 2 - موضوع قرارداد")
    w.para(
        "موضوع قرارداد عبارت است از طراحی رابط کاربری، پیاده سازی فرانت اند و بک اند، توسعه پنل ادمین، "
        "اتصال درگاه پرداخت، پیاده سازی جریان ثبت نام تا برگزاری تست زمان دار و محاسبه/نمایش نتیجه، "
        "استقرار پنل روی دامنه جداگانه کنار سایت وردپرسی کارفرما، تست، آموزش کوتاه مدیریت، و تحویل نهایی "
        "طبق محدوده کاری مندرج در این قرارداد."
    )

    w.heading("ماده 3 - محدوده کاری (اسکوپ دقیق)")
    w.para(
        "محدوده کاری این قرارداد دقیقا شامل موارد زیر است و هر مورد خارج از این فهرست، "
        "تنها با توافق کتبی و برآورد هزینه/زمان جداگانه اجرا می شود."
    )

    w.subheading("3-1. استقرار و ارتباط با سایت وردپرس کارفرما")
    for item in [
        "سایت اصلی کارفرما از قبل روی وردپرس فعال است و خارج از محدوده بازنویسی/طراحی مجدد این قرارداد است",
        "پنل تست به صورت سامانه مستقل (جدا از هسته وردپرس) پیاده سازی و روی دامنه یا ساب دامنه جدا بارگذاری می شود",
        "نمونه: example.com برای وردپرس و test.example.com یا exam.example.com برای پنل (دامنه نهایی را کارفرما اعلام می کند)",
        "پیوند ساده از سایت وردپرس به پنل تست (یک لینک/دکمه) در محدوده است؛ طراحی مجدد کل سایت وردپرس خارج از محدوده است",
        "هاست/سرور، دامنه جدا، SSL و DNS با کارفرما تأمین می شود؛ پیمانکار استقرار اولیه پنل را انجام می دهد",
    ]:
        w.bullet(item)

    w.subheading("3-2. صفحات و جریان سمت کاربر (جمعا حدود 14 صفحه/نما)")
    for item in [
        "1) صفحه ورود به پنل / معرفی کوتاه آزمون",
        "2) صفحه ثبت نام کاربر",
        "3) صفحه ورود کاربر",
        "4) صفحه بازیابی رمز عبور",
        "5) داشبورد کاربر: وضعیت ثبت نام، پرداخت، آزمون های در دسترس",
        "6) صفحه جزئیات آزمون: توضیحات، مدت زمان، تعداد سوال، هزینه",
        "7) صفحه پرداخت آنلاین و بازگشت از درگاه",
        "8) صفحه نتیجه پرداخت (موفق / ناموفق)",
        "9) صفحه شروع آزمون و قوانین قبل از شروع",
        "10) صفحه برگزاری تست زمان دار (نمایش سوال، گزینه، تایمر، ذخیره پاسخ)",
        "11) صفحه اتمام آزمون و در حال محاسبه",
        "12) صفحه کارنامه/خروجی نتیجه (نمره، وضعیت قبول/مردود در صورت تعریف، جزئیات خلاصه)",
        "13) صفحه تاریخچه آزمون های کاربر",
        "14) صفحات خطا/404 و حالت های خالی",
    ]:
        w.bullet(item)
    w.para("تمام صفحات بالا باید واکنش گرا برای موبایل، تبلت و دسکتاپ باشند.")

    w.subheading("3-3. امکانات برگزاری تست (منطق آزمون)")
    for item in [
        "تعریف حداقل یک نوع آزمون چندگزینه ای با بانک سوال",
        "تایمر کلی آزمون؛ اتمام خودکار هنگام صفر شدن زمان",
        "ذخیره پاسخ ها حین آزمون و جلوگیری از از دست رفتن پاسخ در رفرش معمولی صفحه",
        "محاسبه نمره در پایان بر اساس کلید پاسخ صحیح",
        "نمایش خروجی نتیجه به کاربر بلافاصله پس از اتمام (یا پس از تأیید ادمین، اگر کارفرما انتخاب کند)",
        "محدودیت تلاش: هر پرداخت/مجوز، یک نوبت شرکت در همان آزمون (قابل تنظیم ساده در ادمین)",
        "سقف اولیه بانک سوال برای راه اندازی: تا 200 سوال و تا 5 آزمون فعال",
    ]:
        w.bullet(item)

    w.subheading("3-4. پنل مدیریت (ادمین)")
    for item in [
        "ورود ادمین و داشبورد خلاصه (تعداد کاربران، پرداخت ها، آزمون های برگزارشده)",
        "CRUD آزمون ها: عنوان، توضیحات، مدت زمان، نمره قبولی، قیمت، وضعیت فعال/غیرفعال",
        "CRUD سوالات و گزینه ها و مشخص کردن پاسخ صحیح",
        "اختصاص سوالات به آزمون (انتخابی یا همه سوالات همان آزمون)",
        "مشاهده لیست کاربران و وضعیت پرداخت/شرکت در آزمون",
        "مشاهده نتایج و کارنامه ها؛ امکان خروجی ساده Excel/CSV از نتایج",
        "مدیریت تنظیمات پایه: لوگو، متن قوانین شروع آزمون، اطلاعات تماس پشتیبانی",
    ]:
        w.bullet(item)

    w.subheading("3-5. امکانات فنی، پرداخت و بک اند")
    for item in [
        "احراز هویت کاربر و ادمین (ثبت نام، ورود، بازیابی رمز، خروج)",
        "اتصال یک درگاه پرداخت آنلاین ایرانی مورد توافق (حساب و کارمزد با کارفرما)",
        "صدور مجوز شروع آزمون فقط پس از پرداخت موفق همان آزمون",
        "ثبت لاگ پرداخت و وضعیت سفارش/تراکنش در ادمین",
        "استقرار روی دامنه جدا + SSL و تحویل دسترسی ها",
        "داده نمونه برای تست: 1 آزمون، 20 سوال، 1 کاربر نمونه، 1 ادمین",
    ]:
        w.bullet(item)

    w.subheading("3-6. تقسیم کار محتوا و مفروضات")
    for item in [
        "زبان پنل: فارسی (تک زبانه)؛ ارز: ریال ایران",
        "تهیه متن سوالات، گزینه ها، کلید پاسخ، توضیحات آزمون و قوانین با کارفرماست",
        "پیمانکار صرفا داده نمونه را برای تست وارد می کند؛ بقیه سوالات و محتوای واقعی با خود کارفرماست",
        "کارفرما حداکثر ظرف 3 روز پس از امضا، دامنه جدا، دسترسی هاست/سرور، و حساب درگاه را تحویل می دهد",
        "آموزش ادمین: یک جلسه آنلاین حداکثر 60 دقیقه + راهنمای کوتاه متنی",
    ]:
        w.bullet(item)

    w.subheading("3-7. خارج از محدوده (مگر با توافق و هزینه جداگانه)")
    for item in [
        "بازطراحی یا توسعه خود سایت وردپرس کارفرما (فراتر از یک لینک به پنل)",
        "اپلیکیشن موبایل Native، تصحیح تشریحی خودکار با هوش مصنوعی، ویدیو پروکتورینگ/چهره شناسی",
        "بانک سوال پیشرفته با سطح بندی هوشمند، آزمون ساز پیچیده شرطی، و گزارش روان سنجی پیشرفته",
        "چندزبانه، چندارزی، کیف پول داخلی، اقساط، درگاه های متعدد",
        "پیامک، ایمیل مارکتینگ، باشگاه مشتریان و اتصال به نرم افزارهای ثالث پیچیده",
        "ورود کامل بانک سوال واقعی توسط پیمانکار؛ بیش از داده نمونه فقط با نرخ توافقی",
        "تولید محتوای سوالات و عکاسی/ویدیو آموزشی",
    ]:
        w.bullet(item)

    w.heading("ماده 4 - فازبندی و زمان بندی")
    w.para(
        "مدت اجرای پروژه از تاریخ دریافت پیش پرداخت و تحویل اطلاعات اولیه و دسترسی های ضروری توسط کارفرما، "
        "جمعا 14 روز تقویمی (دو هفته) در نظر گرفته می شود؛ مگر آنکه تأخیر از سوی کارفرما "
        "(تأمین محتوا، دسترسی ها، تأیید طرح و پرداخت ها) رخ دهد که به همان میزان به زمان پروژه افزوده می شود."
    )
    w.blank(0.08 * cm)
    w.subheading("فاز 1 - طراحی (روز 1 تا 3)")
    for item in [
        "جلسه شروع کار، نهایی کردن دامنه جدا و جریان ثبت نام تا نتیجه",
        "طراحی UI/UX صفحات کلیدی کاربر و ادمین (پروتوتایپ قابل تأیید)",
        "حداکثر 2 دور اصلاح طراحی در چارچوب اسکوپ",
        "تأیید کتبی/پیامی طرح قبل از شروع پیاده سازی",
    ]:
        w.bullet(item)
    w.subheading("فاز 2 - پیاده سازی (روز 4 تا 11)")
    for item in [
        "پیاده سازی صفحات کاربر، منطق آزمون زمان دار، محاسبه نتیجه و خروجی",
        "پیاده سازی پنل ادمین، بانک سوال و مدیریت آزمون",
        "اتصال درگاه پرداخت و قفل گشایی آزمون پس از پرداخت موفق",
        "استقرار روی دامنه جدا کنار سایت وردپرس و داده نمونه",
        "تحویل نسخه آزمایشی برای بازخورد کارفرما",
    ]:
        w.bullet(item)
    w.subheading("فاز 3 - تست و تحویل (روز 12 تا 14)")
    for item in [
        "تست سناریوهای ثبت نام، پرداخت، تایمر، اتمام خودکار، محاسبه نمره و کارنامه",
        "رفع ایرادات مشخص شده در محدوده قرارداد",
        "تحویل نهایی دسترسی ها و آموزش ادمین (حداکثر 60 دقیقه)",
        "صورت جلسه تحویل نهایی",
    ]:
        w.bullet(item)

    w.heading("ماده 5 - تعهدات پیمانکار")
    for item in [
        "اجرای موضوع قرارداد مطابق محدوده و زمان بندی توافق شده با کیفیت حرفه ای متعارف فریلنسری",
        "ارائه گزارش پیشرفت در پایان هر فاز",
        "حفظ محرمانگی اطلاعات کارفرما، کاربران و نتایج آزمون",
        "تحویل سورس کد، دسترسی ها و مستندات لازم پس از تسویه کامل",
        "رفع باگ های ناشی از عملکرد پروژه به مدت 30 روز پس از تحویل نهایی (طبق ماده 9)",
    ]:
        w.bullet(item)

    w.heading("ماده 6 - تعهدات کارفرما")
    for item in [
        "پرداخت به موقع اقساط طبق ماده 7",
        "تأمین دامنه جدا، هاست/سرور، SSL، DNS و حساب درگاه پرداخت حداکثر ظرف 3 روز پس از امضا",
        "تأمین محتوای واقعی آزمون ها و سوالات؛ بقیه موارد محتوایی با خود کارفرماست",
        "اعلام بازخورد و تأیید هر فاز حداکثر ظرف 48 ساعت کاری پس از تحویل آن فاز",
        "معرفی یک نفر به عنوان نماینده تصمیم گیر",
        "در صورت تأخیر در تأمین محتوا یا دسترسی ها، زمان پروژه به همان میزان تمدید می شود",
    ]:
        w.bullet(item)

    w.heading("ماده 7 - مبلغ و نحوه پرداخت")
    w.para(
        "مبلغ کل قرارداد برابر است با: ........................ ریال "
        "(به حروف: ....................................................)."
    )
    w.para("نحوه پرداخت به شرح زیر است:")
    w.bullet("30% پیش پرداخت - همزمان با امضای قرارداد و قبل از شروع فاز 1")
    w.bullet("40% پرداخت میانی - پس از تأیید پایان فاز 2 (پیاده سازی)")
    w.bullet("30% پرداخت نهایی - پس از تحویل نهایی و آموزش در فاز 3")
    w.blank(0.08 * cm)
    w.para("شماره کارت / شبا پیمانکار: ....................................................")
    w.para(
        "تأخیر بیش از 3 روز کاری در هر پرداخت، حق توقف کار را تا زمان تسویه برای پیمانکار ایجاد می کند "
        "و به همان میزان به مهلت پروژه افزوده می شود."
    )

    w.heading("ماده 8 - اصلاحات و تغییرات")
    for item in [
        "در فاز طراحی، حداکثر 2 دور اصلاح رایگان در چارچوب طرح اولیه توافق شده انجام می شود.",
        "در فاز پیاده سازی و تحویل، اصلاحات جزئی ظاهری و باگ های عملکردی در محدوده قرارداد رایگان است.",
        "درخواست های خارج از محدوده ماده 3 به عنوان درخواست تغییر محسوب شده و پس از برآورد زمان و هزینه جداگانه اجرا می شود.",
        "عدم اعلام نظر کارفرما ظرف مهلت ماده 6 به منزله تأیید همان فاز تلقی می شود؛ مگر خلاف آن کتبا اعلام شود.",
    ]:
        w.bullet(item)

    w.heading("ماده 9 - پشتیبانی و رفع باگ")
    w.para(
        "به مدت 1 ماه (30 روز تقویمی) از تاریخ تحویل نهایی و تسویه کامل، پیمانکار موظف است "
        "باگ ها و اشکالات ناشی از عملکرد پروژه در محدوده قرارداد را به صورت رایگان رفع کند."
    )
    w.para("موارد زیر مشمول پشتیبانی رایگان نیستند:")
    for item in [
        "تغییرات و توسعه ویژگی جدید",
        "مشکلات ناشی از هاست، دامنه، وردپرس موجود، درگاه پرداخت، یا تغییرات شخص ثالث",
        "از دست رفتن داده به دلیل عدم پشتیبان گیری کارفرما پس از تحویل",
        "ورود یا ویرایش بانک سوال و محتوای آزمون",
    ]:
        w.bullet(item)
    w.para("پس از پایان دوره یک ماهه، پشتیبانی یا توسعه بیشتر با توافق و نرخ جداگانه انجام می شود.")

    w.heading("ماده 10 - تحویل، مالکیت و حقوق معنوی")
    for item in [
        "خروجی های تحویلی شامل: سورس کد پنل، دسترسی ادمین، دسترسی هاست/ریپازیتوری (در صورت وجود)، و راهنمای کوتاه مدیریت است.",
        "مالکیت حقوق مادی اثر و سورس کد، پس از پرداخت کامل مبلغ قرارداد، به کارفرما منتقل می شود.",
        "پیمانکار مجاز است نسخه غیرمحرمانه پروژه را در نمونه کار خود ذکر کند؛ مگر کارفرما کتبا خلاف آن را اعلام کند.",
        "تا پیش از تسویه کامل، پیمانکار مالک سورس کد و حق عدم انتشار نسخه نهایی را دارد.",
    ]:
        w.bullet(item)

    w.heading("ماده 11 - محرمانگی")
    w.para(
        "طرفین متعهدند اطلاعات تجاری، دسترسی ها، داده های کاربران، سوالات آزمون و نتایج را محرمانه نگه دارند "
        "و بدون رضایت طرف مقابل در اختیار شخص ثالث قرار ندهند؛ مگر در موارد الزام قانونی."
    )

    w.heading("ماده 12 - فسخ و خاتمه")
    for item in [
        "در صورت نقض اساسی تعهدات توسط هر طرف و عدم رفع آن ظرف 7 روز پس از اخطار کتبی یا پیامکی یا ایمیلی، طرف دیگر حق فسخ دارد.",
        "در صورت فسخ از سوی کارفرما بدون قصور پیمانکار، مبالغ پرداخت شده بابت کارهای انجام شده تا آن تاریخ قابل استرداد نیست و هزینه کار انجام شده اما پرداخت نشده باید تسویه شود.",
        "در صورت فسخ به دلیل قصور پیمانکار، کارفرما حق دارد بخش متناسب با کار تحویل نشده را مطالبه کند؛ پس از تحویل خروجی های همان بخش.",
    ]:
        w.bullet(item)

    w.heading("ماده 13 - قوه قاهره")
    w.para(
        "در صورت بروز حوادث غیرمترقبه خارج از اراده طرفین (از جمله قطع سراسری اینترنت، بیماری شدید، بلایای طبیعی) "
        "که مانع اجرای تعهدات شود، مهلت اجرا متناسب با مدت مانع تمدید می گردد و مسئولیتی بابت تأخیر ناشی از آن متوجه طرفین نیست."
    )

    w.heading("ماده 14 - حل اختلاف")
    w.para(
        "اختلافات ابتدا از طریق مذاکره دوستانه حل می شود. در صورت عدم توافق ظرف 14 روز، "
        "مراجع صالح قضایی محل اقامت پیمانکار صالح به رسیدگی خواهند بود؛ مگر آنکه طرفین بعدا بر داوری توافق کنند."
    )

    w.heading("ماده 15 - مواد متفرقه")
    for item in [
        "این قرارداد در 15 ماده و در 2 نسخه با اعتبار یکسان تنظیم شده و هر طرف یک نسخه در اختیار دارد.",
        "هرگونه تغییر فقط با توافق کتبی یا پیام مکتوب مورد تأیید طرفین معتبر است.",
        "پیوست های بعدی (لیست آزمون ها، دامنه نهایی، برآورد درخواست تغییر) جزء لاینفک قرارداد محسوب می شوند.",
        "شروع عملیات اجرایی منوط به امضای قرارداد و واریز پیش پرداخت 30% است.",
    ]:
        w.bullet(item)

    w.blank(0.18 * cm)
    w.para("تاریخ تنظیم قرارداد: ....................     محل تنظیم: ....................")
    w.signature_block()
    w.blank(0.2 * cm)
    w.c.setFillColor(MUTED)
    w.c.setFont("Naskh", 8)
    w.ensure_space(0.45 * cm)
    w.c.drawCentredString(
        PAGE_W / 2,
        w.y,
        rtl("پیوست پیشنهادی: چک لیست دامنه جدا، درگاه پرداخت، و تحویل بانک سوال توسط کارفرما"),
    )
    return w.close_last()


def build_pdf(output: Path) -> int:
    tmp = output.with_suffix(".tmp.pdf")
    pages = write_all(str(tmp), total=99)
    tmp.unlink(missing_ok=True)
    write_all(str(output), total=pages)
    return pages


if __name__ == "__main__":
    out_dir = Path("/workspace/contracts")
    out_dir.mkdir(parents=True, exist_ok=True)
    artifact_dir = Path("/opt/cursor/artifacts")
    artifact_dir.mkdir(parents=True, exist_ok=True)

    out = out_dir / "contract-online-exam-panel-freelance.pdf"
    pages = build_pdf(out)
    art = artifact_dir / "contract-online-exam-panel-freelance.pdf"
    art.write_bytes(out.read_bytes())
    print(f"Generated {out} ({pages} pages)")
    print(f"Artifact: {art}")
