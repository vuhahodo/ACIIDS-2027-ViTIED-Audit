from pathlib import Path
import re
import json
import hashlib
import zipfile
import pypandoc
import fitz
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

root = Path(__file__).resolve().parents[3]
draft = root / 'paper_upgrade/aciids_lncs_draft'
out = Path(__file__).resolve().parent
source = draft / 'submission_v11.tex'
tex = source.read_text(encoding='utf-8')
source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
for iteration in range(8):
    if not re.search(r'\\input\{([^}]+)\}', tex):
        break
    tex = re.sub(r'\\input\{([^}]+)\}', lambda m: (draft / m[1]).read_text(encoding='utf-8'), tex)
original_expanded = tex
blocks = (out / 'translation_blocks_v11.txt').read_text(encoding='utf-8').split('@@ ')[1:]
replaced = []
for block in blocks:
    prefix, translation = block.split('\n', 1)
    translation = translation.strip()
    matches = [line for line in tex.splitlines() if line.startswith(prefix)]
    assert len(matches) == 1, (prefix, len(matches))
    tex = tex.replace(matches[0], translation, 1)
    replaced.append(prefix)

phrases = {
    'Duration Missingness and Evaluation Unit in Retrospective Reach Ranking on ViTIED': 'Thiếu dữ liệu thời lượng và đơn vị đánh giá trong xếp hạng mức tiếp cận hồi cứu trên ViTIED',
    'Introduction': 'Giới thiệu',
    'Related Work': 'Các nghiên cứu liên quan',
    'Contributions.': 'Đóng góp.',
    'Content and popularity.': 'Nội dung và mức độ phổ biến.',
    'Cold start and evaluation units.': 'Khởi đầu lạnh và đơn vị đánh giá.',
    'Measurement and missingness.': 'Phép đo và dữ liệu thiếu.',
    'Data and Study Design': 'Dữ liệu và thiết kế nghiên cứu',
    'Corpus and provenance': 'Bộ dữ liệu và nguồn gốc',
    'Outcome definition': 'Định nghĩa biến đích',
    'Input feature sets': 'Các nhóm đặc trưng đầu vào',
    'Duration handling.': 'Xử lý thời lượng.',
    'Creator variance and top-decile concentration': 'Phương sai theo người sáng tạo và sự tập trung của nhóm 10\\% đứng đầu',
    'Experimental Protocol': 'Giao thức thực nghiệm',
    'Splits.': 'Chia dữ liệu.',
    'Models.': 'Mô hình.',
    'Metrics and inference.': 'Chỉ số đánh giá và suy luận.',
    'Recording-process diagnostic (post hoc).': 'Chẩn đoán quá trình ghi nhận (hậu nghiệm).',
    'Retrieval and random reference.': 'Truy xuất và mốc ngẫu nhiên.',
    'Results': 'Kết quả',
    'RQ1: effect of the evaluation unit': 'RQ1: Ảnh hưởng của đơn vị đánh giá',
    'RQ2: duration and its zero-coded indicator': 'RQ2: Thời lượng và chỉ báo thời lượng được ghi bằng 0',
    'RQ3: text, within-creator and top-decile ranking': 'RQ3: Văn bản, xếp hạng trong người sáng tạo và nhóm 10\\% đứng đầu',
    'A second boosting model.': 'Mô hình boosting thứ hai.',
    'Matched text dimension.': 'Khớp số chiều văn bản.',
    'RQ4: growth between scrapes': 'RQ4: Tăng trưởng giữa các lần thu thập',
    'RQ2b: recording process and caption completeness': 'RQ2b: Quá trình ghi nhận và mức đầy đủ của chú thích',
    'Age-control sensitivity (post hoc).': 'Độ nhạy kiểm soát tuổi bài (hậu nghiệm).',
    'Share-string sensitivity (post hoc).': 'Độ nhạy chuỗi ký tự Share (hậu nghiệm).',
    'Discussion and Limitations': 'Thảo luận và hạn chế',
    'What the evidence supports.': 'Những kết luận được bằng chứng hỗ trợ.',
    'Construct and measurement limits.': 'Giới hạn về khái niệm đo lường và phép đo.',
    'Statistical limits.': 'Giới hạn thống kê.',
    'Ethics and reproducibility.': 'Đạo đức và khả năng tái lập.',
    'Conclusion': 'Kết luận',
}
for eng, vi in phrases.items():
    tex = tex.replace('{' + eng + '}', '{' + vi + '}')

