#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Freelance contract PDF: LMS + e-learning portal (based on uploaded checklist)."""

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
MARGIN_R, MARGIN_L = 2.0 * cm, 2.0 * cm
MARGIN_T, MARGIN_B = 1.9 * cm, 2.0 * cm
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


def draw_header(c, page_num, total):
    c.setFillColor(ACCENT)
    c.rect(0, PAGE_H - 1.15 * cm, PAGE_W, 1.15 * cm, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("NaskhBold", 9)
    c.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 0.75 * cm, rtl("قرارداد پایگاه اینترنتی و سامانه مدیریت یادگیری (LMS)"))
    c.setFont("Naskh", 8)
    c.drawString(MARGIN_L, PAGE_H - 0.75 * cm, f"{page_num}/{total} ")
    c.drawString(MARGIN_L + c.stringWidth(f"{page_num}/{total} ", "Naskh", 8), PAGE_H - 0.75 * cm, rtl("صفحه"))


def draw_footer(c):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    y = 1.2 * cm
    c.line(MARGIN_L, y + 0.45 * cm, PAGE_W - MARGIN_R, y + 0.45 * cm)
    c.setFillColor(MUTED)
    c.setFont("Naskh", 7.5)
    c.drawCentredString(PAGE_W / 2, y, rtl("نسخه فریلنسری - بر اساس فرم مشخصات پایگاه اینترنتی و سامانه مدیریت یادگیری"))


class DocWriter:
    def __init__(self, path, total_pages=6):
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

    def ensure_space(self, needed):
        if self.y - needed < MARGIN_B + 0.8 * cm:
            self.new_page()

    def heading(self, text, size=12.2):
        self.ensure_space(1.1 * cm)
        self.y -= 0.28 * cm
        self.c.setFillColor(ACCENT_SOFT)
        self.c.roundRect(MARGIN_L, self.y - 0.3 * cm, CONTENT_W, 0.78 * cm, 3, fill=1, stroke=0)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", size)
        self.c.drawRightString(PAGE_W - MARGIN_R - 3 * mm, self.y, rtl(text))
        self.y -= 0.68 * cm

    def subheading(self, text):
        self.ensure_space(0.6 * cm)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", 10)
        self.c.drawRightString(PAGE_W - MARGIN_R, self.y, rtl(text))
        self.y -= 0.48 * cm

    def _wrap(self, text, font, size, max_w):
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

    def para(self, text, size=9.1, leading=14.0, indent=0):
        self.c.setFillColor(TEXT)
        self.c.setFont("Naskh", size)
        for line in self._wrap(text, "Naskh", size, CONTENT_W - indent):
            self.ensure_space(leading)
            self.c.drawRightString(PAGE_W - MARGIN_R - indent, self.y, rtl(line))
            self.y -= leading

    def bullet(self, text, size=8.9, leading=13.6):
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

    def blank(self, h=0.2 * cm):
        self.y -= h

    def field_row(self, label, value_hint="........................"):
        self.ensure_space(0.48 * cm)
        self.c.setFillColor(TEXT)
        self.c.setFont("Naskh", 9.2)
        self.c.drawRightString(PAGE_W - MARGIN_R, self.y, rtl(f"{label}: {value_hint}"))
        self.y -= 0.46 * cm

    def signature_block(self):
        self.ensure_space(4.0 * cm)
        self.blank(0.3 * cm)
        box_w = (CONTENT_W - 0.8 * cm) / 2
        box_h = 3.2 * cm
        y0 = self.y - box_h
        self.c.setStrokeColor(LINE)
        self.c.setLineWidth(1)
        self.c.setFillColor(HexColor("#FAFCFC"))
        self.c.roundRect(PAGE_W - MARGIN_R - box_w, y0, box_w, box_h, 4, fill=1, stroke=1)
        self.c.roundRect(MARGIN_L, y0, box_w, box_h, 4, fill=1, stroke=1)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", 10)
        self.c.drawCentredString(PAGE_W - MARGIN_R - box_w / 2, y0 + box_h - 0.5 * cm, rtl("امضای کارفرما"))
        self.c.drawCentredString(MARGIN_L + box_w / 2, y0 + box_h - 0.5 * cm, rtl("امضای پیمانکار"))
        self.c.setFillColor(MUTED)
        self.c.setFont("Naskh", 8.5)
        for box_x in (PAGE_W - MARGIN_R - box_w, MARGIN_L):
            cx = box_x + box_w / 2
            self.c.drawCentredString(cx, y0 + box_h - 1.1 * cm, rtl("نام و نام خانوادگی: ............"))
            self.c.drawCentredString(cx, y0 + box_h - 1.6 * cm, rtl("تاریخ: ............"))
            self.c.drawCentredString(cx, y0 + box_h - 2.1 * cm, rtl("امضا و اثر انگشت:"))
            self.c.setStrokeColor(LINE)
            self.c.line(box_x + 0.5 * cm, y0 + 0.65 * cm, box_x + box_w - 0.5 * cm, y0 + 0.65 * cm)
        self.y = y0 - 0.25 * cm

    def close_last(self):
        draw_footer(self.c)
        draw_header(self.c, self.page_num, self.total_pages_hint)
        self.c.save()
        return self.page_num


