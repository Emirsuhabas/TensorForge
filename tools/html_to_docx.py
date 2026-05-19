from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import html
import re
import sys
from PIL import Image


NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
DOC_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


class GDDParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = []
        self.stack = []
        self.text = []
        self.table = None
        self.row = None
        self.cell = None
        self.list_type = None
        self.current_heading_id = None
        self.current_toc_target = None

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attrs = dict(attrs)
        self.stack.append(tag)
        if tag == "div" and attrs.get("class") == "pagebreak":
            self.blocks.append(("pagebreak", ""))
        if tag == "img" and attrs.get("src"):
            self.blocks.append(("image", {"src": attrs["src"], "alt": attrs.get("alt", "")}))
        if tag in {"h1", "h2", "h3"}:
            self.current_heading_id = attrs.get("id")
        if tag == "tocitem":
            self.current_toc_target = attrs.get("target", "")
            self.text = []
        if tag in {"h1", "h2", "h3", "p", "pre", "li"}:
            self.text = []
        elif tag == "table":
            self.table = []
        elif tag == "tr":
            self.row = []
        elif tag in {"td", "th"}:
            self.text = []
        elif tag == "ul":
            self.list_type = "ul"
        elif tag == "ol":
            self.list_type = "ol"

    def handle_endtag(self, tag):
        tag = tag.lower()
        raw_text = "".join(self.text)
        text = self.clean(raw_text)
        if tag in {"h1", "h2", "h3"} and text:
            value = {"text": text, "id": self.current_heading_id} if self.current_heading_id else text
            self.blocks.append((tag, value))
            self.current_heading_id = None
        elif tag == "tocitem" and text:
            self.blocks.append(("tocitem", {"text": text, "target": self.current_toc_target}))
            self.current_toc_target = None
        elif tag == "p" and text:
            self.blocks.append(("p", text))
        elif tag == "pre" and raw_text.strip() and self.table is None:
            self.blocks.append(("pre", self.clean_pre(raw_text)))
        elif tag == "li" and text:
            self.blocks.append((self.list_type or "ul", text))
        elif tag in {"td", "th"}:
            if self.row is not None:
                cell_text = self.clean_pre(raw_text) if "\n" in raw_text else text
                self.row.append(cell_text)
        elif tag == "tr":
            if self.table is not None and self.row:
                self.table.append(self.row)
            self.row = None
            self.cell = None
        elif tag == "table":
            if self.table:
                self.blocks.append(("table", self.table))
            self.table = None
        elif tag in {"ul", "ol"}:
            self.list_type = None
        if self.stack:
            self.stack.pop()
        if tag in {"h1", "h2", "h3", "p", "li", "td", "th", "table", "tocitem"} or (tag == "pre" and self.table is None):
            self.text = []

    def handle_data(self, data):
        if not self.stack:
            return
        if self.stack[-1] in {"script", "style", "head", "title"}:
            return
        self.text.append(data)

    @staticmethod
    def clean(value):
        value = re.sub(r"\s+", " ", value.replace("\xa0", " ")).strip()
        return value

    @staticmethod
    def clean_pre(value):
        lines = [re.sub(r"[ \t]+$", "", line) for line in value.strip("\n").splitlines()]
        return "\n".join(lines).strip()


def esc(value):
    return html.escape(value, quote=True)


def p(text="", style=None, bold=False, italic=False, color=None, size=None, keep_next=False):
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    rpr = []
    if bold:
        rpr.append("<w:b/>")
    if italic:
        rpr.append("<w:i/>")
    if color:
        rpr.append(f'<w:color w:val="{color}"/>')
    if size:
        rpr.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    rpr_xml = f"<w:rPr>{''.join(rpr)}</w:rPr>" if rpr else ""
    lines = str(text).split("\n")
    runs = []
    for i, line in enumerate(lines):
        if i:
            runs.append("<w:r><w:br/></w:r>")
        runs.append(f"<w:r>{rpr_xml}<w:t xml:space=\"preserve\">{esc(line)}</w:t></w:r>")
    return f"<w:p>{ppr_xml}{''.join(runs)}</w:p>"