captions = [
    ('Corpus support (latest snapshot per post).', 'Quy mô bộ dữ liệu, lấy lần thu thập mới nhất của mỗi bài. Tuổi bài là số giờ từ khi đăng đến lần thu thập đó.'),
    ('Fixed input sets.', 'Các bộ đặc trưng đầu vào cố định. Mọi bộ đặc trưng đều loại các số đếm tại thời điểm thu thập và tuổi bài. Số trong ngoặc là số cột ở chế độ gắn cờ, có thêm chỉ báo thiếu thời lượng.'),
    ('(a) CatBoost', '(a) Spearman $\\rho$ của CatBoost theo giao thức năm nếp chia nhóm theo người sáng tạo và chia ngẫu nhiên theo bài; tập bài kiểm tra khác nhau nên khoảng cách mang tính mô tả. (b) Spearman $\\rho$ kiểm tra trung bình qua năm lần chia tách biệt người sáng tạo của ba nhóm đầu vào theo sáu cách xử lý thời lượng, trong bảy cách ở Bảng~\\ref{tab:duration}, không gồm giá trị gốc kèm cờ URL bài ảnh. Các ký hiệu được dịch nhẹ theo chiều dọc để dễ nhìn; giữ chỉ báo số 0 khôi phục phần lớn giá trị bị mất.'),
    ('Post-random versus creator-grouped', 'Spearman $\\rho$ của CatBoost với chia ngẫu nhiên theo bài và chia nhóm theo người sáng tạo, cùng năm nếp, biến đích chính, chế độ gắn cờ; các tập kiểm tra khác nhau.'),
    ('Mean held-out', 'Spearman $\\rho$ kiểm tra trung bình qua năm lần chia tách biệt người sáng tạo, với CatBoost và biến đích chính, theo bảy cách xử lý thời lượng. Hiệu giữa các dòng là hiệu trung bình qua lần chia; phần văn bản báo cáo trung bình bootstrap ghép cặp theo người sáng tạo cùng khoảng 95\\%, có sai khác nhỏ.'),
    ('Zero-duration indicator and time features', 'Chỉ báo thời lượng bằng 0 và đặc trưng thời gian, CatBoost, biến đích chính, trung bình qua năm lần chia.'),
    ('Creator-disjoint benchmark', 'Bộ đánh giá tách biệt người sáng tạo, biến đích chính, chế độ gắn cờ, lần thu thập mới nhất; trung bình qua năm lần chia, kèm độ lệch chuẩn của Spearman $\\rho$ gộp giữa các lần chia. Dòng ngẫu nhiên là điểm truy xuất kỳ vọng.'),
    ('Two primary CatBoost contrasts', 'Hai tương phản chính của CatBoost trên biến đích chính ở lần thu thập mới nhất. Các khoảng được lấy mẫu lại theo người sáng tạo và tính lại trung bình hiệu của năm lần chia; cột chẩn đoán gộp là ước lượng điểm trên các lần xuất hiện nối lại. Khoảng Bonferroni áp dụng cho họ gồm hai tương phản này.'),
    ('Growth targets between scrapes', 'Các biến đích tăng trưởng giữa các lần thu thập: CatBoost, chế độ gắn cờ với thời lượng ở lần thu thập đầu tiên, năm lần chia tách biệt người sáng tạo.'),
    ('Post-hoc recording diagnostics.', 'Chẩn đoán ghi nhận hậu nghiệm. Mức điểm là Spearman $\\rho$ trung bình qua năm lần chia; mức tăng là tương phản gộp ban đầu kèm khoảng bootstrap theo người sáng tạo 95\\% danh nghĩa, 2,000 lần lấy mẫu. Mỗi dòng nêu rõ tham chiếu; A/B/E5 giữ đặc trưng ở chế độ gắn cờ.'),
]
for prefix, vi in captions:
    lines = [line for line in tex.splitlines() if line.startswith('\\caption{' + prefix)]
    assert len(lines) == 1, (prefix, len(lines))
    tex = tex.replace(lines[0], '\\caption{' + vi + '}', 1)

