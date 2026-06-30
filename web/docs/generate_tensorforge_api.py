#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
import html
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle, PageBreak


BASE_DIR = Path(__file__).resolve().parent
DOCX_PATH = BASE_DIR / "TensorForgeAPI.docx"
PDF_PATH = BASE_DIR / "TensorForgeAPI.pdf"
MD_PATH = BASE_DIR / "TensorForgeAPI.md"
OPENAPI_YAML_PATH = BASE_DIR / "openapi.yaml"
OPENAPI_JSON_PATH = BASE_DIR / "openapi.json"
EXPORT_PATH = BASE_DIR / "API_EXPORT.md"
DELIVERY_DIR = Path.home() / "Desktop" / "TensorForge_Teslim"
DELIVERY_PDF = DELIVERY_DIR / "TensorForgeAPI.pdf"

TITLE = "TensorForge"
SUBTITLE = "Backend API Dokümantasyonu"
COURSE = "YMH354 Web Tasarım ve Programlama"


@dataclass
class Endpoint:
    group: str
    method: str
    path: str
    auth: str
    summary: str
    request: dict[str, Any] | None = None
    response: dict[str, Any] | None = None
    description: str = ""


def json_str(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


def yaml_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value)
    if not text:
        return '""'
    if re.search(r"[:#{}\[\],&*?|\-<>=!%@`]", text) or text.strip() != text or "\n" in text:
        return json.dumps(text, ensure_ascii=False)
    return text


def dump_yaml(value: Any, indent: int = 0) -> str:
    pad = "  " * indent
    if isinstance(value, dict):
        lines: list[str] = []
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}{key}:")
                lines.append(dump_yaml(item, indent + 1))
            else:
                lines.append(f"{pad}{key}: {yaml_scalar(item)}")
        return "\n".join(lines)
    if isinstance(value, list):
        lines = []
        for item in value:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.append(dump_yaml(item, indent + 1))
            else:
                lines.append(f"{pad}- {yaml_scalar(item)}")
        return "\n".join(lines)
    return f"{pad}{yaml_scalar(value)}"


def set_cell_margins(cell, top=90, start=110, bottom=90, end=110):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for margin_name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tcMar.find(qn(f"w:{margin_name}"))
        if node is None:
            node = OxmlElement(f"w:{margin_name}")
            tcMar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)


def add_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("TensorForge Backend API Dokümantasyonu - ")
    run.font.name = "Times New Roman"
    run.font.size = Pt(9)
    add_page_number(p)


def add_docx_styles(doc: Document) -> None:
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(4)

    for name, size, color, bold in [
        ("Title", 24, RGBColor(31, 41, 55), True),
        ("Subtitle", 14, RGBColor(55, 65, 81), False),
        ("Heading 1", 14, RGBColor(30, 58, 138), True),
        ("Heading 2", 12.5, RGBColor(31, 41, 55), True),
        ("Heading 3", 11.5, RGBColor(31, 41, 55), True),
    ]:
        style = styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.color.rgb = color
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    if "Caption" not in styles:
        caption = styles.add_style("Caption", 1)
    else:
        caption = styles["Caption"]
    caption.font.name = "Times New Roman"
    caption.font.size = Pt(9)
    caption.font.italic = True
    caption.font.color.rgb = RGBColor(75, 85, 99)
    caption._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    caption.paragraph_format.space_before = Pt(2)
    caption.paragraph_format.space_after = Pt(6)

    if "CodeBlock" not in styles:
        code = styles.add_style("CodeBlock", 1)
    else:
        code = styles["CodeBlock"]
    code.font.name = "Courier New"
    code.font.size = Pt(9)
    code._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
    code.paragraph_format.space_after = Pt(2)
    code.paragraph_format.line_spacing = 1.0