def write_all(path, total):
    w = DocWriter(path, total_pages=total)
    w.blank(0.08 * cm)
    w.c.setFillColor(ACCENT)
    w.c.setFont("NaskhBold", 14)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("بسمه تعالی"))
    w.y -= 0.55 * cm
    w.c.setFont("NaskhBold", 12.5)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("قرارداد طراحی و پیاده سازی"))
    w.y -= 0.45 * cm
    w.c.setFont("NaskhBold", 11.5)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("پایگاه اینترنتی و سامانه مدیریت یادگیری (LMS)"))
    w.y -= 0.38 * cm
    w.c.setFillColor(MUTED)
    w.c.setFont("Naskh", 8.8)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("نسخه فریلنسری - بر اساس فرم معرفی مشخصات پایگاه اینترنتی و سامانه مدیریت یادگیری"))
    w.y -= 0.45 * cm

    w.para(
        "این قرارداد بین طرفین زیر منعقد می گردد و پس از امضا برای طرفین لازم الاجرا است. "
        "موضوع پروژه، طراحی و پیاده سازی پایگاه اینترنتی مرکز آموزش الکترونیکی و سامانه مدیریت یادگیری (LMS) "
        "مطابق الزامات فرم مشخصات پیوست (برگ نمونه شماره 6) است؛ شامل بخش عمومی سایت، ثبت نام کارآموز، "
        "پرداخت الکترونیکی، تقویم آموزشی، محتوا، کلاس مجازی (از طریق سرویس ثالث مورد توافق)، آزمون/تکلیف، "
        "کارنامه، گزارش ها، پنل های مدیریتی، و استقرار اولیه روی زیرساخت کارفرما."
    )
    w.blank(0.08 * cm)

    w.heading("ماده 1 - طرفین قرارداد")
    w.subheading("1-1. کارفرما")
    for label in ["نام و نام خانوادگی / نام مرکز یا شرکت", "کد ملی / شناسه ملی", "شماره تماس", "نشانی", "ایمیل"]:
        w.field_row(label)
    w.subheading("1-2. پیمانکار (فریلنسر)")
    for label in ["نام و نام خانوادگی", "کد ملی", "شماره تماس", "نشانی", "ایمیل"]:
        w.field_row(label)
    w.para('از این پس در این قرارداد، کارفرما و پیمانکار مجتمعا "طرفین" و منفردا "طرف" نامیده می شوند.')

    w.heading("ماده 2 - موضوع قرارداد")
    w.para(
        "موضوع قرارداد عبارت است از طراحی UI/UX، پیاده سازی فرانت اند و بک اند، توسعه پنل های مدیریت و کاربری، "
        "اتصال درگاه پرداخت سازمان/مرکز، پیاده سازی امکانات LMS و پایگاه اینترنتی طبق ماده 3، "
        "آماده سازی تبادل اطلاعات پایه با درگاه سازمان (در حد API/خروجی-ورودی مورد توافق)، "
        "استقرار، تست، آموزش کوتاه، و تحویل نهایی. "
        "مرجع اسکوپ: فرم معرفی مشخصات پایگاه اینترنتی و سامانه مدیریت یادگیری که به عنوان پیوست 1 ضمیمه است."
    )

    w.heading("ماده 3 - محدوده کاری (اسکوپ دقیق بر اساس فرم)")
    w.para(
        "محدوده کاری دقیقا شامل موارد زیر است. موارد ستاره دار فرم به عنوان الزامات اولویت دار اجرا می شوند. "
        "هر مورد خارج از این فهرست فقط با توافق کتبی و برآورد جداگانه اجرا می گردد."
    )

    w.subheading("3-1. پایگاه اینترنتی عمومی مرکز (الزامات نمایشی)")
    for item in [
        "نمایش مجوز آموزش الکترونیکی مرکز",
        "نمایش اطلاعات و مشخصات مرکز",
        "نمایش شهریه دوره ها طبق تعرفه مصوب (قابل مدیریت در پنل)",
        "نمایش آیین نامه و مقررات آموزش الکترونیکی",
        "نمایش احکام/اطلاعات مدیر آموزشگاه و مربیان (طبق داده دریافتی از کارفرما)",
        "فرم ثبت انتقادات و پیشنهادات کاربران برای مؤسس/مدیر",
        "صفحات درباره ما، تماس، اخبار/تابلوی اعلانات، و راهنمای کاربری پایه",
        "نسخه واکنش گرا (موبایل، تبلت، دسکتاپ) و رابط فارسی RTL",
    ]:
        w.bullet(item)

    w.subheading("3-2. ثبت نام، شهریه و پرداخت")
    for item in [
        "ثبت نام امن کارآموز (ایجاد حساب، ورود، بازیابی رمز، احراز هویت پایه)",
        "مدیریت شهریه کارآموزان و وضعیت پرداخت",
        "پرداخت الکترونیکی از طریق درگاه مورد معرفی کارفرما/سازمان و ثبت رسید",
        "امکان چاپ/دانلود تأییدیه ثبت نام و تأییدیه پرداخت",
        "ثبت و ویرایش مدارک هویتی/تحصیلی کارآموز (آپلود فایل با محدودیت حجم/فرمت)",
        "ثبت نام در دوره و ثبت نام آزمون نهایی (طبق جریان تعریف شده)",
    ]:
        w.bullet(item)

    w.subheading("3-3. تقویم آموزشی، دوره و محتوا")
    for item in [
        "مدیریت تقویم آموزشی شامل: نام دوره، استاندارد، تاریخ شروع و پایان، زمان بندی کلاس و آزمون، مکان/کلاس مجازی، نام مربی، ظرفیت، پیش نیاز",
        "نمایش تقویم آموزشی برای کارآموز",
        "ثبت مشخصات مربیان",
        "مدیریت جلسات و محتوای آموزشی دوره (آپلود و ارائه فایل/لینک محتوا)",
        "بایگانی و مدیریت دوره های برگزارشده",
        "مدیریت نرم افزارها/ابزارهای مورد نیاز کاربر (فهرست لینک/فایل راهنما)",
    ]:
        w.bullet(item)

    w.subheading("3-4. کلاس مجازی، تعامل و ارزیابی")
    for item in [
        "برگزاری کلاس مجازی از طریق اتصال/جاسازی سرویس ثالث مورد توافق (مانند اسکای روم، Adobe Connect، BigBlueButton یا مشابه)؛ هزینه اشتراک سرویس با کارفرماست",
        "مدیریت پرسش و پاسخ، تالار گفتگوی دوره، و پیام داخلی ساده",
        "ارزیابی دوره و مربی توسط کارآموز",
        "آپلود آزمون ها و تکالیف داخلی، تصحیح/ثبت نمره توسط مربی یا ادمین",
        "مدیریت کارگاه های عملی (زمان بندی و ثبت نمره) در حد ساختار پایه",
        "پیگیری عملکرد کارآموز (پیشرفت دوره، وضعیت تکالیف/آزمون ها)",
    ]:
        w.bullet(item)

    w.subheading("3-5. میز کار کارآموز و ارتباطات")
    for item in [
        "میز کار کارآموز شامل: دوره ها، سوابق آموزشی، سوابق آزمون، گواهی/تأییدیه ها، تکالیف، اخبار، پیام ها و تالارهای مرتبط",
        "امکان ارتباط کاربر با مربی/مدیر از طریق پیام داخلی سامانه؛ نمایش اطلاعات تماس (تلفن/موبایل/ایمیل) طبق داده کارفرما",
        "مدیریت اخبار و اطلاعات سایت",
        "وبلاگ/ویکی پایه برای مرکز و امکان ایجاد محتوای کاربری ساده در دوره (در حد ساختار پایه)",
        "جستجو در بخش های اصلی سامانه (دوره، اخبار، محتوا)",
        "راهنمای کاربری سامانه",
    ]:
        w.bullet(item)

    w.subheading("3-6. گزارش ها، حریم خصوصی و تبادل با درگاه سازمان")
    for item in [
        "گزارش های لیستی و آماری پایه از دوره ها، مربیان، کارآموزان و نمرات",
        "مدیریت و حفاظت اطلاعات شخصی کاربران (کنترل دسترسی نقش ها، رمزنگاری گذرواژه، لاگ دسترسی مدیریتی پایه)",
        "تبادل اطلاعات با درگاه سازمان در حد مورد توافق: اطلاعات دوره آموزشی، مربی، و سوابق آموزشی/شخصی کارآموز "
        "(از طریق API یا فایل استاندارد ورود/خروج؛ پروتکل دقیق پس از دریافت مستند سازمان نهایی می شود)",
    ]:
        w.bullet(item)

    w.subheading("3-7. نقش ها و پنل های مدیریتی")
    for item in [
        "نقش ها حداقل شامل: مدیر سامانه، اپراتور آموزش، مربی، کارآموز",
        "پنل مدیر: تنظیمات مرکز، مجوزها/آیین نامه ها، شهریه، اخبار، کاربران، گزارش ها، درگاه پرداخت",
        "پنل مربی: دوره های مرتبط، محتوا، تکالیف/آزمون ها، نمرات، تالار دوره",
        "پنل کارآموز: میز کار و امکانات بند 3-5",
    ]:
        w.bullet(item)

    w.subheading("3-8. مفروضات، سقف ها و تقسیم محتوا")
    for item in [
        "زبان سامانه: فارسی (تک زبانه)؛ استقرار روی دامنه و هاست کارفرما + SSL",
        "محتوای واقعی دوره ها، شهریه ها، احکام، مجوزها، آیین نامه ها، معرفی مربیان و مدارک با کارفرماست",
        "پیمانکار داده نمونه را وارد می کند (حداقل 3 دوره، 2 مربی، 5 کارآموز، 1 آزمون/تکلیف نمونه)؛ بقیه موارد محتوایی با خود کارفرماست",
        "سقف اولیه راه اندازی: تا 50 دوره فعال همزمان و تا 2000 کاربر ثبت نامی در سال اول از نظر طراحی معماری پایه",
        "حساب درگاه پرداخت، سرویس کلاس مجازی، دامنه و هاست حداکثر ظرف 7 روز پس از امضا توسط کارفرما تأمین می شود",
        "آموزش: یک جلسه آنلاین حداکثر 90 دقیقه برای مدیر/اپراتور + راهنمای کوتاه متنی",
    ]:
        w.bullet(item)

    w.subheading("3-9. خارج از محدوده (مگر با توافق و هزینه جداگانه)")
    for item in [
        "اپلیکیشن Native اندروید/iOS و انتشار فروشگاهی",
        "پیاده سازی موتور کلاس مجازی اختصاصی (WebRTC کامل) به جای اتصال به سرویس ثالث",
        "پیامک انبوه، ایمیل مارکتینگ، مرکز تماس، و تلفنی بودن واقعی داخل سامانه",
        "صدور گواهینامه رسمی امن با امضای دیجیتال سازمان یا چاپخانه دولتی (فراتر از تأییدیه/گواهی داخلی سامانه)",
        "هوش مصنوعی تصحیح خودکار، پروکتورینگ پیشرفته چهره/ویدیو، و بانک سوال روان سنجی پیچیده",
        "یکپارچه سازی عمیق چندسامانه فراتر از تبادل داده بند 3-6 بدون مستند فنی سازمان",
        "تولید محتوای آموزشی ویدیویی/متنی دوره ها توسط پیمانکار",
        "سئوی پیشرفته، کمپین تبلیغاتی، و چندزبانه",
    ]:
        w.bullet(item)

    w.heading("ماده 4 - فازبندی و زمان بندی")
    w.para(
        "مدت اجرای پروژه از تاریخ دریافت پیش پرداخت و تحویل اطلاعات اولیه و دسترسی های ضروری توسط کارفرما، "
        "جمعا 60 روز تقویمی (دو ماه) در نظر گرفته می شود؛ مگر آنکه تأخیر از سوی کارفرما رخ دهد که به همان میزان به زمان پروژه افزوده می شود. "
        "دریافت دیرهنگام مستند فنی تبادل با درگاه سازمان، زمان بخش یکپارچه سازی را متناسب تمدید می کند."
    )
    w.subheading("فاز 1 - طراحی و نهایی سازی نیاز (روز 1 تا 12)")
    for item in [
        "جلسه شروع کار و تطبیق بندهای فرم با جریان های عملی مرکز",
        "طراحی UI/UX صفحات عمومی، میز کار کارآموز و پنل های مدیریت/مربی",
        "نهایی کردن مدل نقش ها، شهریه/پرداخت، تقویم و اتصال کلاس مجازی",
        "حداکثر 2 دور اصلاح طراحی؛ تأیید کتبی/پیامی قبل از پیاده سازی",
    ]:
        w.bullet(item)
    w.subheading("فاز 2 - پیاده سازی هسته سایت و LMS (روز 13 تا 40)")
    for item in [
        "پیاده سازی پایگاه عمومی، ثبت نام، مدارک، شهریه و درگاه پرداخت",
        "پیاده سازی تقویم آموزشی، دوره، محتوا، مربی، بایگانی",
        "پیاده سازی میز کار کارآموز، تکالیف/آزمون داخلی، ارزیابی، گزارش های پایه",
        "اتصال کلاس مجازی سرویس ثالث و پیام/تالار پایه",
        "تحویل نسخه آزمایشی برای بازخورد",
    ]:
        w.bullet(item)
    w.subheading("فاز 3 - یکپارچه سازی، تست و تحویل (روز 41 تا 60)")
    for item in [
        "پیاده سازی تبادل اطلاعات با درگاه سازمان طبق مستند نهایی",
        "تست سناریوهای ثبت نام، پرداخت، دوره، کلاس، آزمون، گزارش و نقش ها",
        "رفع ایرادات محدوده قرارداد، استقرار نهایی، آموزش و صورت جلسه تحویل",
    ]:
        w.bullet(item)

    w.heading("ماده 5 - تعهدات پیمانکار")
    for item in [
        "اجرای موضوع قرارداد مطابق ماده 3 و زمان بندی ماده 4 با کیفیت حرفه ای متعارف فریلنسری",
        "ارائه گزارش پیشرفت در پایان هر فاز",
        "حفظ محرمانگی اطلاعات کارآموزان، مربیان و مدارک",
        "تحویل سورس کد، دسترسی ها و مستندات لازم پس از تسویه کامل",
        "رفع باگ های ناشی از عملکرد پروژه به مدت 30 روز پس از تحویل نهایی (طبق ماده 9)",
    ]:
        w.bullet(item)

    w.heading("ماده 6 - تعهدات کارفرما")
    for item in [
        "پرداخت به موقع اقساط طبق ماده 7",
        "تأمین دامنه، هاست/سرور، SSL، حساب درگاه پرداخت و سرویس کلاس مجازی حداکثر ظرف 7 روز پس از امضا",
        "تأمین محتوای واقعی، مجوزها، آیین نامه ها، تعرفه شهریه، احکام و معرفی مربیان؛ بقیه موارد محتوایی با خود کارفرماست",
        "تحویل مستند فنی/دسترسی لازم برای تبادل با درگاه سازمان در اسرع وقت پس از شروع فاز 2",
        "اعلام بازخورد و تأیید هر فاز حداکثر ظرف 72 ساعت کاری پس از تحویل آن فاز",
        "معرفی یک نفر نماینده تصمیم گیر آموزشی/فنی",
        "در صورت تأخیر در تأمین محتوا یا دسترسی ها، زمان پروژه به همان میزان تمدید می شود",
    ]:
        w.bullet(item)

    w.heading("ماده 7 - مبلغ و نحوه پرداخت")
    w.para("مبلغ کل قرارداد برابر است با: ........................ ریال (به حروف: ....................................................).")
    w.para("نحوه پرداخت به شرح زیر است:")
    w.bullet("30% پیش پرداخت - همزمان با امضای قرارداد و قبل از شروع فاز 1")
    w.bullet("40% پرداخت میانی - پس از تأیید پایان فاز 2 (نسخه آزمایشی هسته LMS)")
    w.bullet("30% پرداخت نهایی - پس از تحویل نهایی و آموزش در فاز 3")
    w.para("شماره کارت / شبا پیمانکار: ....................................................")
    w.para(
        "تأخیر بیش از 3 روز کاری در هر پرداخت، حق توقف کار را تا زمان تسویه برای پیمانکار ایجاد می کند "
        "و به همان میزان به مهلت پروژه افزوده می شود."
    )

    w.heading("ماده 8 - اصلاحات و تغییرات")
    for item in [
        "در فاز طراحی، حداکثر 2 دور اصلاح رایگان در چارچوب طرح اولیه توافق شده انجام می شود.",
        "در فاز پیاده سازی و تحویل، اصلاحات جزئی ظاهری و باگ های عملکردی در محدوده قرارداد رایگان است.",
        "درخواست های خارج از ماده 3 یا تغییر استاندارد سازمان پس از تأیید طرح، درخواست تغییر محسوب شده و جداگانه برآورد می شود.",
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
        "مشکلات ناشی از هاست، دامنه، درگاه پرداخت، سرویس کلاس مجازی ثالث، یا تغییرات شخص ثالث",
        "از دست رفتن داده به دلیل عدم پشتیبان گیری کارفرما پس از تحویل",
        "تولید یا ورود محتوای آموزشی واقعی",
    ]:
        w.bullet(item)
    w.para("پس از پایان دوره یک ماهه، پشتیبانی یا توسعه بیشتر با توافق و نرخ جداگانه انجام می شود.")

    w.heading("ماده 10 - تحویل، مالکیت و حقوق معنوی")
    for item in [
        "خروجی ها: سورس کد سامانه، دسترسی پنل ها، دسترسی هاست/ریپازیتوری (در صورت وجود)، راهنمای کوتاه مدیریت، و مستند تنظیم اتصال کلاس مجازی/درگاه.",
        "مالکیت حقوق مادی اثر و سورس کد پس از پرداخت کامل به کارفرما منتقل می شود.",
        "پیمانکار مجاز است نسخه غیرمحرمانه را در نمونه کار ذکر کند؛ مگر کارفرما کتبا خلاف آن را اعلام کند.",
        "تا پیش از تسویه کامل، پیمانکار مالک سورس کد و حق عدم انتشار نسخه نهایی را دارد.",
    ]:
        w.bullet(item)

    w.heading("ماده 11 - محرمانگی")
    w.para(
        "طرفین متعهدند اطلاعات تجاری، دسترسی ها، داده های کارآموزان و مربیان، نمرات و مدارک را محرمانه نگه دارند "
        "و بدون رضایت طرف مقابل در اختیار شخص ثالث قرار ندهند؛ مگر در موارد الزام قانونی یا الزامات گزارش دهی به سازمان ناظر با هماهنگی کارفرما."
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
        "در صورت بروز حوادث غیرمترقبه خارج از اراده طرفین (از جمله قطع سراسری اینترنت، بیماری شدید، بلایای طبیعی، "
        "قطع یا تغییر ناگهانی درگاه سازمان یا سرویس کلاس مجازی ثالث خارج از قصور طرفین) که مانع اجرای تعهدات شود، "
        "مهلت اجرا متناسب با مدت مانع تمدید می گردد."
    )

    w.heading("ماده 14 - حل اختلاف")
    w.para(
        "اختلافات ابتدا از طریق مذاکره دوستانه حل می شود. در صورت عدم توافق ظرف 14 روز، "
        "مراجع صالح قضایی محل اقامت پیمانکار صالح به رسیدگی خواهند بود؛ مگر آنکه طرفین بعدا بر داوری توافق کنند."
    )

    w.heading("ماده 15 - مواد متفرقه")
    for item in [
        "این قرارداد در 15 ماده و در 2 نسخه با اعتبار یکسان تنظیم شده و هر طرف یک نسخه در اختیار دارد.",
        "پیوست 1 (فرم مشخصات پایگاه اینترنتی و سامانه مدیریت یادگیری) جزء لاینفک قرارداد است.",
        "هرگونه تغییر فقط با توافق کتبی یا پیام مکتوب مورد تأیید طرفین معتبر است.",
        "شروع عملیات اجرایی منوط به امضای قرارداد و واریز پیش پرداخت 30% است.",
    ]:
        w.bullet(item)

    w.blank(0.12 * cm)
    w.para("تاریخ تنظیم قرارداد: ....................     محل تنظیم: ....................")
    w.signature_block()
    w.blank(0.12 * cm)
    w.c.setFillColor(MUTED)
    w.c.setFont("Naskh", 8)
    w.ensure_space(0.4 * cm)
    w.c.drawCentredString(
        PAGE_W / 2,
        w.y,
        rtl("پیوست 1: فرم معرفی مشخصات پایگاه اینترنتی و سامانه مدیریت یادگیری (برگ نمونه شماره 6)"),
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
    art_dir = Path("/opt/cursor/artifacts")
    out_dir.mkdir(parents=True, exist_ok=True)
    art_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "contract-lms-elearning-portal-freelance.pdf"
    pages = build_pdf(out)
    (art_dir / out.name).write_bytes(out.read_bytes())
    print(f"Generated {out} ({pages} pages)")