# Translate table text; all numeric cells are retained directly from the source.
table_phrases = {
    '(a) Recording indicators on controls': '(a) Các chỉ báo ghi nhận trên nền biến kiểm soát',
    '(b) Text contrasts with controls or caption flags': '(b) Tương phản văn bản khi có kiểm soát hoặc cờ chú thích',
    'Controls + both flags (vs. zero arm)': 'Kiểm soát + hai cờ (so với nhánh cờ số 0)',
    'Controls + caption flag (vs. controls)': 'Kiểm soát + cờ chú thích (so với kiểm soát)',
    'Controls + zero (vs. controls)': 'Kiểm soát + cờ số 0 (so với kiểm soát)',
    'A + controls (vs. controls)': 'A + kiểm soát (so với kiểm soát)',
    'B + controls (vs. A + controls)': 'B + kiểm soát (so với A + kiểm soát)',
    '+ controls (vs. B + controls)': '+ kiểm soát (so với B + kiểm soát)',
    'A + caption flag (vs. A)': 'A + cờ chú thích (so với A)',
    'B + caption flag vs. A + caption flag': 'B + cờ chú thích so với A + cờ chú thích',
    'B vs. A + caption flag': 'B so với A + cờ chú thích',
    'Controls only': 'Chỉ các biến kiểm soát',
    'Pooled gain [95\\% CI]': 'Mức tăng gộp [KTC 95\\%]',
    'Mean $\\rho$': '$\\rho$ trung bình',
    'Zero-duration indicator only': 'Chỉ báo thời lượng bằng 0',
    'Indicator + time features': 'Chỉ báo + đặc trưng thời gian',
    'Time features only': 'Chỉ đặc trưng thời gian',
    'Set A (flag mode)': 'Bộ đặc trưng A (chế độ gắn cờ)',
    'Publication time and recorded duration': 'Thời điểm đăng và thời lượng được ghi',
    'A + TF--IDF/SVD of caption and hashtags (10+10)': 'A + TF--IDF/SVD của chú thích và hashtag (10+10)',
    'A + frozen E5-small embedding of caption and hashtags': 'A + nhúng E5-small cố định của chú thích và hashtag',
    'Initial (training file)': 'Ban đầu (tệp training)',
    'Streaming (streaming file)': 'Streaming (tệp streaming)',
    'Entire corpus': 'Toàn bộ dữ liệu',
    'Zero-coded (\\%)': 'Ghi bằng 0 (\\%)',
    'Median age (h)': 'Tuổi trung vị (giờ)',
    'Post-random $\\rho$ (SD)': '$\\rho$ ngẫu nhiên theo bài (SD)',
    'Creator-grouped $\\rho$ (SD)': '$\\rho$ nhóm người sáng tạo (SD)',
    'Original pooled $\\Delta$': '$\\Delta$ gộp ban đầu',
    'Split mean $\\Delta$': '$\\Delta$ trung bình năm lần chia',
    'Pooled diagnostic $\\Delta$': '$\\Delta$ chẩn đoán gộp',
    '97.5\\% Bonf. CI': 'KTC Bonferroni 97.5\\%',
    'Seed-mean diff.': 'Hiệu trung bình seed',
    'Bootstrap mean': 'Trung bình bootstrap',
    '97.5\\% Bonferroni CI': 'KTC Bonferroni 97.5\\%',
    '95\\% CI': 'KTC 95\\%',
    'Pooled $\\rho$ (SD)': '$\\rho$ gộp (SD)',
    'Centered $\\rho$': '$\\rho$ đã trừ TB (trung bình) theo người',
    'Duration treatment': 'Xử lý thời lượng',
    'Repair value, keep original flag': 'Sửa giá trị, giữ cờ ban đầu',
    'Drop value, keep flag': 'Bỏ giá trị, giữ cờ',
    'Repair, flag remaining zeros': 'Sửa, gắn cờ số 0 còn lại',
    'Raw + photo-URL flag': 'Gốc + cờ URL bài ảnh',
    'Drop value and flag': 'Bỏ giá trị và cờ',
    'Flag (primary)': 'Gắn cờ (chính)',
    'Views/hour, latest': 'Lượt xem/giờ, lần mới nhất',
    'First snapshot': 'Lần thu thập đầu',
    'Ridge, latest': 'Ridge, lần mới nhất',
    'Random order': 'Thứ tự ngẫu nhiên',
    'Specification': 'Thiết lập',
    'Contrast': 'Tương phản',
    'Information': 'Thông tin',
    'Features': 'Đặc trưng',
    'Creators': 'Người sáng tạo',
    'Subset': 'Tập con',
    'Posts': 'Bài đăng',
    'Inputs': 'Đầu vào',
    'Model': 'Mô hình',
    'Window': 'Cửa sổ',
    'Gap': 'Chênh lệch',
    'Set': 'Nhóm',
    'Raw': 'Gốc',
}
for match in reversed(list(re.finditer(r'\\begin\{tabular\}.*?\\end\{tabular\}', tex, re.S))):
    table = match[0]
    for eng, vi in table_phrases.items():
        table = table.replace(eng, vi)
    tex = tex[:match.start()] + table + tex[match.end():]