def inline_to_docx_runs(paragraph, text: str):
    pattern = re.compile(r"(\*\*.+?\*\*|`.+?`)")
    for part in pattern.split(text):
        if not part:
            continue
        run = paragraph.add_run()
        if part.startswith("**") and part.endswith("**"):
            run.text = part[2:-2]
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run.text = part[1:-1]
            run.font.name = "Courier New"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        else:
            run.text = part
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def inline_to_rl(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', text)
    return text


def parse_table(lines: list[str], start: int) -> tuple[list[list[str]], int]:
    table_lines = []
    i = start
    while i < len(lines) and lines[i].startswith("|"):
        table_lines.append(lines[i].strip())
        i += 1
    rows = []
    for idx, row in enumerate(table_lines):
        cells = [c.strip() for c in row.strip("|").split("|")]
        if idx == 1 and all(re.fullmatch(r"[:\-\s]+", c or "") for c in cells):
            continue
        rows.append(cells)
    return rows, i


def strip_front_matter(md_text: str) -> str:
    marker = "[[PAGEBREAK]]"
    first = md_text.find(marker)
    if first == -1:
        return md_text
    second = md_text.find(marker, first + len(marker))
    if second == -1:
        return md_text[first + len(marker):]
    return md_text[second + len(marker):]


def build_markdown() -> tuple[str, list[Endpoint]]:
    endpoints = [
        Endpoint("Health", "GET", "/api/health", "Public", "Sistem sağlık durumu", description="MongoDB, AI, JWT ve tensor engine durumunu döndürür."),
        Endpoint("Auth", "POST", "/api/auth/register", "Public", "Kullanıcı kaydı", request={
            "name": "Emir Süha Baş",
            "email": "user@example.com",
            "password": "StrongPassword123",
        }),
        Endpoint("Auth", "POST", "/api/auth/login", "Public", "Kullanıcı girişi", request={
            "email": "user@example.com",
            "password": "StrongPassword123",
        }),
        Endpoint("Auth", "POST", "/api/auth/logout", "JWT", "Oturum sonlandırma", description="Token istemci tarafında temizlenir."),
        Endpoint("Auth", "GET", "/api/auth/me", "JWT", "Geçerli kullanıcı bilgisi"),
        Endpoint("Calculation", "POST", "/api/calculations", "JWT", "Tensor hesaplama oluşturma", request={
            "title": "Minkowski calculation",
            "dimension": 4,
            "coordinates": ["t", "x", "y", "z"],
            "metricMatrix": [
                ["-1", "0", "0", "0"],
                ["0", "1", "0", "0"],
                ["0", "0", "1", "0"],
                ["0", "0", "0", "1"],
            ],
            "selectedOutputs": ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "einstein", "geodesic"],
            "simplify": True,
        }),
        Endpoint("Calculation", "GET", "/api/calculations", "JWT", "Kullanıcının hesaplama listesi"),
        Endpoint("Calculation", "GET", "/api/calculations/{id}", "JWT", "Hesaplama detayı"),
        Endpoint("Calculation", "DELETE", "/api/calculations/{id}", "JWT", "Hesaplama silme"),
        Endpoint("Dashboard", "GET", "/api/dashboard/stats", "JWT", "Kullanıcı dashboard özeti"),
        Endpoint("AI", "POST", "/api/ai/explain", "JWT", "Hesaplama açıklaması", request={"calculationId": "<CALCULATION_ID>", "level": "student"}),
        Endpoint("AI", "POST", "/api/ai/validate-input", "JWT", "Metrik girdi kontrolü", request={
            "dimension": 4,
            "coordinates": ["t", "x", "y", "z"],
            "metricMatrix": [["-1", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "0", "1", "0"], ["0", "0", "0", "1"]],
        }),
        Endpoint("AI", "POST", "/api/ai/suggest-metric", "JWT", "Metrik önerisi", request={"topic": "4D Minkowski", "dimension": 4, "language": "tr"}),
        Endpoint("AI", "POST", "/api/ai/report-summary", "JWT", "Akademik özet üretimi", request={"calculationId": "<CALCULATION_ID>"}),
        Endpoint("Admin", "GET", "/api/admin/stats", "Admin", "Yönetici istatistikleri"),
        Endpoint("Admin", "GET", "/api/admin/users", "Admin", "Kullanıcı listesi"),
        Endpoint("Admin", "GET", "/api/admin/calculations", "Admin", "Sistem genelinde hesaplamalar"),
        Endpoint("Admin", "GET", "/api/admin/ai-interactions", "Admin", "AI kayıtları"),
        Endpoint("Admin", "GET", "/api/admin/system", "Admin", "Sistem durumu"),
        Endpoint("Admin", "PATCH", "/api/admin/users/{id}/role", "Admin", "Kullanıcı rol güncelleme", request={"role": "admin"}),
        Endpoint("Admin", "DELETE", "/api/admin/calculations/{id}", "Admin", "Hesaplama silme"),
    ]

    md: list[str] = []

    def h(level: int, text: str) -> None:
        md.append(f"{'#' * level} {text}")
        md.append("")

    def p(text: str) -> None:
        md.append(text)
        md.append("")

    def table(headers: list[str], rows: list[list[str]]) -> None:
        md.append("| " + " | ".join(headers) + " |")
        md.append("|" + "|".join(["---"] * len(headers)) + "|")
        for row in rows:
            md.append("| " + " | ".join(row) + " |")
        md.append("")

    def codeblock(text: str, lang: str = "bash") -> None:
        md.append(f"```{lang}")
        md.append(text.rstrip())
        md.append("```")
        md.append("")

    # Cover page in markdown
    h(1, TITLE)
    h(2, SUBTITLE)
    p(f"**Ders:** {COURSE}  ")
    p("**Teslim Türü:** Final Projesi API Dokümanı  ")
    p("**Öğrenci Adı Soyadı:** [Öğrenci Adı Soyadı]  ")
    p("**Tarih:** [Teslim Tarihi]  ")
    p("**GitHub:** [GitHub Bağlantısı]  ")
    p("[[PAGEBREAK]]")

    h(2, "İçindekiler")
    p("İçindekiler Word üzerinden güncellenmelidir.")
    h(2, "Şekiller Listesi")
    p("Şekiller Listesi Word üzerinden güncellenmelidir.")
    h(2, "Tablolar Listesi")
    p("Tablolar Listesi Word üzerinden güncellenmelidir.")
    p("[[PAGEBREAK]]")

    h(2, "1. Dokümanın Amacı")
    p("Bu doküman, TensorForge uygulamasının Express tabanlı backend REST API yapısını resmi ve teknik biçimde tanımlamaktadır. Doküman; uç noktaların amaçlarını, erişim gereksinimlerini, istemci tarafında kullanılan akışları, güvenlik katmanlarını ve veri modellerini açıklamaktadır.")

    h(2, "2. Genel API Mimarisi")
    p("TensorForge mimarisinde React frontend, REST API üzerinden Express backend ile iletişim kurmaktadır. Backend katmanı MongoDB Atlas ile kalıcı verileri yönetmekte, Python tensor engine üzerinden sembolik hesaplamaları başlatmakta ve Gemini API çağrılarını yalnızca sunucu tarafında yürütmektedir. JWT mekanizması korumalı rotalarda, rol tabanlı yetkilendirme ise yönetici uçlarında kullanılmaktadır.")

    h(2, "3. Base URL Bilgisi")
    p("Yerel geliştirme ortamında frontend `http://localhost:5173`, backend `http://localhost:5010` ve API taban yolu `http://localhost:5010/api` adresinde çalışmaktadır. Yayın ortamında bu adresler dağıtım sağlayıcısına göre değişebilir.")

    h(2, "4. Kimlik Doğrulama")
    p("Korumalı uçlar Authorization başlığı altında Bearer token beklemektedir. Token, kullanıcı giriş veya kayıt işlemi sonrasında döndürülür ve istemci tarafında saklanır. Yönetici uçları, JWT doğrulamasına ek olarak `admin` rolü kontrolü gerektirir.")
    codeblock("Authorization: Bearer <JWT_TOKEN>")

    h(2, "5. Standart Yanıt Yapısı")
    p("Başarılı işlemler çoğunlukla `success: true` alanını içeren JSON nesnesi ile döndürülmektedir. Hatalı işlemlerde `success: false` alanı ve açıklayıcı bir `message` alanı kullanılmaktadır. Bazı uçlarda ayrıca `details`, `code` veya `mode` gibi ek alanlar yer almaktadır.")
    codeblock(json_str({"success": True, "message": "İşlem başarılı", "data": {}}), "json")
    codeblock(json_str({"success": False, "message": "Hata mesajı"}), "json")

    h(2, "6. Endpoint Özet Tablosu")
    table(["Grup", "Method", "Endpoint", "Açıklama", "Yetki"], [[e.group, e.method, e.path, e.summary, e.auth] for e in endpoints])

    h(2, "7. Health API")
    h(3, "GET /api/health")
    p("Sistem sağlık durumunu, ortam bilgisini, veritabanı modunu ve AI yapılandırmasını döndürür. Uç nokta public olup geliştirme, sağlık kontrolü ve ön yüz durum göstergeleri tarafından kullanılmaktadır.")
    codeblock(json_str({
        "success": True,
        "status": "ok",
        "service": "TensorForge API",
        "environment": "development",
        "database": {
            "mode": "mongodb",
            "connected": True,
            "configured": True,
            "status": "connected",
        },
        "ai": {
            "provider": "gemini",
            "model": "gemini-1.5-flash",
            "configured": True,
        },
        "jwt": {"configured": True},
        "tensorEngine": {"configured": True},
    }), "json")
    codeblock("curl http://localhost:5010/api/health")

    h(2, "8. Auth API")
    p("Kimlik doğrulama grubu kullanıcı kaydı, giriş, çıkış ve geçerli kullanıcı bilgisini içerir.")
    for ep in endpoints[1:5]:
        h(3, f"{ep.method} {ep.path}")
        p(ep.description or "")
        if ep.request is not None:
            p("İstek gövdesi örneği:")
            codeblock(json_str(ep.request), "json")
        if ep.path == "/api/auth/logout":
            p("Çıkış uç noktası token iptal etmez; istemci tarafında token silinir.")
        if ep.path == "/api/auth/me":
            p("Bu uç nokta JWT Bearer token gerektirir.")
        if ep.path in ("/api/auth/register", "/api/auth/login"):
            p("Bu uç nokta public olup JWT gerektirmez.")
            p("Başarılı yanıt örneği:")
            codeblock(json_str({
                "token": "<JWT_TOKEN>",
                "user": {
                    "id": "<USER_ID>",
                    "name": "Emir Süha Baş",
                    "email": "user@example.com",
                    "role": "user",
                },
            }), "json")
        elif ep.path == "/api/auth/logout":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({"message": "Logged out. Remove the token on the client."}), "json")
        elif ep.path == "/api/auth/me":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({
                "user": {
                    "id": "<USER_ID>",
                    "name": "Emir Süha Baş",
                    "email": "user@example.com",
                    "role": "user",
                }
            }), "json")

    h(2, "9. Calculation API")
    p("Hesaplama uçları, Python tensor engine üzerinden sembolik matematik sonuçlarını üretmekte ve ardından MongoDB'ye kayıt oluşturmaktadır.")
    for ep in endpoints[5:9]:
        h(3, f"{ep.method} {ep.path}")
        p("Yetki gereksinimi: JWT gerekir.")
        if ep.path == "/api/calculations" and ep.method == "POST":
            p("İstek gövdesi örneği:")
            codeblock(json_str(ep.request), "json")
            p("Yanıt, oluşturulan hesaplama kaydını ve engine çıktısını içerir. Bellek demo modunda `mode: \"memory\"` alanı da döner.")
            codeblock(json_str({
                "calculation": {
                    "id": "<CALCULATION_ID>",
                    "title": "Minkowski calculation",
                    "dimension": 4,
                    "coordinates": ["t", "x", "y", "z"],
                    "selectedOutputs": ["inverseMetric", "christoffel", "ricciScalar"],
                    "status": "success",
                },
                "engine": {"status": "success", "metadata": {"calculationTimeMs": 42, "nonZeroComponents": 0}},
            }), "json")
        elif ep.path == "/api/calculations":
            p("İstemci tarafı geçmiş ekranı için kullanılır.")
            codeblock(json_str({"calculations": [], "mode": "mongodb"}), "json")
        elif ep.path == "/api/calculations/{id}" and ep.method == "GET":
            codeblock(json_str({"calculation": {"id": "<CALCULATION_ID>", "title": "Minkowski calculation"}}), "json")
        elif ep.path == "/api/calculations/{id}" and ep.method == "DELETE":
            codeblock(json_str({"message": "Calculation deleted."}), "json")

    h(2, "10. Dashboard API")
    h(3, "GET /api/dashboard/stats")
    p("Dashboard istatistikleri, kullanıcının kendi hesaplama ve AI kayıtları üzerinden dinamik olarak hesaplanmaktadır. Sabit grafik verisi kullanılmamaktadır.")
    p("Başarılı yanıt örneği:")
    codeblock(json_str({
        "dataMode": "mongodb",
        "totalCalculations": 3,
        "avgCalculationTime": 128,
        "aiExplanationCount": 1,
        "aiStats": {
            "totalAIInteractions": 2,
            "explanationCount": 1,
            "validationCount": 1,
            "suggestionCount": 0,
            "reportSummaryCount": 0,
            "latestAIInteractionDate": "2026-05-29T12:00:00.000Z",
            "mostUsedAIFeature": "explain",
        },
        "outputDistribution": [{"name": "christoffel", "value": 3}],
        "dimensionDistribution": [{"name": "4D", "value": 2}],
        "statusRatio": [{"name": "success", "value": 3}],
        "recentCalculations": [],
    }), "json")

    h(2, "11. AI API")
    p("AI uçları yalnızca backend üzerinden çalışır. Frontend, Gemini veya OpenAI anahtarlarına doğrudan erişmez. AI işlemleri sonuç açıklama, girdi doğrulama, metrik önerisi ve rapor özeti üretimi için kullanılır.")
    for ep in endpoints[10:14]:
        h(3, f"{ep.method} {ep.path}")
        p("Yetki gereksinimi: JWT gerekir.")
        if ep.request is not None:
            p("İstek gövdesi örneği:")
            codeblock(json_str(ep.request), "json")
        if ep.path == "/api/ai/explain":
            codeblock(json_str({
                "success": True,
                "data": {
                    "summary": "Ricci tensörü sıfırdır ve bu durum uygun varsayımlar altında vakum çözümlerle uyumlu olabilir.",
                    "interpretation": "Sembolik motor çıktısı eğitsel dille yorumlanmıştır.",
                    "importantComponents": ["Ricci tensörü", "Ricci skaleri"],
                    "physicalMeaning": "Çıktı, eğrilik bileşenlerinin fiziksel yorumunu destekler.",
                    "warnings": ["AI yorumu sembolik doğrulamanın yerini almaz."],
                    "latexFriendlyExplanation": "Ricci tensörü için ...",
                },
            }), "json")
        elif ep.path == "/api/ai/validate-input":
            codeblock(json_str({
                "success": True,
                "data": {
                    "isLikelyValid": True,
                    "issues": [],
                    "suggestions": [],
                    "detectedMetricType": "Minkowski metric",
                    "coordinateNotes": "t, x, y, z koordinatları 4 boyutlu giriş için kullanılıyor.",
                    "symmetryCheck": "Metrik simetrik görünüyor.",
                },
            }), "json")
        elif ep.path == "/api/ai/suggest-metric":
            codeblock(json_str({
                "success": True,
                "data": {
                    "title": "4D Minkowski Metriği",
                    "dimension": 4,
                    "coordinates": ["t", "x", "y", "z"],
                    "metricMatrix": [["-1", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "0", "1", "0"], ["0", "0", "0", "1"]],
                    "description": "Düz uzay-zaman için standart Minkowski metriği.",
                    "assumptions": ["c = 1 birimi kullanılmıştır."],
                    "recommendedOutputs": ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "einstein", "geodesic"],
                }
            }), "json")
        elif ep.path == "/api/ai/report-summary":
            codeblock(json_str({
                "success": True,
                "data": {
                    "title": "Tensor hesaplama özeti",
                    "shortSummary": "Kısa akademik özet.",
                    "method": "Python tensor engine ve backend AI servisi birlikte kullanılmıştır.",
                    "results": "Hesaplama sonuçları özetlenmiştir.",
                    "interpretation": "Rapor metnine eklenebilir yorum.",
                    "possibleUseInReport": "Yöntem ve bulgular bölümünde kullanılabilir.",
                },
            }), "json")

    h(2, "12. Admin API")
    p("Yönetici uçları JWT doğrulamasına ek olarak admin rolü kontrolü gerektirir. Normal kullanıcılar bu uçlara erişemediğinde 403 Forbidden yanıtı döner.")
    for ep in endpoints[14:]:
        h(3, f"{ep.method} {ep.path}")
        p("Yetki gereksinimi: Admin.")
        if ep.request is not None:
            p("İstek gövdesi örneği:")
            codeblock(json_str(ep.request), "json")
        if ep.path == "/api/admin/stats":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({
                "success": True,
                "data": {
                    "totalUsers": 8,
                    "totalCalculations": 44,
                    "totalAIInteractions": 9,
                    "successfulCalculations": 39,
                    "failedCalculations": 5,
                    "latestUsers": [],
                    "latestCalculations": [],
                    "calculationsByDimension": [],
                    "aiUsageByType": [],
                    "database": {"mode": "mongodb", "connected": True},
                    "ai": {"provider": "gemini", "configured": True},
                    "tensorEngine": {"configured": True},
                    "statusRatio": [],
                },
            }), "json")
        elif ep.path == "/api/admin/users":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({"success": True, "data": [], "page": 1, "limit": 25, "total": 0}), "json")
        elif ep.path == "/api/admin/calculations":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({"success": True, "data": [], "page": 1, "limit": 25, "total": 0}), "json")
        elif ep.path == "/api/admin/ai-interactions":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({"success": True, "data": [], "message": "AI etkileşim modeli bulunamadı veya henüz kayıt yok."}), "json")
        elif ep.path == "/api/admin/system":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({
                "success": True,
                "data": {
                    "databaseMode": "mongodb",
                    "databaseConnected": True,
                    "aiConfigured": True,
                    "jwtConfigured": True,
                    "tensorEngineConfigured": True,
                    "nodeEnvironment": "development",
                    "uptime": 1234.56,
                },
            }), "json")
        elif ep.path == "/api/admin/users/{id}/role":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({"success": True, "user": {"id": "<USER_ID>", "name": "Example User", "email": "user@example.com", "role": "admin"}}), "json")
        elif ep.path == "/api/admin/calculations/{id}":
            p("Başarılı yanıt örneği:")
            codeblock(json_str({"success": True, "message": "Hesaplama silindi."}), "json")

    h(2, "13. Veri Modelleri")
    p("TensorForge uygulamasında MongoDB üzerinde saklanan temel koleksiyonlar aşağıda özetlenmiştir.")
    table(
        ["Model", "Temel Alanlar", "Açıklama"],
        [
            ["User", "name, email, passwordHash, role", "Kullanıcı hesabı ve rol bilgisi."],
            ["Calculation", "userId, title, dimension, coordinates, metricMatrix, selectedOutputs, results, status, calculationTimeMs", "Tensor hesaplama kaydı."],
            ["AIInteraction", "userId, calculationId, type, provider, model, promptPreview, response, status", "AI etkileşim kaydı."],
            ["AIExplanation", "userId, calculationId, type, prompt, response, provider", "Yardımcı şema / arşiv amaçlı model."],
        ],
    )

    h(2, "14. Hata Kodları")
    table(
        ["Status Code", "Anlamı", "Örnek Senaryo"],
        [
            ["200", "İşlem başarılı", "İstek doğru işlendi."],
            ["201", "Kaynak oluşturuldu", "Kayıt veya hesaplama başarılı."],
            ["400", "Hatalı istek", "Doğrulama başarısız."],
            ["401", "Yetkilendirme gerekli", "Token eksik veya geçersiz."],
            ["403", "Erişim reddedildi", "Admin rolü yok."],
            ["404", "Kaynak bulunamadı", "Hesaplama veya kullanıcı bulunamadı."],
            ["500", "Sunucu hatası", "Beklenmeyen çalışma zamanı hatası."],
            ["503", "AI servisi yapılandırılmamış", "Gemini/OpenAI anahtarı yok."],
            ["504", "AI zaman aşımı", "AI yanıtı süresi aşıldı."],
        ],
    )

    h(2, "15. Örnek API Kullanım Senaryosu")
    p("Aşağıdaki örnek akış, uç noktaların birlikte nasıl kullanıldığını göstermektedir.")
    codeblock("""# 1. Kullanıcı girişi
curl -X POST http://localhost:5010/api/auth/login \\
  -H "Content-Type: application/json" \\
  -d '{
    "email": "user@example.com",
    "password": "StrongPassword123"
  }'

# 2. Token ile hesaplama oluşturma
curl -X POST http://localhost:5010/api/calculations \\
  -H "Authorization: Bearer <JWT_TOKEN>" \\
  -H "Content-Type: application/json" \\
  -d '{
    "title": "Minkowski calculation",
    "dimension": 4,
    "coordinates": ["t", "x", "y", "z"],
    "metricMatrix": [["-1","0","0","0"],["0","1","0","0"],["0","0","1","0"],["0","0","0","1"]],
    "selectedOutputs": ["inverseMetric","christoffel","ricciScalar","einstein","geodesic"]
  }'

# 3. AI ile açıklama alma
curl -X POST http://localhost:5010/api/ai/explain \\
  -H "Authorization: Bearer <JWT_TOKEN>" \\
  -H "Content-Type: application/json" \\
  -d '{ "calculationId": "<CALCULATION_ID>", "level": "student" }'

# 4. Dashboard verisini çekme
curl http://localhost:5010/api/dashboard/stats \\
  -H "Authorization: Bearer <JWT_TOKEN>"

# 5. Admin sistem durumunu görüntüleme
curl http://localhost:5010/api/admin/system \\
  -H "Authorization: Bearer <JWT_TOKEN>"
""", "bash")

    h(2, "16. OpenAPI Dokümantasyonu")
    p("Aşağıdaki bölüm, OpenAPI biçiminde makine tarafından okunabilir API tanımı üretmek için kullanılmıştır. `openapi.yaml` ve `openapi.json` dosyaları aynı kaynaktan oluşturulmuştur.")

    h(2, "17. Sonuç")
    p("TensorForge backend API yapısı; kullanıcı kimlik doğrulama, tensor hesaplama yönetimi, dinamik dashboard verileri, backend taraflı AI entegrasyonu, yönetici işlemleri ve sağlık izleme bileşenlerini bir araya getirmektedir.")

    return "\n".join(md), endpoints


