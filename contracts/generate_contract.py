#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a Persian freelance cosmetics e-commerce website contract PDF."""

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
    """Normalize punctuation to glyphs available in Noto Naskh."""
    repl = {
        "—": "-",
        "–": "-",
        "«": '"',
        "»": '"',
        "…": "...",
        "٪": "%",
        "\u200c": "\u200c",  # keep ZWNJ
    }
    for a, b in repl.items():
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
    title = rtl("قرارداد طراحی و پیاده سازی فروشگاه اینترنتی محصولات آرایشی")
    c.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 0.75 * cm, title)
    c.setFont("Naskh", 8)
    # Avoid mixed bidi issues: draw Persian label and digits separately
    c.drawString(MARGIN_L, PAGE_H - 0.75 * cm, f"{page_num}/{total} ")
    c.drawString(MARGIN_L + c.stringWidth(f"{page_num}/{total} ", "Naskh", 8), PAGE_H - 0.75 * cm, rtl("صفحه"))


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
        self.path = path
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
        lines = []
        cur = ""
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
        max_w = CONTENT_W - indent
        for line in self._wrap(text, "Naskh", size, max_w):
            self.ensure_space(leading)
            self.c.drawRightString(PAGE_W - MARGIN_R - indent, self.y, rtl(line))
            self.y -= leading

    def bullet(self, text: str, size: float = 9.0, leading: float = 14.0):
        self.c.setFillColor(TEXT)
        self.c.setFont("Naskh", size)
        max_w = CONTENT_W - 0.55 * cm
        lines = self._wrap(text, "Naskh", size, max_w)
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
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("قرارداد طراحی و پیاده سازی فروشگاه اینترنتی"))
    w.y -= 0.5 * cm
    w.c.setFont("NaskhBold", 12)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("محصولات آرایشی و بهداشتی"))
    w.y -= 0.42 * cm
    w.c.setFillColor(MUTED)
    w.c.setFont("Naskh", 9)
    w.c.drawCentredString(PAGE_W / 2, w.y, rtl("نسخه فریلنسری - قابل تکمیل و امضا توسط طرفین"))
    w.y -= 0.5 * cm

    w.para(
        "این قرارداد بین طرفین زیر منعقد می گردد و پس از امضا برای طرفین لازم الاجرا است. "
        "هدف از این قرارداد، طراحی، پیاده سازی و تحویل یک فروشگاه اینترنتی کامل برای فروش محصولات آرایشی "
        "شامل بخش کاربری (فرانت)، بخش سرور (بک اند) و پنل مدیریت (ادمین) می باشد."
    )
    w.blank(0.12 * cm)

    w.heading("ماده 1 - طرفین قرارداد")
    w.subheading("1-1. کارفرما")
    w.field_row("نام و نام خانوادگی / نام شرکت")
    w.field_row("کد ملی / شناسه ملی")
    w.field_row("شماره تماس")
    w.field_row("نشانی")
    w.field_row("ایمیل")
    w.blank(0.08 * cm)
    w.subheading("1-2. پیمانکار (فریلنسر)")
    w.field_row("نام و نام خانوادگی")
    w.field_row("کد ملی")
    w.field_row("شماره تماس")
    w.field_row("نشانی")
    w.field_row("ایمیل")
    w.blank(0.08 * cm)
    w.para(
        'از این پس در این قرارداد، کارفرما و پیمانکار مجتمعا "طرفین" و منفردا "طرف" نامیده می شوند.'
    )

    w.heading("ماده 2 - موضوع قرارداد")
    w.para(
        "موضوع قرارداد عبارت است از طراحی رابط کاربری و تجربه کاربری، پیاده سازی فرانت اند و بک اند، "
        "توسعه پنل ادمین، اتصال درگاه پرداخت، راه اندازی فروشگاه اینترنتی محصولات آرایشی و بهداشتی، "
        "تست، آموزش اولیه مدیریت محتوا، و تحویل نهایی پروژه طبق محدوده کاری مندرج در این قرارداد."
    )

    w.heading("ماده 3 - محدوده کاری (اسکوپ دقیق)")
    w.para(
        "محدوده کاری این قرارداد دقیقا شامل موارد زیر است و هر مورد خارج از این فهرست، "
        "تنها با توافق کتبی و برآورد هزینه/زمان جداگانه اجرا می شود."
    )

    w.subheading("3-1. فهرست دقیق صفحات سمت کاربر (جمعا 18 صفحه/نما)")
    for item in [
        "1) صفحه اصلی: هیرو، دسته بندی های منتخب، محصولات پرفروش، پیشنهاد ویژه، بنرهای پروموشن",
        "2) صفحه لیست همه دسته بندی ها",
        "3) صفحه محصولات یک دسته بندی / زیر دسته",
        "4) صفحه لیست محصولات با جستجو و فیلتر (برند، بازه قیمت، موجودی، نوع پوست)",
        "5) صفحه جزئیات محصول: گالری تصویر، قیمت، موجودی، توضیحات، ترکیبات، افزودن به سبد، محصولات مرتبط",
        "6) صفحه سبد خرید: تغییر تعداد، حذف آیتم، نمایش جمع جزء و نهایی",
        "7) صفحه تسویه حساب: انتخاب/ثبت آدرس، روش ارسال، اعمال کد تخفیف، خلاصه سفارش",
        "8) صفحه پرداخت آنلاین و بازگشت از درگاه",
        "9) صفحه نتیجه پرداخت موفق",
        "10) صفحه نتیجه پرداخت ناموفق / لغو شده",
        "11) صفحه ثبت نام",
        "12) صفحه ورود",
        "13) صفحه بازیابی رمز عبور",
        "14) پنل کاربر - پروفایل و ویرایش اطلاعات",
        "15) پنل کاربر - مدیریت آدرس ها (افزودن/ویرایش/حذف)",
        "16) پنل کاربر - لیست سفارش ها و جزئیات/پیگیری سفارش",
        "17) صفحه علاقه مندی ها (Wishlist)",
        "18) صفحات محتوایی ثابت: درباره ما، تماس با ما، سوالات متداول، قوانین خرید، حریم خصوصی",
    ]:
        w.bullet(item)
    w.para(
        "همچنین ساختار پایه وبلاگ شامل 2 نما (لیست مقالات و صفحه تک مقاله)، صفحه 404، "
        "و حالت های خالی (سبد خالی، سفارش خالی، نتیجه جستجوی خالی) در محدوده است. "
        "تمام صفحات بالا باید واکنش گرا برای موبایل، تبلت و دسکتاپ باشند."
    )

    w.subheading("3-2. فهرست دقیق امکانات پنل ادمین")
    for item in [
        "داشبورد: تعداد سفارش ها، فروش دوره، تعداد محصولات، موجودی کم",
        "CRUD محصولات: عنوان، اسلاگ، توضیحات، قیمت، قیمت تخفیف دار، موجودی، برند، دسته، ویژگی پوست، وضعیت انتشار",
        "آپلود چند تصویر برای هر محصول و تعیین تصویر شاخص",
        "CRUD دسته بندی و زیر دسته بندی (حداقل 2 سطح)",
        "CRUD برندها",
        "مدیریت سفارش ها: مشاهده جزئیات، تغییر وضعیت (ثبت شده، در حال پردازش، ارسال شده، تحویل شده، لغو شده)",
        "صدور/نمایش فاکتور سفارش در پنل ادمین",
        "مدیریت کاربران و نقش ها: ادمین و اپراتور (حداقل 2 نقش)",
        "مدیریت کد تخفیف/کوپن: درصد یا مبلغ ثابت، سقف استفاده، تاریخ شروع و پایان، فعال/غیرفعال",
        "مدیریت بنر و بخش های قابل ویرایش صفحه اصلی (حداقل 3 جایگاه بنر)",
        "مدیریت صفحات محتوایی و مقالات وبلاگ (ایجاد/ویرایش/حذف/انتشار)",
        "گزارش پایه: لیست سفارش ها با فیلتر تاریخ و وضعیت، جمع فروش همان بازه",
    ]:
        w.bullet(item)

    w.subheading("3-3. امکانات فنی، بک اند و یکپارچه سازی")
    for item in [
        "احراز هویت کاربر و ادمین (ثبت نام، ورود، بازیابی رمز، خروج، کنترل دسترسی نقش ها)",
        "API یا منطق سرور برای محصولات، دسته ها، سبد، سفارش، پرداخت، کوپن و پنل ادمین",
        "اتصال یک درگاه پرداخت آنلاین ایرانی مورد توافق طرفین (حساب و کارمزد با کارفرما)",
        "ثبت سفارش و کاهش موجودی پس از پرداخت موفق",
        "یک روش ارسال با هزینه ثابت یا فرمول ساده مورد توافق",
        "اعلان وضعیت سفارش در پنل کاربر و ادمین (بدون الزام پیامک؛ پیامک در صورت نیاز هزینه جدا)",
        "بهینه سازی اولیه تصاویر هنگام آپلود (فشرده سازی پایه)",
        "سئوی پایه: title، meta description، اسلاگ یکتا، sitemap ساده، ساختار URL خوانا",
        "استقرار اولیه روی هاست/سرور معرفی شده توسط کارفرما و تحویل دسترسی ها",
        "امکان ورود گروهی محصولات از فایل Excel/CSV (ایمپورت) برای کاتالوگ حدود 500 محصولی کارفرما",
        "وارد کردن داده نمونه توسط پیمانکار برای تست و دمو: 30 محصول، 8 دسته، 5 برند، 3 بنر، 2 مقاله",
    ]:
        w.bullet(item)

    w.subheading("3-4. سقف ها، تقسیم کار محتوا و مفروضات (دقیق)")
    w.para(
        "با توجه به اینکه کاتالوگ فعلی کارفرما حدود 500 محصول است، تقسیم مسئولیت ورود محتوا "
        "به صورت قطعی به شرح زیر است و بقیه موارد محتوایی تماما با خود کارفرما می باشد."
    )
    for item in [
        "زبان سایت: فارسی (تک زبانه)؛ ارز: ریال ایران",
        "سهم پیمانکار: صرفا ورود حداکثر 30 محصول نمونه + راه اندازی ساختار نمونه دسته/برند/بنر/مقاله برای تست و آموزش",
        "سهم کارفرما: ورود یا ایمپورت باقی محصولات (حدود 470 محصول از 500) به همراه تصاویر، توضیحات، قیمت و موجودی واقعی",
        "بقیه موارد محتوایی نیز با خود کارفرماست؛ از جمله تکمیل همه محصولات باقی مانده، به روزرسانی موجودی، قیمت گذاری نهایی، تولید/آپلود عکس ها، متون صفحه درباره ما/تماس/قوانین، و محتوای وبلاگ واقعی",
        "پیمانکار قالب فایل Excel/CSV ایمپورت را تحویل می دهد؛ آماده سازی داده و اجرای ورود باقی محصولات با کارفرماست",
        "کارفرما فایل را حداکثر ظرف 7 روز پس از شروع فاز 2 آماده می کند؛ تأخیر در آن موجب تمدید زمان پروژه می شود",
        "پیمانکار یک جلسه راهنمای کوتاه ایمپورت/ورود محصول (حداکثر 45 دقیقه) برگزار می کند",
        "اگر کارفرما بخواهد پیمانکار بیش از 30 محصول نمونه را هم وارد کند، فقط با توافق جدا و هزینه به ازای هر محصول اضافه انجام می شود",
        "دامنه، هاست/سرور، SSL، ایمیل سازمانی و حساب درگاه پرداخت با کارفرما و حداکثر 5 روز پس از امضا تأمین می شود",
        "آموزش ادمین: یک جلسه آنلاین حداکثر 90 دقیقه + راهنمای کوتاه متنی",
    ]:
        w.bullet(item)

    w.subheading("3-5. خارج از محدوده (مگر با توافق و هزینه جداگانه)")
    for item in [
        "اپلیکیشن موبایل Native (iOS/Android) یا Progressive Web App پیشرفته",
        "سیستم چندفروشندگی / مارکت پلیس و پنل فروشنده",
        "انبارداری پیشرفته، حسابداری کامل، اتصال به سپیدار/هلو و نرم افزارهای ثالث پیچیده",
        "درگاه های پرداخت متعدد، کیف پول داخلی، پرداخت در محل، اقساط",
        "باشگاه مشتریان پیشرفته، امتیاز وفاداری، ارجاع دوستان، اعلان پوش",
        "پیامک، ایمیل مارکتینگ خودکار و اتصال به پنل های پیامکی (مگر توافق جدا)",
        "چندزبانه، چندارزی، و فروش بین المللی",
        "سئوی پیشرفته، تولید بک لینک، کمپین تبلیغاتی و تولید محتوای حرفه ای",
        "طراحی هویت بصری کامل برند (لوگو، پکیجینگ، راهنمای برند) فراتر از UI سایت",
        "عکاسی محصول، بازنویسی توضیحات بازاریابی، و پاکسازی کامل دیتای قدیمی",
        "ورود دستی یا ایمپورت عملیاتی بیش از 30 محصول نمونه توسط پیمانکار (مگر با نرخ توافقی به ازای هر محصول)",
        "هرگونه ورود محتوایی باقی مانده کاتالوگ 500 تایی؛ این موارد با خود کارفرماست",
    ]:
        w.bullet(item)

    w.heading("ماده 4 - فازبندی و زمان بندی")
    w.para(
        "مدت اجرای پروژه از تاریخ دریافت پیش پرداخت و تحویل اطلاعات اولیه و دسترسی های ضروری توسط کارفرما، "
        "جمعا 30 روز تقویمی (یک ماه) در نظر گرفته می شود؛ مگر آنکه تأخیر از سوی کارفرما "
        "(تأمین محتوا، دسترسی ها، تأیید طرح و پرداخت ها) رخ دهد که به همان میزان به زمان پروژه افزوده می شود."
    )
    w.blank(0.08 * cm)
    w.subheading("فاز 1 - طراحی (روز 1 تا 8)")
    for item in [
        "جلسه شروع کار و جمع آوری نیازمندی ها و نهایی کردن فهرست صفحات ماده 3",
        "طراحی UI/UX صفحات اصلی فروشگاه و نماهای کلیدی پنل ادمین (پروتوتایپ قابل تأیید)",
        "حداکثر 2 دور اصلاح طراحی در چارچوب اسکوپ",
        "تأیید کتبی/پیامی طرح توسط کارفرما قبل از شروع پیاده سازی",
    ]:
        w.bullet(item)
    w.subheading("فاز 2 - پیاده سازی (روز 9 تا 24)")
    for item in [
        "پیاده سازی فرانت اند تمام صفحات فهرست شده در بند 3-1",
        "پیاده سازی بک اند/API و پنل ادمین طبق بندهای 3-2 و 3-3",
        "اتصال درگاه پرداخت و تکمیل جریان سبد تا ثبت سفارش",
        "پیاده سازی ایمپورت Excel/CSV محصولات و تحویل قالب فایل به کارفرما",
        "وارد کردن 30 محصول نمونه و داده های نمونه دسته/برند/بنر/مقاله",
        "تحویل نسخه آزمایشی برای بازخورد کارفرما",
    ]:
        w.bullet(item)
    w.subheading("فاز 3 - تست و تحویل (روز 25 تا 30)")
    for item in [
        "تست عملکردی سناریوهای خرید، پرداخت، سفارش، کوپن و نقش های ادمین",
        "رفع ایرادات مشخص شده در محدوده قرارداد",
        "استقرار نسخه نهایی روی محیط اصلی و تحویل دسترسی ها",
        "آموزش آنلاین ادمین و راهنمای ورود/ایمپورت محصول (جمعا حداکثر 90 دقیقه) + راهنمای کوتاه متنی",
        "تأکید تحویل: 30 محصول نمونه توسط پیمانکار؛ بقیه موارد محتوایی و محصولات با خود کارفرماست",
        "صورت جلسه تحویل نهایی",
    ]:
        w.bullet(item)

    w.heading("ماده 5 - تعهدات پیمانکار")
    for item in [
        "اجرای موضوع قرارداد مطابق محدوده و زمان بندی توافق شده با کیفیت حرفه ای متعارف فریلنسری",
        "ارائه گزارش پیشرفت در پایان هر فاز",
        "حفظ محرمانگی اطلاعات کارفرما و کاربران",
        "تحویل سورس کد، دسترسی ها و مستندات لازم پس از تسویه کامل",
        "رفع باگ های ناشی از عملکرد پروژه به مدت 30 روز پس از تحویل نهایی (طبق ماده 9)",
    ]:
        w.bullet(item)

    w.heading("ماده 6 - تعهدات کارفرما")
    for item in [
        "پرداخت به موقع اقساط طبق ماده 7",
        "تأمین به موقع محتوا: لوگو، متن ها، تصاویر محصولات، اطلاعات تماس، قوانین کسب وکار",
        "ورود یا ایمپورت باقی محصولات کاتالوگ (حدود 470 از 500) و تکمیل همه داده های واقعی محصول؛ بقیه موارد محتوایی با خود کارفرماست",
        "آماده سازی فایل Excel/CSV طبق قالب پیمانکار حداکثر ظرف 7 روز پس از شروع فاز 2",
        "تهیه دامنه، هاست یا سرور، گواهی SSL، و حساب درگاه پرداخت به نام کارفرما حداکثر ظرف 5 روز پس از امضا",
        "اعلام بازخورد و تأیید هر فاز حداکثر ظرف 48 ساعت کاری پس از تحویل آن فاز",
        "معرفی یک نفر به عنوان نماینده تصمیم گیر برای جلوگیری از تأخیر در تأییدها",
        "در صورت تأخیر در تأمین محتوا، فایل محصولات یا دسترسی ها، زمان پروژه به همان میزان تمدید می شود",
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
    w.bullet(
        "در فاز طراحی، حداکثر 2 دور اصلاح رایگان در چارچوب طرح اولیه توافق شده انجام می شود."
    )
    w.bullet(
        "در فاز پیاده سازی و تحویل، اصلاحات جزئی ظاهری و باگ های عملکردی در محدوده قرارداد رایگان است."
    )
    w.bullet(
        "درخواست های خارج از محدوده ماده 3 (ویژگی جدید، تغییر اساسی ساختار، بازطراحی گسترده) "
        "به عنوان درخواست تغییر محسوب شده و پس از برآورد زمان و هزینه جداگانه اجرا می شود."
    )
    w.bullet(
        "عدم اعلام نظر کارفرما ظرف مهلت ماده 6 به منزله تأیید همان فاز تلقی می شود؛ مگر خلاف آن کتبا اعلام شود."
    )

    w.heading("ماده 9 - پشتیبانی و رفع باگ")
    w.para(
        "به مدت 1 ماه (30 روز تقویمی) از تاریخ تحویل نهایی و تسویه کامل، پیمانکار موظف است "
        "باگ ها و اشکالات ناشی از عملکرد پروژه در محدوده قرارداد را به صورت رایگان رفع کند."
    )
    w.para("موارد زیر مشمول پشتیبانی رایگان نیستند:")
    for item in [
        "تغییرات و توسعه ویژگی جدید",
        "مشکلات ناشی از هاست، دامنه، درگاه پرداخت، یا تغییرات انجام شده توسط شخص ثالث",
        "از دست رفتن داده به دلیل عدم پشتیبان گیری کارفرما پس از تحویل",
        "تولید یا ویرایش محتوای فروشگاهی",
    ]:
        w.bullet(item)
    w.para(
        "پس از پایان دوره یک ماهه، پشتیبانی یا توسعه بیشتر با توافق و نرخ جداگانه انجام می شود."
    )

    w.heading("ماده 10 - تحویل، مالکیت و حقوق معنوی")
    w.bullet(
        "خروجی های تحویلی شامل: سورس کد پروژه، دسترسی پنل ادمین، دسترسی هاست یا ریپازیتوری (در صورت وجود)، "
        "و راهنمای کوتاه مدیریت محتوا می باشد."
    )
    w.bullet(
        "مالکیت حقوق مادی اثر و سورس کد، پس از پرداخت کامل مبلغ قرارداد، به کارفرما منتقل می شود."
    )
    w.bullet(
        "پیمانکار مجاز است نسخه غیرمحرمانه از پروژه را در نمونه کار خود ذکر کند؛ "
        "مگر آنکه کارفرما کتبا خلاف آن را اعلام کند."
    )
    w.bullet(
        "تا پیش از تسویه کامل، پیمانکار مالک سورس کد و حق عدم انتشار نسخه نهایی را دارد."
    )

    w.heading("ماده 11 - محرمانگی")
    w.para(
        "طرفین متعهدند اطلاعات تجاری، دسترسی ها، داده های مشتریان، و جزئیات فنی رد و بدل شده در طول پروژه را "
        "محرمانه نگه دارند و بدون رضایت طرف مقابل در اختیار شخص ثالث قرار ندهند؛ "
        "مگر در موارد الزام قانونی."
    )

    w.heading("ماده 12 - فسخ و خاتمه")
    w.bullet(
        "در صورت نقض اساسی تعهدات توسط هر طرف و عدم رفع آن ظرف 7 روز پس از اخطار کتبی یا پیامکی یا ایمیلی، "
        "طرف دیگر حق فسخ دارد."
    )
    w.bullet(
        "در صورت فسخ از سوی کارفرما بدون قصور پیمانکار، مبالغ پرداخت شده بابت کارهای انجام شده تا آن تاریخ "
        "قابل استرداد نیست و هزینه کار انجام شده اما پرداخت نشده باید تسویه شود."
    )
    w.bullet(
        "در صورت فسخ به دلیل قصور پیمانکار، کارفرما حق دارد بخش متناسب با کار تحویل نشده را مطالبه کند؛ "
        "پس از تحویل خروجی های همان بخش."
    )

    w.heading("ماده 13 - قوه قاهره")
    w.para(
        "در صورت بروز حوادث غیرمترقبه خارج از اراده طرفین (از جمله قطع سراسری اینترنت، بیماری شدید، "
        "بلایای طبیعی) که مانع اجرای تعهدات شود، مهلت اجرا متناسب با مدت مانع تمدید می گردد "
        "و مسئولیتی بابت تأخیر ناشی از آن متوجه طرفین نیست."
    )

    w.heading("ماده 14 - حل اختلاف")
    w.para(
        "اختلافات ابتدا از طریق مذاکره دوستانه حل می شود. در صورت عدم توافق ظرف 14 روز، "
        "مراجع صالح قضایی محل اقامت پیمانکار صالح به رسیدگی خواهند بود؛ "
        "مگر آنکه طرفین بعدا بر داوری توافق کنند."
    )

    w.heading("ماده 15 - مواد متفرقه")
    w.bullet("این قرارداد در 15 ماده و در 2 نسخه با اعتبار یکسان تنظیم شده و هر طرف یک نسخه در اختیار دارد.")
    w.bullet("هرگونه تغییر فقط با توافق کتبی یا پیام مکتوب مورد تأیید طرفین معتبر است.")
    w.bullet("پیوست های بعدی (لیست صفحات تأییدشده، برآورد درخواست تغییر و مشابه) جزء لاینفک قرارداد محسوب می شوند.")
    w.bullet("شروع عملیات اجرایی منوط به امضای قرارداد و واریز پیش پرداخت 30% است.")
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
        rtl("پیوست پیشنهادی: چک لیست تحویل محتوا و دسترسی ها توسط کارفرما"),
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

    out = out_dir / "contract-cosmetics-ecommerce-freelance.pdf"
    pages = build_pdf(out)
    art = artifact_dir / "contract-cosmetics-ecommerce-freelance.pdf"
    art.write_bytes(out.read_bytes())

    # refresh previews
    import pymupdf

    preview = artifact_dir / "contract-preview"
    preview.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(out)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
        pix.save(str(preview / f"page-{i+1}.png"))
    print(f"Generated {out} ({pages} pages)")
    print(f"Artifact: {art}")