macros = {}
for line in tex.splitlines():
    match = re.fullmatch(r'\\newcommand\{\\(\w+)\}\{(.*)\}', line.strip())
    if match:
        macros[match[1]] = match[2]
tex = re.sub(r'(?m)^\\newcommand\{\\\w+\}\{.*\}\s*$', '', tex)
for iteration in range(8):
    before = tex
    tex = re.sub(r'\\([A-Za-z]+)(\{\})?', lambda m: macros[m[1]] if m[1] in macros else m[0], tex)
    if before == tex:
        break

# Number references explicitly, so they remain readable without a TeX engine.
table_labels = re.findall(r'\\begin\{table\}.*?\\label\{([^}]+)\}.*?\\end\{table\}', tex, re.S)
figure_labels = re.findall(r'\\begin\{figure\}.*?\\label\{([^}]+)\}.*?\\end\{figure\}', tex, re.S)
refs = {name: str(i+1) for i, name in enumerate(table_labels)}
refs.update({name: str(i+1) for i, name in enumerate(figure_labels)})
refs.update({'eq:target': '1', 'eq:estimands': '2', 'sec:duration': '5.2', 'sec:text': '5.3', 'sec:recording': '5.5'})
tex = re.sub(r'\\ref\{([^}]+)\}', lambda m: refs[m[1]], tex)
for kind, viet in [('table', 'Bảng'), ('figure', 'Hình')]:
    matches = list(re.finditer(r'\\begin\{' + kind + r'\}.*?\\end\{' + kind + r'\}', tex, re.S))
    for number, match in reversed(list(enumerate(matches, 1))):
        changed = match[0].replace('\\caption{', '\\caption{' + viet + ' ' + str(number) + '. ', 1)
        tex = tex[:match.start()] + changed + tex[match.end():]