def text_of(value):
    return value["text"] if isinstance(value, dict) else value


def bookmark_p(text, bookmark, bookmark_id, style="Heading1"):
    para = p(text, style=style, keep_next=True)
    start = f'<w:bookmarkStart w:id="{bookmark_id}" w:name="{esc(bookmark)}"/>'
    end = f'<w:bookmarkEnd w:id="{bookmark_id}"/>'
    return para.replace("<w:p>", f"<w:p>{start}", 1).replace("</w:p>", f"{end}</w:p>", 1)


def toc_item(text, target):
    return f'''<w:p>
  <w:pPr><w:pStyle w:val="ListParagraph"/><w:spacing w:after="60"/></w:pPr>
  <w:hyperlink w:anchor="{esc(target)}" w:history="1">
    <w:r><w:rPr><w:color w:val="155E75"/><w:u w:val="single"/></w:rPr><w:t>{esc(text)}</w:t></w:r>
  </w:hyperlink>
</w:p>'''


def bullet(text, ordered=False, number=1):
    marker = "•" if not ordered else f"{number}."
    return p(f"{marker} {text}", style="ListParagraph")


def table(rows):
    if not rows:
        return ""
    max_cols = max(len(r) for r in rows)
    width = 9360
    col_w = max(1200, width // max_cols)
    grid = "".join(f'<w:gridCol w:w="{col_w}"/>' for _ in range(max_cols))
    body = []
    for ri, row in enumerate(rows):
        cells = []
        for ci in range(max_cols):
            text = row[ci] if ci < len(row) else ""
            fill = '<w:shd w:fill="E0F2FE"/>' if ri == 0 else ""
            tcpr = (
                f'<w:tcPr><w:tcW w:w="{col_w}" w:type="dxa"/>'
                '<w:tcMar><w:top w:w="100" w:type="dxa"/><w:left w:w="120" w:type="dxa"/>'
                '<w:bottom w:w="100" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tcMar>'
                f"{fill}</w:tcPr>"
            )
            cells.append(f"<w:tc>{tcpr}{p(text, bold=(ri == 0), size='20')}</w:tc>")
        body.append(f"<w:tr>{''.join(cells)}</w:tr>")
    props = (
        '<w:tblPr><w:tblW w:w="9360" w:type="dxa"/>'
        '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="94A3B8"/>'
        '<w:left w:val="single" w:sz="4" w:color="94A3B8"/>'
        '<w:bottom w:val="single" w:sz="4" w:color="94A3B8"/>'
        '<w:right w:val="single" w:sz="4" w:color="94A3B8"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="94A3B8"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="94A3B8"/></w:tblBorders></w:tblPr>'
    )
    return f"<w:tbl>{props}<w:tblGrid>{grid}</w:tblGrid>{''.join(body)}</w:tbl>"


def styles_xml():
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{NS}">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>
    <w:pPr><w:spacing w:after="140" w:line="276" w:lineRule="auto"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial"/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/>
    <w:pPr><w:spacing w:before="0" w:after="220"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="0F3D4C"/><w:sz w:val="42"/><w:szCs w:val="42"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:qFormat/>
    <w:pPr><w:keepNext/><w:spacing w:before="300" w:after="120"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="155E75"/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:qFormat/>
    <w:pPr><w:keepNext/><w:spacing w:before="220" w:after="80"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="1F2937"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:qFormat/>
    <w:pPr><w:ind w:left="420" w:hanging="220"/><w:spacing w:after="80"/></w:pPr>
    <w:rPr><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>
  </w:style>
</w:styles>'''


def image_xml(rid, img_id, width_px, height_px, max_width_in=6.4):
    width_emu = int(max_width_in * 914400)
    height_emu = int(width_emu * height_px / width_px)
    return f'''<w:p>
  <w:pPr><w:jc w:val="center"/><w:spacing w:before="120" w:after="80"/></w:pPr>
  <w:r>
    <w:drawing>
      <wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">
        <wp:extent cx="{width_emu}" cy="{height_emu}"/>
        <wp:docPr id="{img_id}" name="Picture {img_id}"/>
        <a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
          <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
            <pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
              <pic:nvPicPr><pic:cNvPr id="{img_id}" name="image{img_id}.jpg"/><pic:cNvPicPr/></pic:nvPicPr>
              <pic:blipFill><a:blip r:embed="{rid}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
              <pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{width_emu}" cy="{height_emu}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
            </pic:pic>
          </a:graphicData>
        </a:graphic>
      </wp:inline>
    </w:drawing>
  </w:r>
</w:p>'''


def document_xml(blocks, image_info):
    body = []
    ordered_number = 1
    bookmark_id = 1
    for kind, value in blocks:
        if kind != "ol":
            ordered_number = 1
        if kind == "h1":
            body.append(p(text_of(value), style="Title", keep_next=True))
        elif kind == "h2":
            if isinstance(value, dict) and value.get("id"):
                body.append(bookmark_p(value["text"], value["id"], bookmark_id, style="Heading1"))
                bookmark_id += 1
            else:
                body.append(p(text_of(value), style="Heading1", keep_next=True))
        elif kind == "h3":
            body.append(p(text_of(value), style="Heading2", keep_next=True))
        elif kind == "p":
            body.append(p(value))
        elif kind == "pre":
            body.append(p(value, color="334155", size="19"))
        elif kind == "ul":
            body.append(bullet(value))
        elif kind == "ol":
            body.append(bullet(value, ordered=True, number=ordered_number))
            ordered_number += 1
        elif kind == "table":
            body.append(table(value))
        elif kind == "pagebreak":
            body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
        elif kind == "image":
            info = image_info.get(value["src"])
            if info:
                body.append(image_xml(info["rid"], info["id"], info["width"], info["height"], info.get("max_width_in", 6.4)))
        elif kind == "tocitem":
            body.append(toc_item(value["text"], value["target"]))
    sect = (
        '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:footerReference w:type="default" r:id="rId2" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>'
        '<w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" '
        'w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
    )
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="{NS}"><w:body>{''.join(body)}{sect}</w:body></w:document>'''


def write_docx(src, dst):
    parser = GDDParser()
    parser.feed(Path(src).read_text(encoding="utf-8"))
    image_sources = []
    for kind, value in parser.blocks:
        if kind == "image" and value["src"] not in image_sources:
            image_sources.append(value["src"])
    image_info = {}
    for idx, image_src in enumerate(image_sources, start=1):
        img_path = Path(src).parent / image_src
        if not img_path.exists():
            img_path = Path(image_src)
        with Image.open(img_path) as im:
            width, height = im.size
        image_info[image_src] = {
            "path": img_path,
            "rid": f"rId{idx + 2}",
            "id": idx,
            "target": f"media/image{idx}.jpg",
            "width": width,
            "height": height,
        }
    content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="jpg" ContentType="image/jpeg"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>'''
    image_rels = "\n".join(
        f'  <Relationship Id="{info["rid"]}" Type="{DOC_REL_NS}/image" Target="{info["target"]}"/>'
        for info in image_info.values()
    )
    rels = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="{REL_NS}">
  <Relationship Id="rId1" Type="{DOC_REL_NS}/officeDocument" Target="word/document.xml"/>
</Relationships>'''
    doc_rels = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="{REL_NS}">
  <Relationship Id="rId1" Type="{DOC_REL_NS}/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="{DOC_REL_NS}/footer" Target="footer1.xml"/>
{image_rels}
</Relationships>'''
    footer = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="{NS}">
  <w:p><w:pPr><w:jc w:val="center"/></w:pPr>
    <w:r><w:t>Sayfa </w:t></w:r>
    <w:r><w:fldChar w:fldCharType="begin"/></w:r>
    <w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>
    <w:r><w:fldChar w:fldCharType="end"/></w:r>
  </w:p>
</w:ftr>'''
    with ZipFile(dst, "w", ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("word/styles.xml", styles_xml())
        z.writestr("word/footer1.xml", footer)
        for info in image_info.values():
            z.write(info["path"], f'word/{info["target"]}')
        z.writestr("word/document.xml", document_xml(parser.blocks, image_info))


if __name__ == "__main__":
    write_docx(sys.argv[1], sys.argv[2])