def build_openapi(endpoints: list[Endpoint]) -> dict[str, Any]:
    def resp(description: str, schema_name: str | None = None) -> dict[str, Any]:
        result = {"description": description}
        if schema_name:
            result["content"] = {"application/json": {"schema": {"$ref": f"#/components/schemas/{schema_name}"}}}
        return result

    def op(method: str, endpoint: Endpoint, schema: str | None = None, req_schema: str | None = None, tags: list[str] | None = None, security: bool = False, responses: dict[str, Any] | None = None):
        obj: dict[str, Any] = {
            "tags": tags or [endpoint.group],
            "summary": endpoint.summary,
            "responses": responses or {"200": resp("Başarılı işlem", schema)},
        }
        if endpoint.description:
            obj["description"] = endpoint.description
        if security:
            obj["security"] = [{"BearerAuth": []}]
        if req_schema:
            obj["requestBody"] = {
                "required": True,
                "content": {"application/json": {"schema": {"$ref": f"#/components/schemas/{req_schema}"}}},
            }
        return obj

    schemas = {
        "HealthResponse": {
            "type": "object",
            "properties": {
                "success": {"type": "boolean"},
                "status": {"type": "string"},
                "service": {"type": "string"},
                "environment": {"type": "string"},
                "database": {"type": "object"},
                "ai": {"type": "object"},
                "jwt": {"type": "object"},
                "tensorEngine": {"type": "object"},
            },
        },
        "AuthRegisterRequest": {
            "type": "object",
            "required": ["name", "email", "password"],
            "properties": {
                "name": {"type": "string"},
                "email": {"type": "string", "format": "email"},
                "password": {"type": "string", "minLength": 6},
            },
        },
        "AuthLoginRequest": {
            "type": "object",
            "required": ["email", "password"],
            "properties": {
                "email": {"type": "string", "format": "email"},
                "password": {"type": "string"},
            },
        },
        "AuthUser": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
                "email": {"type": "string"},
                "role": {"type": "string", "enum": ["user", "admin"]},
            },
        },
        "AuthTokenResponse": {
            "type": "object",
            "properties": {
                "token": {"type": "string", "example": "<JWT_TOKEN>"},
                "user": {"$ref": "#/components/schemas/AuthUser"},
                "mode": {"type": "string"},
            },
        },
        "LogoutResponse": {"type": "object", "properties": {"message": {"type": "string"}}},
        "MeResponse": {"type": "object", "properties": {"user": {"$ref": "#/components/schemas/AuthUser"}}},
        "CalculationCreateRequest": {
            "type": "object",
            "required": ["dimension", "coordinates", "metricMatrix", "selectedOutputs"],
            "properties": {
                "title": {"type": "string"},
                "dimension": {"type": "integer", "minimum": 2, "maximum": 6},
                "coordinates": {"type": "array", "items": {"type": "string"}},
                "metricMatrix": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}},
                "selectedOutputs": {"type": "array", "items": {"type": "string"}},
                "simplify": {"type": "boolean"},
            },
        },
        "CalculationResult": {
            "type": "object",
            "properties": {
                "calculation": {"type": "object"},
                "engine": {"type": "object"},
                "mode": {"type": "string"},
            },
        },
        "CalculationsListResponse": {"type": "object", "properties": {"calculations": {"type": "array", "items": {"type": "object"}}, "mode": {"type": "string"}}},
        "CalculationDetailResponse": {"type": "object", "properties": {"calculation": {"type": "object"}, "mode": {"type": "string"}}},
        "GenericMessageResponse": {"type": "object", "properties": {"message": {"type": "string"}}},
        "DashboardStatsResponse": {"type": "object", "properties": {"dataMode": {"type": "string"}}},
        "AIExplainRequest": {
            "type": "object",
            "required": ["calculationId"],
            "properties": {"calculationId": {"type": "string"}, "level": {"type": "string"}},
        },
        "AIValidationRequest": {
            "type": "object",
            "required": ["dimension", "coordinates", "metricMatrix"],
            "properties": {
                "dimension": {"type": "integer"},
                "coordinates": {"type": "array", "items": {"type": "string"}},
                "metricMatrix": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}},
            },
        },
        "AISuggestMetricRequest": {
            "type": "object",
            "required": ["topic", "dimension"],
            "properties": {"topic": {"type": "string"}, "dimension": {"type": "integer"}, "language": {"type": "string"}},
        },
        "AIReportSummaryRequest": {
            "type": "object",
            "required": ["calculationId"],
            "properties": {"calculationId": {"type": "string"}},
        },
        "AIResponse": {"type": "object", "properties": {"success": {"type": "boolean"}, "data": {"type": "object"}}},
        "AdminStatsResponse": {"type": "object", "properties": {"success": {"type": "boolean"}, "data": {"type": "object"}}},
        "AdminUser": {"type": "object", "properties": {"id": {"type": "string"}, "name": {"type": "string"}, "email": {"type": "string"}, "role": {"type": "string"}}},
        "AdminCalculation": {"type": "object", "properties": {"id": {"type": "string"}, "title": {"type": "string"}, "dimension": {"type": "integer"}}},
        "AIInteractionLog": {"type": "object", "properties": {"id": {"type": "string"}, "type": {"type": "string"}, "provider": {"type": "string"}, "status": {"type": "string"}}},
        "SystemStatus": {"type": "object", "properties": {"databaseMode": {"type": "string"}, "databaseConnected": {"type": "boolean"}, "aiConfigured": {"type": "boolean"}, "jwtConfigured": {"type": "boolean"}, "tensorEngineConfigured": {"type": "boolean"}, "nodeEnvironment": {"type": "string"}, "uptime": {"type": "number"}}},
        "RoleUpdateRequest": {"type": "object", "required": ["role"], "properties": {"role": {"type": "string", "enum": ["user", "admin"]}}},
        "AdminUsersListResponse": {"type": "object", "properties": {"success": {"type": "boolean"}, "data": {"type": "array", "items": {"$ref": "#/components/schemas/AdminUser"}}}},
        "AdminCalculationsListResponse": {"type": "object", "properties": {"success": {"type": "boolean"}, "data": {"type": "array", "items": {"$ref": "#/components/schemas/AdminCalculation"}}}},
        "AIInteractionsListResponse": {"type": "object", "properties": {"success": {"type": "boolean"}, "data": {"type": "array", "items": {"$ref": "#/components/schemas/AIInteractionLog"}}}},
        "ErrorResponse": {"type": "object", "properties": {"success": {"type": "boolean"}, "message": {"type": "string"}, "code": {"type": "string"}}},
    }

    spec = {
        "openapi": "3.1.0",
        "info": {
            "title": "TensorForge Backend API",
            "version": "1.0.0",
            "description": "TensorForge uygulamasının Express tabanlı backend REST API dokümantasyonu.",
        },
        "servers": [
            {"url": "http://localhost:5010/api", "description": "Yerel geliştirme"},
        ],
        "tags": [
            {"name": "Health"},
            {"name": "Auth"},
            {"name": "Calculations"},
            {"name": "Dashboard"},
            {"name": "AI"},
            {"name": "Admin"},
        ],
        "components": {
            "securitySchemes": {"BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}},
            "schemas": schemas,
        },
        "paths": {
            "/health": {"get": op("get", endpoints[0], schema="HealthResponse", tags=["Health"])},
            "/auth/register": {"post": op("post", endpoints[1], schema="AuthTokenResponse", req_schema="AuthRegisterRequest", tags=["Auth"])},
            "/auth/login": {"post": op("post", endpoints[2], schema="AuthTokenResponse", req_schema="AuthLoginRequest", tags=["Auth"])},
            "/auth/logout": {"post": op("post", endpoints[3], schema="LogoutResponse", tags=["Auth"], security=True)},
            "/auth/me": {"get": op("get", endpoints[4], schema="MeResponse", tags=["Auth"], security=True)},
            "/calculations": {
                "post": op("post", endpoints[5], schema="CalculationResult", req_schema="CalculationCreateRequest", tags=["Calculations"], security=True),
                "get": op("get", endpoints[6], schema="CalculationsListResponse", tags=["Calculations"], security=True),
            },
            "/calculations/{id}": {
                "get": op("get", endpoints[7], schema="CalculationDetailResponse", tags=["Calculations"], security=True),
                "delete": op("delete", endpoints[8], schema="GenericMessageResponse", tags=["Calculations"], security=True),
            },
            "/dashboard/stats": {"get": op("get", endpoints[9], schema="DashboardStatsResponse", tags=["Dashboard"], security=True)},
            "/ai/explain": {"post": op("post", endpoints[10], schema="AIResponse", req_schema="AIExplainRequest", tags=["AI"], security=True)},
            "/ai/validate-input": {"post": op("post", endpoints[11], schema="AIResponse", req_schema="AIValidationRequest", tags=["AI"], security=True)},
            "/ai/suggest-metric": {"post": op("post", endpoints[12], schema="AIResponse", req_schema="AISuggestMetricRequest", tags=["AI"], security=True)},
            "/ai/report-summary": {"post": op("post", endpoints[13], schema="AIResponse", req_schema="AIReportSummaryRequest", tags=["AI"], security=True)},
            "/admin/stats": {"get": op("get", endpoints[14], schema="AdminStatsResponse", tags=["Admin"], security=True)},
            "/admin/users": {"get": op("get", endpoints[15], schema="AdminUsersListResponse", tags=["Admin"], security=True)},
            "/admin/calculations": {"get": op("get", endpoints[16], schema="AdminCalculationsListResponse", tags=["Admin"], security=True)},
            "/admin/ai-interactions": {"get": op("get", endpoints[17], schema="AIInteractionsListResponse", tags=["Admin"], security=True)},
            "/admin/system": {"get": op("get", endpoints[18], schema="SystemStatus", tags=["Admin"], security=True)},
            "/admin/users/{id}/role": {"patch": op("patch", endpoints[19], schema="AdminUser", req_schema="RoleUpdateRequest", tags=["Admin"], security=True)},
            "/admin/calculations/{id}": {"delete": op("delete", endpoints[20], schema="GenericMessageResponse", tags=["Admin"], security=True)},
        },
    }
    return spec


def markdown_response_example(obj: Any) -> str:
    return "```json\n" + json.dumps(obj, ensure_ascii=False, indent=2) + "\n```"


def write_markdown(md_text: str) -> None:
    MD_PATH.write_text(md_text, encoding="utf-8")


def write_openapi(spec: dict[str, Any]) -> None:
    try:
        import yaml  # type: ignore

        OPENAPI_YAML_PATH.write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True), encoding="utf-8")
    except Exception:
        # JSON is a valid YAML subset and is safer than a hand-rolled serializer.
        OPENAPI_YAML_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    OPENAPI_JSON_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")