bibkeys = re.findall(r'\\bibitem\{([^}]+)\}', tex)
citations = {key: str(i+1) for i, key in enumerate(bibkeys)}
tex = re.sub(r'\\cite\{([^}]+)\}', lambda m: '[' + ', '.join(citations[k] for k in m[1].split(',')) + ']', tex)
tex = re.sub(r'\\begin\{thebibliography\}\{[^}]+\}', lambda m: '\\section*{Tài liệu tham khảo}', tex)
tex = tex.replace('\\end{thebibliography}', '')
tex = re.sub(r'\\bibitem\{([^}]+)\}', lambda m: '\\par\\noindent [' + citations[m[1]] + '] ', tex)
tex = tex.replace('\\begin{abstract}', '\\section*{Tóm tắt}').replace('\\end{abstract}', '')
tex = re.sub(r'\\begin\{keywords\}.*?\\end\{keywords\}', r'\\paragraph{Từ khóa:} AI đáng tin cậy; đánh giá tách biệt người sáng tạo; kiểm toán phép đo; siêu dữ liệu thiếu; xếp hạng mức tiếp cận TikTok.', tex, flags=re.S)
tex = re.sub(r'\\author\{.*?\\authorrunning\{[^}]+\}', r'\\author{Nga Le-Thi-Thu \\and Ha Do-Phuc-Vu \\and Thanh Truong-Cong-Hoang \\and Minh Vo-Le-Quang}', tex, flags=re.S)
tex = re.sub(r'\\institute\{.*?\\maketitle', lambda m: '\\maketitle\n\nTrường Đại học Công nghệ Thông tin và Truyền thông Việt--Hàn, Đại học Đà Nẵng, Việt Nam.\n\nEmail: \\texttt{lttnga@vku.udn.vn; hadpv.23ai@vku.udn.vn; thanhtch.22git@vku.udn.vn; minhvlq.26itb@vku.udn.vn}.\n\nORCID: Nga Le-Thi-Thu: 0000-0003-3709-1076; Ha Do-Phuc-Vu: 0009-0004-8291-3563; Thanh Truong-Cong-Hoang: 0009-0005-4436-3799; Minh Vo-Le-Quang: 0009-0007-5744-6790.\n\n', tex, flags=re.S)
tex = re.sub(r'\\titlerunning\{[^}]+\}', '', tex)
tex = re.sub(r'(?m)^\s*%.*$', '', tex)
tex = re.sub(r'\\label\{[^}]+\}', '', tex)
tex = re.sub(r'\\resizebox\{\\linewidth\}\{!\}\{(\\begin\{tabular\}.*?\\end\{tabular\})\s*\}', r'\1', tex, flags=re.S)
tex = re.sub(r'\{\\rm\s+([^}]+)\}', r'{\\mathrm{\1}}', tex)
tex = re.sub(r'\\fontsize\{[^}]+\}\{[^}]+\}\\selectfont', '', tex)
tex = re.sub(r'\\setlength\{[^}]+\}\{[^}]+\}', '', tex)
tex = tex.replace('\\raggedbottom', '')
tex = tex.replace('\\paragraph{', '\\paragraph*{')
for i, match in reversed(list(enumerate(re.finditer(r'\\begin\{equation\}.*?\\end\{equation\}', tex, re.S), 1))):
    numbered = match[0].replace('\\end{equation}', '\\qquad (' + str(i) + ')\n\\end{equation}')
    tex = tex[:match.start()] + numbered + tex[match.end():]

for graphic in ['fig_v9_main']:
    pdf = fitz.open(draft / (graphic + '.pdf'))
    pdf[0].get_pixmap(matrix=fitz.Matrix(3, 3)).save(out / (graphic + '.png'))
    tex = tex.replace(graphic + '.pdf', graphic + '.png')
texfile = out / 'ACIIDS_BAI_BAO_TIENG_VIET_V11.tex'
texfile.write_text(tex, encoding='utf-8')

# Review omissions before generating the editable Word manuscript.
body = tex.split('\\begin{document}', 1)[1].split('\\section*{Tài liệu tham khảo}', 1)[0]
remaining_english = [line for line in body.splitlines() if re.match(r'^(The |We |Our |This |These |Three |Five |With |For |To |An |A repair|Controls |Captions |Zero-coded |Reach-ranking |Studies |Popularity |Content-based |Views, |Table~|Duration treatment|Adding |Here )', line)]
assert not remaining_english, remaining_english

ref = Document()
sec = ref.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2)
sec.bottom_margin = Cm(2)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2)
for style_name in ['Normal', 'Body Text', 'First Paragraph', 'Abstract', 'Bibliography']:
    if style_name in ref.styles:
        st = ref.styles[style_name]
        st.font.name = 'Times New Roman'
        st.font.size = Pt(12)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing = 1.12
for style_name in ['Title', 'Heading 1', 'Heading 2', 'Heading 3', 'Heading 4', 'Caption', 'Table Caption', 'Image Caption']:
    if style_name in ref.styles:
        st = ref.styles[style_name]
        st.font.name = 'Times New Roman'
        st.font.color.rgb = RGBColor.from_string('000000')
for style_name, size in [('Title', 17), ('Heading 1', 14), ('Heading 2', 12), ('Heading 3', 12), ('Caption', 10)]:
    ref.styles[style_name].font.size = Pt(size)
