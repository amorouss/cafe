#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Persian freelance contract PDF for Native Android warranty registration app."""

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
    c.setFont("NaskhBold", 9.5)
    c.drawRightString(
        PAGE_W - MARGIN_R,
        PAGE_H - 0.75 * cm,
        rtl("قرارداد اپلیکیشن Native اندروید ثبت گارانتی"),
    )
    c.setFont("Naskh", 8)
    c.drawString(MARGIN_L, PAGE_H - 0.75 * cm, f"{page_num}/{total} ")
    c.drawString(
        MARGIN_L + c.stringWidth(f"{page_num}/{total} ", "Naskh", 8),
        PAGE_H - 0.75 * cm,
        rtl("صفحه"),
    )


def draw_footer(c):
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
    def __init__(self, path, total_pages=5):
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

    def heading(self, text, size=12.5):
        self.ensure_space(1.15 * cm)
        self.y -= 0.3 * cm
        self.c.setFillColor(ACCENT_SOFT)
        self.c.roundRect(MARGIN_L, self.y - 0.32 * cm, CONTENT_W, 0.82 * cm, 3, fill=1, stroke=0)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", size)
        self.c.drawRightString(PAGE_W - MARGIN_R - 3 * mm, self.y, rtl(text))
        self.y -= 0.72 * cm

    def subheading(self, text):
        self.ensure_space(0.65 * cm)
        self.c.setFillColor(ACCENT)
        self.c.setFont("NaskhBold", 10)
        self.c.drawRightString(PAGE_W - MARGIN_R, self.y, rtl(text))
        self.y -= 0.5 * cm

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

    def para(self, text, size=9.3, leading=14.5, indent=0):
        self.c.setFillColor(TEXT)
        self.c.setFont("Naskh", size)
        for line in self._wrap(text, "Naskh", size, CONTENT_W - indent):
            self.ensure_space(leading)
            self.c.drawRightString(PAGE_W - MARGIN_R - indent, self.y, rtl(line))
            self.y -= leading

    def bullet(self, text, size=9.0, leading=14.0):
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

    def blank(self, h=0.22 * cm):
        self.y -= h

    def field_row(self, label, value_hint="........................"):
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