def table_column_widths(rows: list[list[str]], total_width_cm: float = 16.0) -> list[float]:
    if not rows:
        return [total_width_cm]
    col_count = max(len(r) for r in rows)
    lengths = [0] * col_count
    for r in rows:
        for i in range(col_count):
            val = r[i] if i < len(r) else ""
            lengths[i] = max(lengths[i], len(val))
    if col_count == 5:
        weights = [1.1, 0.8, 4.2, 4.0, 1.2]
    elif col_count == 4:
        weights = [1.4, 4.0, 4.0, 2.6]
    else:
        weights = [max(0.8, min(5.0, l / 15 + 0.8)) for l in lengths]
    total = sum(weights)
    return [total_width_cm * w / total for w in weights]


def add_docx_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    cols = len(rows[0])
    tbl = doc.add_table(rows=0, cols=cols)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = table_column_widths(rows)
    for r_idx, row in enumerate(rows):
        cells = tbl.add_row().cells
        for c_idx in range(cols):
            cell = cells[c_idx]
            set_cell_margins(cell)
            cell.width = Cm(widths[c_idx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in (2, 3, 4) and r_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            run = p.add_run(row[c_idx] if c_idx < len(row) else "")
            run.font.name = "Times New Roman"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            run.font.size = Pt(9.5)
            if r_idx == 0:
                run.bold = True
                run.font.color.rgb = RGBColor(31, 41, 55)
                tcPr = cell._tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:fill"), "E5EEF8")
                tcPr.append(shd)
    doc.add_paragraph()


def set_pdf_fonts():
    font_paths = {
        "Times New Roman": "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "Times New Roman Bold": "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "Times New Roman Italic": "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf",
        "Times New Roman Bold Italic": "/System/Library/Fonts/Supplemental/Times New Roman Bold Italic.ttf",
    }
    for name, path in font_paths.items():
        if Path(path).exists() and name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, path))