footer = sec.footer.paragraphs[0]
footer.alignment = 2
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)
reference = out / 'reference_vi_v11.docx'
ref.save(reference)
target = root / 'paper_upgrade/ACIIDS_BAI_BAO_TIENG_VIET_V11.docx'
try:
    result = pypandoc.convert_file(str(texfile), 'docx', format='latex', outputfile=str(target), extra_args=['--standalone', '--number-sections', '--resource-path=' + str(out), '--reference-doc=' + str(reference)])
except Exception as e:
    target = root / 'paper_upgrade/ACIIDS_BAI_BAO_TIENG_VIET_V11_NEW.docx'
    result = pypandoc.convert_file(str(texfile), 'docx', format='latex', outputfile=str(target), extra_args=['--standalone', '--number-sections', '--resource-path=' + str(out), '--reference-doc=' + str(reference)])
    print(f'Original docx was locked by Word. Created: {target}')

doc = Document(target)
doc.core_properties.title = 'Thiếu dữ liệu thời lượng và đơn vị đánh giá trong xếp hạng mức tiếp cận hồi cứu trên ViTIED'
doc.core_properties.subject = 'Toàn văn tiếng Việt theo bản ACIIDS V10 để giảng viên góp ý'
doc.core_properties.author = 'Nga Le-Thi-Thu; Ha Do-Phuc-Vu; Thanh Truong-Cong-Hoang; Minh Vo-Le-Quang'
for table in doc.tables:
    table.style = 'Table Grid'
    table.autofit = True
    for row_index, row in enumerate(table.rows):
        nosplit = OxmlElement('w:cantSplit')
        row._tr.get_or_add_trPr().append(nosplit)
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.keep_with_next = row_index < len(table.rows) - 1
                paragraph.paragraph_format.space_after = Pt(3)
                paragraph.paragraph_format.space_before = Pt(3)
                for run in paragraph.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(9)
    if table.rows:
        header = table.rows[0]
        repeat = OxmlElement('w:tblHeader')
        header._tr.get_or_add_trPr().append(repeat)
        for cell in header.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.bold = True
in_references = False
reference_number = 0
for paragraph in doc.paragraphs:
    if paragraph.text == 'Tài liệu tham khảo':
        in_references = True
    elif in_references and paragraph.text.strip():
        reference_number += 1
        if paragraph.runs:
            paragraph.runs[0].text = '[' + str(reference_number) + '] ' + paragraph.runs[0].text
    if re.match(r'^Bảng \d+\.', paragraph.text):
        paragraph.paragraph_format.keep_with_next = True
        paragraph.paragraph_format.keep_together = True
        for run in paragraph.runs:
            run.font.size = Pt(10)
    if re.match(r'^Hình \d+\.', paragraph.text):
        paragraph.paragraph_format.keep_together = True
        for run in paragraph.runs:
            run.font.size = Pt(10)
    if paragraph._p.xpath('.//w:drawing'):
        paragraph.paragraph_format.keep_with_next = True
    for run in paragraph.runs:
        if run.font.name is None:
            run.font.name = 'Times New Roman'
doc.save(target)

check = Document(target)
with zipfile.ZipFile(target) as archive:
    xml = archive.read('word/document.xml').decode('utf-8')
    pictures = [name for name in archive.namelist() if name.startswith('word/media/')]
report = {
    'source': str(source), 'source_sha256': source_hash,
    'target': str(target), 'translated_narrative_blocks': len(replaced),
    'tables_expected': len(table_labels), 'tables_in_docx': len(check.tables),
    'figures_expected': len(figure_labels), 'images_embedded': len(pictures),
    'bibliography_entries': len(bibkeys), 'editable_equations': xml.count('<m:oMath>'),
    'paragraphs': len(check.paragraphs), 'source_unchanged': source_hash == hashlib.sha256(source.read_bytes()).hexdigest(),
}
assert len(check.tables) == len(table_labels), report
assert len(pictures) == len(figure_labels), report
assert xml.count('<m:oMath>') >= 2, report
assert report['source_unchanged'], report
assert '[22]' in xml, 'Last reference absent'
assert reference_number == 22, reference_number
(out / 'BUILD_VERIFICATION_V11.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