def write_all(path, total):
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
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("اپلیکیشن Native اندروید ثبت گارانتی"))
    w.y -= 0.42 * cm
    w.c.setFillColor(MUTED)
    w.c.setFont("Naskh", 9)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("نسخه فریلنسری - قابل تکمیل و امضا توسط طرفین"))
    w.y -= 0.5 * cm

    w.para(
        "این قرارداد بین طرفین زیر منعقد می گردد و پس از امضا برای طرفین لازم الاجرا است. "
        "موضوع پروژه، طراحی و پیاده سازی یک اپلیکیشن Native اندروید برای ثبت گارانتی محصولات، "
        "به همراه بک اند و پنل مدیریت تحت وب، تست، آماده سازی بسته انتشار، و تحویل نهایی است."
    )
    w.blank(0.1 * cm)

    w.heading("ماده 1 - طرفین قرارداد")
    w.subheading("1-1. کارفرما")
    for label in ["نام و نام خانوادگی / نام شرکت", "کد ملی / شناسه ملی", "شماره تماس", "نشانی", "ایمیل"]:
        w.field_row(label)
    w.blank(0.06 * cm)
    w.subheading("1-2. پیمانکار (فریلنسر)")
    for label in ["نام و نام خانوادگی", "کد ملی", "شماره تماس", "نشانی", "ایمیل"]:
        w.field_row(label)
    w.para('از این پس در این قرارداد، کارفرما و پیمانکار مجتمعا "طرفین" و منفردا "طرف" نامیده می شوند.')

    w.heading("ماده 2 - موضوع قرارداد")
    w.para(
        "موضوع قرارداد عبارت است از طراحی UI/UX اپلیکیشن اندروید، پیاده سازی Native اندروید (خروجی APK/AAB)، "
        "پیاده سازی بک اند و API، توسعه پنل ادمین تحت وب، پیاده سازی جریان ثبت نام تا ثبت و پیگیری گارانتی، "
        "استقرار بک اند روی زیرساخت کارفرما، تست روی دستگاه های واقعی، آماده سازی نسخه انتشار، "
        "آموزش کوتاه مدیریت، و تحویل نهایی طبق محدوده کاری این قرارداد. "
        "نسخه iOS و نسخه وب مشتری خارج از محدوده است مگر با توافق جداگانه."
    )

    w.heading("ماده 3 - محدوده کاری (اسکوپ دقیق)")
    w.para(
        "محدوده کاری این قرارداد دقیقا شامل موارد زیر است و هر مورد خارج از این فهرست، "
        "تنها با توافق کتبی و برآورد هزینه/زمان جداگانه اجرا می شود."
    )

    w.subheading("3-1. پلتفرم و تحویل فنی اندروید")
    for item in [
        "اپلیکیشن Native اندروید (حداقل پشتیبانی از Android 8 / API 26 به بالا، مگر توافق دیگر)",
        "رابط کاربری فارسی و راست چین (RTL)",
        "خروجی فایل APK برای نصب مستقیم و در صورت نیاز فایل AAB برای انتشار فروشگاهی",
        "آیکون اپ، اسپلش ساده، و نام نمایشی مورد تأیید کارفرما",
        "آماده سازی صفحه توضیحات انتشار (متن پایه) برای کافه بازار یا مایکت؛ حساب توسعه دهنده و هزینه انتشار با کارفرماست",
        "پیمانکار در بارگذاری اول فروشگاه، در صورت درخواست کارفرما، همراهی فنی می کند (حداکثر یک نوبت)",
    ]:
        w.bullet(item)

    w.subheading("3-2. صفحات و جریان داخل اپ اندروید (حدود 12 صفحه/نما)")
    for item in [
        "1) اسپلش و صفحه معرفی کوتاه سامانه ثبت گارانتی",
        "2) ثبت نام مشتری",
        "3) ورود مشتری",
        "4) بازیابی رمز عبور",
        "5) داشبورد مشتری: خلاصه گارانتی های ثبت شده و وضعیت ها",
        "6) فرم ثبت گارانتی جدید: انتخاب محصول/مدل، شماره سریال، تاریخ خرید، فروشگاه/فروشنده، آپلود تصویر فاکتور از گالری/دوربین",
        "7) جزئیات یک گارانتی و وضعیت بررسی",
        "8) ویرایش درخواست در وضعیت پیش نویس یا نیازمند اصلاح (در صورت فعال بودن)",
        "9) پیگیری وضعیت با کد پیگیری",
        "10) پروفایل و ویرایش اطلاعات تماس",
        "11) قوانین گارانتی / راهنما / تماس پشتیبانی",
        "12) حالت های خالی، خطا، و آفلاین ساده (پیام عدم دسترسی به اینترنت)",
    ]:
        w.bullet(item)

    w.subheading("3-3. منطق ثبت و وضعیت گارانتی")
    for item in [
        "ثبت درخواست گارانتی توسط مشتری با فیلدهای الزامی مورد توافق",
        "تولید کد پیگیری یکتا پس از ثبت موفق",
        "وضعیت های پایه: پیش نویس، در انتظار بررسی، تأیید شده/فعال، رد شده، نیازمند اصلاح",
        "محاسبه تاریخ پایان گارانتی بر اساس مدت گارانتی محصول (مثلا 12/18/24 ماه از تاریخ خرید یا تاریخ فعال سازی طبق تنظیم ادمین)",
        "جلوگیری از ثبت تکراری شماره سریال یکسان (در صورت یکتایی سریال)",
        "نمایش پیام وضعیت به مشتری پس از تصمیم ادمین (اعلان داخل اپ)",
        "اسکن ساده بارکد/QR شماره سریال با دوربین (اختیاری در صورت امکان فنی روی دستگاه؛ ورود دستی همیشه فعال است)",
    ]:
        w.bullet(item)

    w.subheading("3-4. پنل مدیریت تحت وب (ادمین)")
    for item in [
        "ورود ادمین و داشبورد خلاصه (تعداد درخواست ها، در انتظار بررسی، فعال، رد شده)",
        "CRUD محصولات/مدل ها: نام، دسته، مدت گارانتی، وضعیت فعال/غیرفعال",
        "مشاهده و فیلتر درخواست های گارانتی (وضعیت، تاریخ، محصول، سریال، موبایل مشتری)",
        "بررسی درخواست: تأیید/فعال سازی، رد با دلیل، ارجاع برای اصلاح",
        "مشاهده تصویر فاکتور و اطلاعات ثبت شده",
        "جستجوی سریع با شماره سریال یا کد پیگیری",
        "خروجی ساده Excel/CSV از لیست گارانتی ها",
        "مدیریت کاربران ادمین/اپراتور (حداقل 2 نقش)",
        "تنظیمات پایه: لوگو وب، متن قوانین گارانتی، اطلاعات پشتیبانی",
    ]:
        w.bullet(item)

    w.subheading("3-5. بک اند، API و زیرساخت")
    for item in [
        "احراز هویت مشتری و ادمین (ثبت نام، ورود، بازیابی رمز، خروج، کنترل نقش)",
        "API برای محصولات، ثبت گارانتی، وضعیت ها، پروفایل و همگام سازی اپ",
        "آپلود امن تصویر فاکتور با محدودیت حجم/فرمت (jpg/png و در صورت توافق pdf)",
        "استقرار بک اند و پنل ادمین روی هاست/سرور و دامنه کارفرما + SSL",
        "داده نمونه: 10 محصول، 15 درخواست گارانتی در وضعیت های مختلف، 1 ادمین، 2 کاربر نمونه",
    ]:
        w.bullet(item)

    w.subheading("3-6. تقسیم کار محتوا و مفروضات")
    for item in [
        "زبان اپ و پنل: فارسی (تک زبانه)",
        "لیست محصولات واقعی، مدت گارانتی هر مدل، متن قوانین، لوگو، و دارایی های برند با کارفرماست",
        "پیمانکار فقط داده نمونه را وارد می کند؛ بقیه موارد محتوایی و ورود کاتالوگ واقعی با خود کارفرماست",
        "حساب توسعه دهنده کافه بازار/مایکت، هزینه انتشار، و مدارک احراز هویت فروشگاه با کارفرماست",
        "دامنه، هاست/سرور، SSL حداکثر ظرف 5 روز پس از امضا توسط کارفرما تأمین می شود",
        "آموزش ادمین: یک جلسه آنلاین حداکثر 75 دقیقه + راهنمای کوتاه متنی",
        "سقف اولیه معماری: تا 200 محصول/مدل و تا 2000 ثبت گارانتی در سال اول (مقیاس بالاتر با توافق جدا)",
    ]:
        w.bullet(item)

    w.subheading("3-7. خارج از محدوده (مگر با توافق و هزینه جداگانه)")
    for item in [
        "نسخه iOS / iPadOS و انتشار App Store",
        "نسخه وب یا Progressive Web App برای مشتریان (پنل ادمین وب در محدوده است)",
        "پوش نوتیفیکیشن پیشرفته، پیامک، ایمیل انبوه و پنل پیامکی (مگر توافق جدا)",
        "OCR خودکار فاکتور، اتصال به سامانه های گمرک/همتا، و ردیابی قطعات پیچیده",
        "چت آنلاین، تیکتینگ پیشرفته خدمات پس از فروش، و نوبت دهی تعمیرگاه",
        "پرداخت آنلاین داخل اپ، فروشگاه اینترنتی، و انبارداری",
        "چندزبانه، چندبرندی وایت لیبل، و گزارش BI پیشرفته",
        "ورود کامل کاتالوگ واقعی توسط پیمانکار بیش از داده نمونه",
        "توسعه همزمان بیش از یک فلیور برند/وایت لیبل",
    ]:
        w.bullet(item)

    w.heading("ماده 4 - فازبندی و زمان بندی")
    w.para(
        "مدت اجرای پروژه از تاریخ دریافت پیش پرداخت و تحویل اطلاعات اولیه و دسترسی های ضروری توسط کارفرما، "
        "جمعا 30 روز تقویمی (یک ماه) در نظر گرفته می شود؛ مگر آنکه تأخیر از سوی کارفرما "
        "(تأمین محتوا، دسترسی ها، تأیید طرح و پرداخت ها) رخ دهد که به همان میزان به زمان پروژه افزوده می شود."
    )
    w.subheading("فاز 1 - طراحی (روز 1 تا 8)")
    for item in [
        "جلسه شروع کار و نهایی کردن فیلدهای فرم ثبت گارانتی، وضعیت ها و حداقل نسخه اندروید",
        "طراحی UI/UX اپ اندروید و نماهای کلیدی پنل ادمین (پروتوتایپ قابل تأیید)",
        "حداکثر 2 دور اصلاح طراحی در چارچوب اسکوپ",
        "تأیید کتبی/پیامی طرح قبل از شروع پیاده سازی",
    ]:
        w.bullet(item)
    w.subheading("فاز 2 - پیاده سازی (روز 9 تا 24)")
    for item in [
        "پیاده سازی Native اندروید صفحات و جریان ثبت/پیگیری گارانتی",
        "پیاده سازی بک اند/API و پنل ادمین وب",
        "آپلود فاکتور از دوربین/گالری، کد پیگیری، و خروجی Excel/CSV در ادمین",
        "استقرار بک اند روی زیرساخت کارفرما و داده نمونه",
        "تحویل نسخه آزمایشی APK برای بازخورد کارفرما",
    ]:
        w.bullet(item)
    w.subheading("فاز 3 - تست، انتشار و تحویل (روز 25 تا 30)")
    for item in [
        "تست روی حداقل 2 دستگاه اندروید واقعی (نسخه های متفاوت در حد متعارف)",
        "رفع ایرادات مشخص شده در محدوده قرارداد",
        "آماده‌سازی APK/AAB نهایی و همراهی فنی یک نوبت بارگذاری فروشگاه (در صورت درخواست)",
        "تحویل سورس، دسترسی ها، آموزش ادمین (حداکثر 75 دقیقه) و صورت جلسه تحویل",
    ]:
        w.bullet(item)

    w.heading("ماده 5 - تعهدات پیمانکار")
    for item in [
        "اجرای موضوع قرارداد مطابق محدوده و زمان بندی توافق شده با کیفیت حرفه ای متعارف فریلنسری",
        "ارائه گزارش پیشرفت در پایان هر فاز",
        "حفظ محرمانگی اطلاعات کارفرما، مشتریان و مدارک گارانتی",
        "تحویل سورس کد اپ اندروید، بک اند، پنل ادمین، کلیدهای امضای مورد توافق، و مستندات لازم پس از تسویه کامل",
        "رفع باگ های ناشی از عملکرد پروژه به مدت 30 روز پس از تحویل نهایی (طبق ماده 9)",
    ]:
        w.bullet(item)

    w.heading("ماده 6 - تعهدات کارفرما")
    for item in [
        "پرداخت به موقع اقساط طبق ماده 7",
        "تأمین دامنه، هاست/سرور، SSL حداکثر ظرف 5 روز پس از امضا",
        "تأمین لیست محصولات، مدت گارانتی، قوانین، لوگو و دارایی برند؛ بقیه موارد محتوایی با خود کارفرماست",
        "تأمین حساب توسعه دهنده فروشگاه اندروید و انجام مراحل احراز هویت انتشار",
        "اعلام بازخورد و تأیید هر فاز حداکثر ظرف 48 ساعت کاری پس از تحویل آن فاز",
        "معرفی یک نفر به عنوان نماینده تصمیم گیر و در اختیار گذاشتن حداقل یک دستگاه اندروید برای تست در صورت نیاز",
        "در صورت تأخیر در تأمین محتوا یا دسترسی ها، زمان پروژه به همان میزان تمدید می شود",
    ]:
        w.bullet(item)

    w.heading("ماده 7 - مبلغ و نحوه پرداخت")
    w.para("مبلغ کل قرارداد برابر است با: ........................ ریال (به حروف: ....................................................).")
    w.para("نحوه پرداخت به شرح زیر است:")
    w.bullet("30% پیش پرداخت - همزمان با امضای قرارداد و قبل از شروع فاز 1")
    w.bullet("40% پرداخت میانی - پس از تأیید پایان فاز 2 (تحویل APK آزمایشی و پنل)")
    w.bullet("30% پرداخت نهایی - پس از تحویل نهایی، آموزش و بسته انتشار در فاز 3")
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
        "باگ ها و اشکالات ناشی از عملکرد اپ اندروید، بک اند و پنل ادمین در محدوده قرارداد را به صورت رایگان رفع کند."
    )
    w.para("موارد زیر مشمول پشتیبانی رایگان نیستند:")
    for item in [
        "تغییرات و توسعه ویژگی جدید یا نسخه iOS",
        "مشکلات ناشی از هاست، دامنه، سیاست فروشگاه های اپ، یا تغییرات شخص ثالث",
        "از دست رفتن داده به دلیل عدم پشتیبان گیری کارفرما پس از تحویل",
        "ورود یا ویرایش کاتالوگ محصولات و محتوای قوانین",
        "ناسازگاری با دستگاه ها/نسخه های اندروید خارج از حداقل توافق شده در بند 3-1",
    ]:
        w.bullet(item)
    w.para("پس از پایان دوره یک ماهه، پشتیبانی یا توسعه بیشتر با توافق و نرخ جداگانه انجام می شود.")

    w.heading("ماده 10 - تحویل، مالکیت و حقوق معنوی")
    for item in [
        "خروجی های تحویلی شامل: سورس کد اپ اندروید، سورس بک اند و پنل ادمین، فایل APK/AAB نهایی، دسترسی ادمین، دسترسی هاست/ریپازیتوری (در صورت وجود)، و راهنمای کوتاه مدیریت است.",
        "مالکیت حقوق مادی اثر و سورس کد، پس از پرداخت کامل مبلغ قرارداد، به کارفرما منتقل می شود.",
        "کلید امضای انتشار (keystore) طبق توافق طرفین تحویل یا در اختیار کارفرما قرار می گیرد؛ پس از تسویه کامل.",
        "پیمانکار مجاز است نسخه غیرمحرمانه پروژه را در نمونه کار خود ذکر کند؛ مگر کارفرما کتبا خلاف آن را اعلام کند.",
        "تا پیش از تسویه کامل، پیمانکار مالک سورس کد و حق عدم انتشار نسخه نهایی را دارد.",
    ]:
        w.bullet(item)

    w.heading("ماده 11 - محرمانگی")
    w.para(
        "طرفین متعهدند اطلاعات تجاری، دسترسی ها، داده های مشتریان، شماره سریال ها، مدارک گارانتی و کلیدهای امضا را محرمانه نگه دارند "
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
        "در صورت بروز حوادث غیرمترقبه خارج از اراده طرفین (از جمله قطع سراسری اینترنت، بیماری شدید، بلایای طبیعی، "
        "محدودیت ناگهانی فروشگاه های انتشار اندروید خارج از قصور طرفین) که مانع اجرای تعهدات شود، "
        "مهلت اجرا متناسب با مدت مانع تمدید می گردد و مسئولیتی بابت تأخیر ناشی از آن متوجه طرفین نیست."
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
        "پیوست های بعدی (لیست محصولات، قوانین گارانتی نهایی، مشخصات حداقل اندروید، برآورد درخواست تغییر) جزء لاینفک قرارداد محسوب می شوند.",
        "شروع عملیات اجرایی منوط به امضای قرارداد و واریز پیش پرداخت 30% است.",
    ]:
        w.bullet(item)

    w.blank(0.15 * cm)
    w.para("تاریخ تنظیم قرارداد: ....................     محل تنظیم: ....................")
    w.signature_block()
    w.blank(0.15 * cm)
    w.c.setFillColor(MUTED)
    w.c.setFont("Naskh", 8)
    w.ensure_space(0.4 * cm)
    w.c.drawCentredString(
        PAGE_W / 2,
        w.y,
        rtl("پیوست پیشنهادی: چک لیست محصولات، حساب فروشگاه اندروید، دامنه و دسترسی هاست"),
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
    out = out_dir / "contract-warranty-registration-app-freelance.pdf"
    pages = build_pdf(out)
    art = art_dir / out.name
    art.write_bytes(out.read_bytes())
    print(f"Generated {out} ({pages} pages)")
    print(f"Artifact: {art}")