def build_pdf_styles():
    set_pdf_fonts()
    styles = getSampleStyleSheet()
    body_font = "Times New Roman" if "Times New Roman" in pdfmetrics.getRegisteredFontNames() else "Times-Roman"
    bold_font = "Times New Roman Bold" if "Times New Roman Bold" in pdfmetrics.getRegisteredFontNames() else body_font
    italic_font = "Times New Roman Italic" if "Times New Roman Italic" in pdfmetrics.getRegisteredFontNames() else body_font
    styles.add(ParagraphStyle(name="TFBody", fontName=body_font, fontSize=11, leading=14, alignment=TA_JUSTIFY, spaceAfter=5))
    styles.add(ParagraphStyle(name="TFHeading1", fontName=bold_font, fontSize=14, leading=18, spaceBefore=10, spaceAfter=5, textColor=colors.HexColor("#1E3A8A"), keepWithNext=True))
    styles.add(ParagraphStyle(name="TFHeading2", fontName=bold_font, fontSize=12.5, leading=16, spaceBefore=7, spaceAfter=4, textColor=colors.HexColor("#1F2937"), keepWithNext=True))
    styles.add(ParagraphStyle(name="TFHeading3", fontName=bold_font, fontSize=11.5, leading=15, spaceBefore=5, spaceAfter=3, textColor=colors.HexColor("#1F2937"), keepWithNext=True))
    styles.add(ParagraphStyle(name="TFCaption", fontName=italic_font, fontSize=9, leading=11, spaceBefore=2, spaceAfter=6, textColor=colors.HexColor("#4B5563")))
    styles.add(ParagraphStyle(name="TFCode", fontName="Courier", fontSize=8.7, leading=10.5, backColor=colors.HexColor("#F3F4F6"), borderPadding=6, leftIndent=4, rightIndent=4, spaceAfter=5))
    styles.add(ParagraphStyle(name="TFCenter", fontName=body_font, fontSize=11, leading=14, alignment=TA_CENTER, spaceAfter=5))
    return styles


