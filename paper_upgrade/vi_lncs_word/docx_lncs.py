# -*- coding: utf-8 -*-
"""Small helper layer that makes python-docx output look like the Springer LNCS Word template
(A4 page, 12.2 x 19.3 cm text block, Times 10 pt, 12 pt exact leading, LNCS heading/caption sizes)."""
import re
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_LINE_SPACING as LS, WD_TAB_ALIGNMENT as TA
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml, OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.part import Part
from docx.opc.packuri import PackURI

FONT = "Times New Roman"
TEXT_W = 12.2   # cm
TEXT_H = 19.3   # cm
M_NS = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'


def _rfonts(el_rpr, name):
    for old in el_rpr.findall(qn("w:rFonts")):
        el_rpr.remove(old)
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), name)
    el_rpr.insert(0, rf)


class Lncs:
    def __init__(self, lang="vi-VN", conj=" và "):
        self.lang, self.conj = lang, conj
        self.doc = Document()
        self.fn_texts = []          # footnote bodies (xml strings of runs)
        self.after_heading = True
        self._setup_page()
        self._setup_styles()

    # ------------------------------------------------------------------ page / styles
    def _setup_page(self):
        s = self.doc.sections[0]
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        lr = (21.0 - TEXT_W) / 2
        tb = (29.7 - TEXT_H) / 2
        s.left_margin = s.right_margin = Cm(lr)
        s.top_margin = s.bottom_margin = Cm(tb)
        s.header_distance = Cm(tb - 1.2)
        s.footer_distance = Cm(1.5)
        s.different_first_page_header_footer = True
        self.doc.settings.odd_and_even_pages_header_footer = True

    def _style(self, name, base="Normal", size=10, bold=False, italic=False, align=AL.JUSTIFY,
               before=0, after=0, line=12, left=0, right=0, first=0, keep_next=False, rule=LS.EXACTLY):
        st = self.doc.styles
        try:
            s = st[name]
        except KeyError:
            from docx.enum.style import WD_STYLE_TYPE
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = st[base]
        rpr = s.element.get_or_add_rPr()
        _rfonts(rpr, FONT)
        s.font.size = Pt(size)
        s.font.bold = bold
        s.font.italic = italic
        from docx.shared import RGBColor
        s.font.color.rgb = RGBColor(0, 0, 0)
        pf = s.paragraph_format
        pf.alignment = align
        pf.space_before, pf.space_after = Pt(before), Pt(after)
        pf.line_spacing_rule = rule
        pf.line_spacing = Pt(line)
        pf.left_indent, pf.right_indent = Cm(left), Cm(right)
        pf.first_line_indent = Cm(first)
        pf.keep_with_next = keep_next
        pf.widow_control = True
        return s

    def _setup_styles(self):
        d = self.doc.styles
        # document defaults: language + font
        dd = d.element.find(qn("w:docDefaults"))
        if dd is not None:
            rpr = dd.find(qn("w:rPrDefault")).find(qn("w:rPr"))
            _rfonts(rpr, FONT)
            for l in rpr.findall(qn("w:lang")):
                rpr.remove(l)
            lang = OxmlElement("w:lang")
            lang.set(qn("w:val"), self.lang); lang.set(qn("w:eastAsia"), self.lang); lang.set(qn("w:bidi"), "ar-SA")
            rpr.append(lang)
        self._style("Normal", base=None) if False else None
        n = d["Normal"]
        _rfonts(n.element.get_or_add_rPr(), FONT)
        n.font.size = Pt(10)
        n.paragraph_format.space_after = Pt(0)
        self._style("LNCS Body", first=0.5)
        self._style("LNCS Body First", first=0)
        self._style("LNCS Title", size=14, bold=True, align=AL.CENTER, before=0, after=12, line=17)
        self._style("LNCS Author", size=10, align=AL.CENTER, after=6, line=12)
        self._style("LNCS Affil", size=9, align=AL.CENTER, after=2, line=11)
        self._style("LNCS Abstract", size=9, left=1.0, right=1.0, before=16, after=6, line=11)
        self._style("LNCS Keywords", size=9, left=1.0, right=1.0, after=12, line=11)
        for nm, sz, bf, it, bef, aft, ln in (("Heading 1", 12, True, False, 18, 9, 14),
                                             ("Heading 2", 10, True, False, 12, 6, 12),
                                             ("Heading 3", 10, False, True, 10, 4, 12)):
            self._style(nm, size=sz, bold=bf, italic=it, align=AL.LEFT, before=bef, after=aft, line=ln, keep_next=True)
        self._style("LNCS Caption", size=9, before=6, after=0, line=11)
        self._style("LNCS Note", size=8, before=3, after=0, line=10)
        self._style("LNCS Table", size=8, align=AL.CENTER, line=10)
        self._style("LNCS Equation", size=10, align=AL.LEFT, before=6, after=6, line=14, rule=LS.AT_LEAST)
        self._style("LNCS Ref", size=8, align=AL.LEFT, left=0.6, first=-0.6, line=10, after=1)
        self._style("LNCS Figure", size=10, align=AL.CENTER, before=6, after=3, line=12, rule=LS.AT_LEAST, keep_next=True)
        hs = self._style("Header", size=9, align=AL.LEFT, line=11)
        for tb in hs.element.get_or_add_pPr().findall(qn("w:tabs")):
            hs.element.get_or_add_pPr().remove(tb)
        self._style("LNCS Spacer", size=4, line=6)
        # real footnote styles are applied via direct formatting inside footnotes.xml

    # ------------------------------------------------------------------ inline markup
    TAG = re.compile(r"(<fn/>|</?(?:b|i|sub|sup|tt|m)>)")

    def inline(self, par, text, size=None, bold=False, italic=False):
        st = {"b": bold, "i": italic, "sub": False, "sup": False, "tt": False, "m": False}
        for tok in self.TAG.split(text):
            if not tok:
                continue
            if tok == "<fn/>":
                self._footnote_ref(par)
                continue
            m = re.fullmatch(r"<(/?)(b|i|sub|sup|tt|m)>", tok)
            if m:
                st[m.group(2)] = (m.group(1) == "")
                continue
            r = par.add_run(tok)
            if size:
                r.font.size = Pt(size)
            r.bold = st["b"] or None
            r.italic = st["i"] or None
            if st["sub"]:
                r.font.subscript = True
            if st["sup"]:
                r.font.superscript = True
            if st["tt"]:
                _rfonts(r._r.get_or_add_rPr(), "Courier New")
                r.font.size = Pt((size or 10) - 1)
            if st["m"]:
                _rfonts(r._r.get_or_add_rPr(), "Cambria Math")
        return par

    # ------------------------------------------------------------------ block builders
    def para(self, text, style="LNCS Body", **kw):
        p = self.doc.add_paragraph(style=style)
        self.inline(p, text, **kw)
        return p

    def title_block(self, title, authors, affil_lines, emails):
        self.para(title, "LNCS Title")
        p = self.doc.add_paragraph(style="LNCS Author")
        for k, (name, orcid) in enumerate(authors):
            if k:
                p.add_run(", " if k < len(authors) - 1 else self.conj)
            p.add_run(name)
            r = p.add_run("[%s]" % orcid)
            r.font.size = Pt(8)
            r.font.superscript = True
        for a in affil_lines:
            self.para(a, "LNCS Affil")
        self.para(emails, "LNCS Affil")

    def abstract(self, label, text, kw_label, kw):
        self.para("<b>%s</b> %s" % (label, text), "LNCS Abstract")
        self.para("<b>%s</b> %s" % (kw_label, kw), "LNCS Keywords")
        self.after_heading = True

    def h1(self, num, text):
        p = self.doc.add_paragraph(style="Heading 1")
        p.add_run((num + " " if num else "") + text)
        self.after_heading = True

    def h2(self, num, text):
        p = self.doc.add_paragraph(style="Heading 2")
        p.add_run(num + " " + text)
        self.after_heading = True

    def p(self, text, **kw):
        style = "LNCS Body First" if self.after_heading else "LNCS Body"
        self.after_heading = False
        return self.para(text, style, **kw)

    def run_in(self, lead, text):
        """LNCS 4th-level run-in heading: bold lead, then text on the same line."""
        self.after_heading = False
        return self.para("<b>%s</b> %s" % (lead, text), "LNCS Body")

    def bullet(self, text):
        p = self.doc.add_paragraph(style="LNCS Body")
        pf = p.paragraph_format
        pf.left_indent, pf.first_line_indent = Cm(0.9), Cm(-0.45)
        pf.tab_stops.add_tab_stop(Cm(0.9))
        self.inline(p, "–\t" + text)
        self.after_heading = False
        return p

    def spacer(self, pt=6):
        p = self.doc.add_paragraph(style="LNCS Spacer")
        p.paragraph_format.line_spacing = Pt(pt)
        return p

    def caption(self, label, text, keep_next=False):
        p = self.doc.add_paragraph(style="LNCS Caption")
        p.paragraph_format.keep_with_next = keep_next
        self.inline(p, "<b>%s</b> %s" % (label, text))
        return p

    def note(self, text):
        return self.para(text, "LNCS Note")

    def figure(self, path, width_cm):
        p = self.doc.add_paragraph(style="LNCS Figure")
        p.add_run().add_picture(path, width=Cm(width_cm))
        return p

    # ------------------------------------------------------------------ tables (booktabs look)
    def table(self, rows, widths, aligns=None, header_rows=1, mid_before=(), merged=(), bold_rows=()):
        """rows: list of lists of markup strings. merged: row indexes whose first cell spans the full row."""
        ncol = len(widths)
        t = self.doc.add_table(rows=len(rows), cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tblPr = t._tbl.tblPr
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
        mar = parse_xml('<w:tblCellMar %s><w:top w:w="15" w:type="dxa"/><w:left w:w="60" w:type="dxa"/>'
                        '<w:bottom w:w="15" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>' % nsdecls("w"))
        tblPr.append(mar)
        aligns = aligns or ["l"] + ["c"] * (ncol - 1)
        amap = {"l": AL.LEFT, "c": AL.CENTER, "r": AL.RIGHT}
        for ci, w in enumerate(widths):
            t.columns[ci].width = Cm(w)
        for ri, row in enumerate(rows):
            tr = t.rows[ri]._tr
            trPr = tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit"); trPr.append(cs)
            last = ri == len(rows) - 1
            if ri in merged:
                c0 = t.cell(ri, 0).merge(t.cell(ri, ncol - 1))
                cells = [(c0, row[0], "l")]
            else:
                cells = [(t.cell(ri, ci), row[ci], aligns[ci]) for ci in range(ncol)]
            for ci, (cell, txt, al) in enumerate(cells):
                if cell.width is None or ri not in merged:
                    cell.width = Cm(widths[ci]) if ri not in merged else Cm(sum(widths))
                par = cell.paragraphs[0]
                par.style = self.doc.styles["LNCS Table"]
                par.alignment = amap[al]
                par.paragraph_format.keep_with_next = not last
                self.inline(par, txt, size=8, bold=(ri < header_rows or ri in bold_rows),
                            italic=(ri in merged and ri not in bold_rows and ri >= header_rows))
                b = {}
                if ri == 0:
                    b["top"] = 8
                if ri == header_rows - 1:
                    b["bottom"] = 4
                if ri in mid_before:
                    b["top"] = 4
                if last:
                    b["bottom"] = 8
                if b:
                    tcPr = cell._tc.get_or_add_tcPr()
                    xml = "".join('<w:%s w:val="single" w:sz="%d" w:space="0" w:color="000000"/>' % (k, v)
                                  for k, v in (("top", b.get("top")), ("bottom", b.get("bottom"))) if v)
                    tcPr.append(parse_xml("<w:tcBorders %s>%s</w:tcBorders>" % (nsdecls("w"), xml)))
        return t

    # ------------------------------------------------------------------ equations (OMML)
    @staticmethod
    def mr(t, plain=False):
        sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
        return ('<m:r>%s<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
                '<m:t xml:space="preserve">%s</m:t></m:r>' % (sty, escape(t)))

    def msub(self, b, s):
        return "<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>" % (b, s)

    def msup(self, b, s):
        return "<m:sSup><m:e>%s</m:e><m:sup>%s</m:sup></m:sSup>" % (b, s)

    def msubsup(self, b, s, p):
        return "<m:sSubSup><m:e>%s</m:e><m:sub>%s</m:sub><m:sup>%s</m:sup></m:sSubSup>" % (b, s, p)

    def mfrac(self, n, d):
        return "<m:f><m:num>%s</m:num><m:den>%s</m:den></m:f>" % (n, d)

    def mdelim(self, inner, beg="(", end=")"):
        return ('<m:d><m:dPr><m:begChr m:val="%s"/><m:endChr m:val="%s"/></m:dPr><m:e>%s</m:e></m:d>'
                % (beg, end, inner))

    def mhat(self, x):
        return '<m:acc><m:accPr><m:chr m:val="̂"/></m:accPr><m:e>%s</m:e></m:acc>' % x

    def msum(self, lo, hi, body):
        return ('<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
                '<m:sub>%s</m:sub><m:sup>%s</m:sup><m:e>%s</m:e></m:nary>' % (lo, hi, body))

    def equation(self, lines, number):
        """lines: list of OMML fragment strings (stacked), number: e.g. '(1)'. Laid out as a borderless table
        so that the number sits on the right margin of the 12.2 cm text block."""
        t = self.doc.add_table(rows=1, cols=3)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(lay)
        ws = [1.4, TEXT_W - 2.8, 1.4]
        for c, w in zip(t.rows[0].cells, ws):
            c.width = Cm(w)
            c.paragraphs[0].style = self.doc.styles["LNCS Equation"]
            tcPr = c._tc.get_or_add_tcPr()
            tcPr.append(parse_xml('<w:vAlign %s w:val="center"/>' % nsdecls("w")))
        arr = "".join("<m:e>%s</m:e>" % l for l in lines)
        xml = ('<m:oMathPara %s %s><m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr><m:oMath><m:eqArr><m:eqArrPr>'
               '<m:maxDist m:val="1"/></m:eqArrPr>%s</m:eqArr></m:oMath></m:oMathPara>' % (M_NS, nsdecls("w"), arr))
        t.rows[0].cells[1].paragraphs[0]._p.append(parse_xml(xml))
        pr = t.rows[0].cells[2].paragraphs[0]
        pr.alignment = AL.RIGHT
        pr.add_run(number)
        self.after_heading = True  # text after a displayed equation is not indented
        return t

    # ------------------------------------------------------------------ footnotes
    def _footnote_ref(self, par):
        self.fn_texts.append(None)
        fid = len(self.fn_texts)
        r = parse_xml('<w:r %s><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:footnoteReference w:id="%d"/></w:r>'
                      % (nsdecls("w"), fid))
        par._p.append(r)

    def set_footnotes(self, bodies):
        """bodies: list of plain strings (URL text allowed); one per footnote, in order of use."""
        fns = ""
        for i, b in enumerate(bodies, start=1):
            fns += ('<w:footnote w:id="%d"><w:p><w:pPr><w:jc w:val="both"/><w:spacing w:after="0" w:line="200" w:lineRule="exact"/></w:pPr>'
                    '<w:r><w:rPr><w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:cs="{f}"/><w:sz w:val="16"/><w:vertAlign w:val="superscript"/></w:rPr><w:footnoteRef/></w:r>'
                    '<w:r><w:rPr><w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:cs="{f}"/><w:sz w:val="16"/></w:rPr><w:t xml:space="preserve"> %s</w:t></w:r></w:p></w:footnote>'
                    % (i, escape(b))).replace("{f}", FONT)
        xml = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<w:footnotes %s>'
               '<w:footnote w:type="separator" w:id="-1"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:separator/></w:r></w:p></w:footnote>'
               '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>'
               '%s</w:footnotes>' % (nsdecls("w"), fns))
        part = Part(PackURI("/word/footnotes.xml"),
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml",
                    xml.encode("utf-8"), self.doc.part.package)
        self.doc.part.relate_to(part, RT.FOOTNOTES)
        st = self.doc.settings.element
        fp = parse_xml('<w:footnotePr %s><w:footnote w:id="-1"/><w:footnote w:id="0"/></w:footnotePr>' % nsdecls("w"))
        st.append(fp)

    # ------------------------------------------------------------------ headers
    def headers(self, short_title, authors_short):
        s = self.doc.sections[0]

        def page_field(par):
            par._p.append(parse_xml('<w:fldSimple %s w:instr=" PAGE "><w:r><w:t>1</w:t></w:r></w:fldSimple>' % nsdecls("w")))

        # odd (default) page: short title left, page number right
        h = s.header
        p = h.paragraphs[0]; p.style = self.doc.styles["Header"]
        p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), TA.RIGHT)
        p.add_run(short_title + "\t")
        page_field(p)
        # even pages: page number left, authors
        e = s.even_page_header
        p = e.paragraphs[0]; p.style = self.doc.styles["Header"]
        page_field(p)
        p.add_run("  " + authors_short)
        # first page: empty
        s.first_page_header.paragraphs[0].style = self.doc.styles["Header"]
        for f in (s.footer, s.even_page_footer, s.first_page_footer):
            f.paragraphs[0].style = self.doc.styles["Header"]

    def save(self, path, title, author):
        cp = self.doc.core_properties
        cp.title, cp.author, cp.language = title, author, self.lang
        self.doc.save(path)