def build_docx(md_text: str) -> None:
    body_text = strip_front_matter(md_text)
    doc = Document()
    add_docx_styles(doc)
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(section, attr, Cm(2.54))
    add_footer(section)

    def add_title(text: str, style_name: str):
        p = doc.add_paragraph(style=style_name)
        p.paragraph_format.space_after = Pt(4)
        p.add_run(text)
        return p

    add_title(TITLE, "Title")
    add_title(SUBTITLE, "Subtitle")
    for line in [
        "Ders: " + COURSE,
        "Teslim Türü: Final Projesi API Dokümanı",
        "Öğrenci Adı Soyadı: [Öğrenci Adı Soyadı]",
        "Tarih: [Teslim Tarihi]",
        "GitHub: [GitHub Bağlantısı]",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(line)
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        run.font.size = Pt(11)

    doc.add_page_break()
    for heading in ["İçindekiler", "Şekiller Listesi", "Tablolar Listesi"]:
        p = doc.add_paragraph(style="Heading 1")
        p.add_run(heading)
        note = doc.add_paragraph()
        note.paragraph_format.left_indent = Cm(0.5)
        note.add_run(f"{heading} Word üzerinden güncellenmelidir.")
    doc.add_page_break()

    lines = body_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.strip() == "[[PAGEBREAK]]":
            doc.add_page_break()
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            style = {1: "Heading 1", 2: "Heading 2", 3: "Heading 3"}.get(level, "Heading 3")
            p = doc.add_paragraph(style=style)
            p.paragraph_format.space_before = Pt(8 if level == 1 else 5)
            p.paragraph_format.space_after = Pt(4)
            p.add_run(heading.group(2))
            i += 1
            continue
        if line.startswith("```"):
            lang = line.strip("`").strip()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            box = doc.add_table(rows=1, cols=1)
            cell = box.cell(0, 0)
            set_cell_margins(cell, 140, 140, 140, 140)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.style = doc.styles["CodeBlock"]
            p.paragraph_format.space_after = Pt(0)
            for idx, code_line in enumerate(code_lines or [""]):
                if idx > 0:
                    p = cell.add_paragraph()
                p.style = doc.styles["CodeBlock"]
                p.add_run(code_line)
            doc.add_paragraph()
            continue
        if line.startswith("|"):
            rows, i = parse_table(lines, i)
            add_docx_table(doc, rows)
            continue
        if line.startswith("- "):
            while i < len(lines) and lines[i].startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                p.add_run(lines[i][2:].strip())
                i += 1
            continue
        if re.match(r"^\d+\.\s+", line):
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                p = doc.add_paragraph(style="List Number")
                p.add_run(re.sub(r"^\d+\.\s+", "", lines[i]).strip())
                i += 1
            continue
        if line.startswith("**") and line.endswith("**") and ":**" not in line:
            p = doc.add_paragraph()
            r = p.add_run(line.strip("*"))
            r.bold = True
            i += 1
            continue
        if line.startswith("```json"):
            i += 1
            continue
        if line.startswith("```bash"):
            i += 1
            continue
        if line.startswith("[["):
            tbl = doc.add_table(rows=1, cols=1)
            cell = tbl.cell(0, 0)
            set_cell_margins(cell, 160, 160, 160, 160)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(line).italic = True
            i += 1
            continue
        p = doc.add_paragraph()
        inline_to_docx_runs(p, line)
        i += 1

    doc.save(DOCX_PATH)


def build_pdf(md_text: str) -> None:
    body_text = strip_front_matter(md_text)
    styles = build_pdf_styles()

    def para(text: str, style="TFBody"):
        return Paragraph(text, styles[style])

    story: list[Any] = []
    story.extend([
        Spacer(1, 1.2 * cm),
        para(f"<para alignment='center'><font name='Helvetica-Bold' size='24'>{html.escape(TITLE)}</font></para>", "TFBody"),
        Spacer(1, 0.15 * cm),
        para(f"<para alignment='center'><font name='Helvetica-Bold' size='16'>{html.escape(SUBTITLE)}</font></para>", "TFBody"),
        Spacer(1, 0.45 * cm),
    ])
    for line in [
        f"<b>Ders:</b> {html.escape(COURSE)}",
        "<b>Teslim Türü:</b> Final Projesi API Dokümanı",
        "<b>Öğrenci Adı Soyadı:</b> [Öğrenci Adı Soyadı]",
        "<b>Tarih:</b> [Teslim Tarihi]",
        "<b>GitHub:</b> [GitHub Bağlantısı]",
    ]:
        story.append(Paragraph(line, styles["TFCenter"]))
    story.append(PageBreak())
    for heading in ["İçindekiler", "Şekiller Listesi", "Tablolar Listesi"]:
        story.append(Paragraph(heading, styles["TFHeading1"]))
        story.append(Paragraph(f"{heading} Word üzerinden güncellenmelidir.", styles["TFBody"]))
        story.append(Spacer(1, 0.2 * cm))
    story.append(PageBreak())

    lines = body_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.strip() == "[[PAGEBREAK]]":
            story.append(PageBreak())
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            style = {1: "TFHeading1", 2: "TFHeading2", 3: "TFHeading3"}.get(level, "TFHeading3")
            story.append(Paragraph(html.escape(heading.group(2)), styles[style]))
            i += 1
            continue
        if line.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            story.append(Preformatted("\n".join(code_lines), styles["TFCode"]))
            story.append(Spacer(1, 0.08 * cm))
            continue
        if line.startswith("|"):
            rows, i = parse_table(lines, i)
            data = []
            for r_idx, row in enumerate(rows):
                data.append([Paragraph(f"<b>{inline_to_rl(c)}</b>" if r_idx == 0 else inline_to_rl(c), styles["TFBody"]) for c in row])
            col_widths = [w * cm for w in table_column_widths(rows)]
            tbl = Table(data, colWidths=col_widths, repeatRows=1)
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E5EEF8")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(tbl)
            story.append(Spacer(1, 0.12 * cm))
            continue
        if line.startswith("- "):
            story.append(Paragraph(f"&bull; {inline_to_rl(line[2:].strip())}", styles["TFBody"]))
            i += 1
            continue
        if re.match(r"^\d+\.\s+", line):
            story.append(Paragraph(inline_to_rl(line), styles["TFBody"]))
            i += 1
            continue
        if line.startswith("[["):
            story.append(Table([[Paragraph(html.escape(line), styles["TFCenter"])]], colWidths=[16 * cm], style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("GRID", (0, 0), (-1, -1), 0.75, colors.HexColor("#94A3B8")),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ])))
            story.append(Spacer(1, 0.12 * cm))
            i += 1
            continue
        story.append(Paragraph(inline_to_rl(line), styles["TFBody"]))
        i += 1

    def page(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#4B5563"))
        canvas.drawRightString(A4[0] - 2.54 * cm, 1.5 * cm, f"Sayfa {doc.page}")
        canvas.drawString(2.54 * cm, 1.5 * cm, "TensorForge Backend API Dokümantasyonu")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=2.54 * cm,
        rightMargin=2.54 * cm,
        topMargin=2.54 * cm,
        bottomMargin=2.54 * cm,
        title="TensorForge API Dokümantasyonu",
        author="TensorForge",
    )
    doc.build(story, onFirstPage=page, onLaterPages=page)


def write_api_export_note() -> None:
    EXPORT_PATH.write_text(
        "# TensorForge API PDF Dışa Aktarım Notu\n\n"
        "Bu proje için oluşturulan teslim dosyası `TensorForgeAPI.pdf` adını taşır.\n\n"
        "Manuel dışa aktarma gerekirse:\n\n"
        "1. `docs/TensorForgeAPI.docx` dosyası Microsoft Word, LibreOffice Writer veya Google Docs ile açılır.\n"
        "2. Gerekiyorsa içindekiler tablosu Word üzerinden güncellenir.\n"
        "3. Kod blokları, tablolar ve yer tutucular son kez kontrol edilir.\n"
        "4. Dosya `TensorForgeAPI.pdf` adıyla dışa aktarılır.\n"
        "5. PDF dosyası `TensorForge_Teslim/` klasörüne kopyalanır.\n",
        encoding="utf-8",
    )


def main() -> None:
    md_text, endpoints = build_markdown()
    write_markdown(md_text)
    write_openapi(build_openapi(endpoints))
    build_docx(md_text)
    build_pdf(md_text)
    write_api_export_note()
    DELIVERY_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PDF_PATH, DELIVERY_PDF)
    print(f"Generated: {MD_PATH}")
    print(f"Generated: {DOCX_PATH}")
    print(f"Generated: {PDF_PATH}")
    print(f"Copied to: {DELIVERY_PDF}")


if __name__ == "__main__":
    main()
