# -*- coding: utf-8 -*-
"""Builds the Vietnamese LNCS-style Word manuscript from the frozen English v11 paper
(paper_upgrade/aciids_lncs_draft/submission_v11.tex / .pdf). All numbers are copied from the compiled v11 PDF."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from docx_lncs import Lncs, TEXT_W

HERE = Path(__file__).parent
OUT = HERE / "ACIIDS_BAI_BAO_TIENG_VIET_LNCS.docx"
BE5 = "B<sub>E5</sub>"
RHO = "<i>ρ</i>"

d = Lncs()
d.headers("Thời lượng bị ghi bằng 0 và xếp hạng mức tiếp cận hồi cứu", "N. Le-Thi-Thu et al.")

# ---------------------------------------------------------------- title block
d.title_block(
    "Thời lượng bị ghi bằng 0 và đơn vị đánh giá trong xếp hạng mức tiếp cận hồi cứu trên ViTIED",
    [("Nga Le-Thi-Thu", "0000-0003-3709-1076"), ("Ha Do-Phuc-Vu", "0009-0004-8291-3563"),
     ("Thanh Truong-Cong-Hoang", "0009-0005-4436-3799"), ("Minh Vo-Le-Quang", "0009-0007-5744-6790")],
    ["Trường Đại học Công nghệ Thông tin và Truyền thông Việt–Hàn, Đại học Đà Nẵng, Việt Nam"],
    "{lttnga, hadpv.23ai, thanhtch.22git, minhvlq.26itb}@vku.udn.vn")

d.abstract(
    "Tóm tắt.",
    "Các bộ đánh giá xếp hạng mức tiếp cận có thể cho điểm cao nhờ các hiện tượng do quá trình ghi nhận dữ liệu "
    "và nhờ sự khác biệt giữa các người sáng tạo, thay vì nhờ thông tin giúp sắp thứ tự các bài đăng của cùng một người "
    "sáng tạo. Chúng tôi rà soát các khả năng này trên toàn bộ 9,114 bài đăng của 384 người sáng tạo trong bộ dữ liệu "
    "tiếng Việt công khai ViTIED. Chúng tôi so sánh cách đánh giá chia ngẫu nhiên theo bài với cách chia tách biệt người "
    "sáng tạo, bảy cách xử lý thời lượng, và hai cách biểu diễn văn bản (thưa và đặc, đã huấn luyện sẵn); độ bất định được "
    "ước lượng theo cặp bằng cách lấy mẫu lại theo người sáng tạo. Có ba phát hiện. Thứ nhất, khi dùng văn bản, việc tách "
    "biệt người sáng tạo làm điểm xếp hạng giảm đáng kể, và khoảng chênh này vẫn còn sau khi hoán vị các hàng văn bản trong "
    "từng người sáng tạo. Thứ hai, thời lượng bị ghi bằng 0 (zero-coded) ở 51.6% số bài, và trạng thái ghi nhận này mang "
    "phần lớn tín hiệu siêu dữ liệu biểu kiến. Trong một kiểm tra trực tiếp trên các tệp được chọn, cả bảy tệp MP4 bị ghi "
    "thời lượng 0 đều có thời lượng dương trong phần đầu tệp (container). Thứ ba, trên biến mục tiêu chính, văn bản đặc "
    "cao hơn văn bản thưa +0.038 Spearman trung bình theo lần chia (KTC 95% [+0.006, +0.067]); các kiểm tra khớp số chiều "
    "và đổi lần chụp chưa cho phép kết luận về cách diễn giải mức tăng này, và không có bằng chứng về cải thiện trong cùng "
    "một người sáng tạo hay ở nhóm 10% đứng đầu. Đóng góp của bài là một phép rà soát có thể tái lập về đơn vị đánh giá, "
    "trạng thái ghi nhận và biến mục tiêu xếp hạng. Độ lớn các hiệu ứng chỉ đúng với bộ dữ liệu này; thiết kế rà soát có "
    "thể áp dụng cho các bộ đánh giá khác xây dựng từ nội dung thu thập tự động.",
    "Từ khóa:",
    "AI đáng tin cậy · đánh giá tách biệt người sáng tạo · rà soát phép đo · siêu dữ liệu bị thiếu · xếp hạng mức tiếp cận TikTok")

# ---------------------------------------------------------------- 1 Introduction
d.h1("1", "Giới thiệu")
d.p("Các nghiên cứu về mức tương tác của video ngắn thường báo cáo một điểm số duy nhất cho cả tập bài đăng. Điểm số đó "
    "phụ thuộc vào ba yếu tố: những người sáng tạo nào nằm ở mỗi phía của phép đánh giá, biến mục tiêu đo điều gì, và "
    "siêu dữ liệu đầu vào đáng tin đến đâu. Nếu chia ngẫu nhiên theo video, các bài của cùng một người sáng tạo có thể "
    "vừa nằm trong tập huấn luyện vừa nằm trong tập kiểm tra; khi đó điểm số không trực tiếp cho biết mô hình xếp hạng "
    "tốt đến đâu các bài của những người sáng tạo mà nó chưa từng gặp. Các số đếm tích lũy được thu thập khi bài đăng có "
    "tuổi khác nhau là những quan sát hồi cứu, không phải kết quả tại một mốc dự báo chung. Cuối cùng, một trường siêu dữ "
    "liệu mang lỗi mã hóa âm thầm có thể trông như một tín hiệu dự đoán.")
d.p("Chúng tôi nghiên cứu ba vấn đề này trên bộ dữ liệu tiếng Việt công khai ViTIED [3], dùng toàn bộ 9,114 bài đăng của "
    "384 người sáng tạo trong hai tệp đã phát hành. Đầu vào chỉ gồm những thuộc tính mô tả chính bài đăng và được ghi lại "
    "trong các lần thu thập: thời điểm đăng, thời lượng video theo dữ liệu ghi nhận, và nội dung chú thích kèm hashtag. "
    "Cũng như mọi trường khác, thời lượng được quan sát tại thời điểm thu thập, nên chưa xác lập được rằng trường này đã "
    "có sẵn khi bài được đăng. Chúng tôi cố ý không dùng bất kỳ chú giải nào về nội dung video do máy tạo ra. Phân tích "
    "đặt ra bốn câu hỏi chính và một phần mở rộng của RQ2 được bổ sung sau khi đã xem kết quả (post hoc):")
d.bullet("<b>RQ1:</b> Điểm xếp hạng đo được thay đổi bao nhiêu khi phép đánh giá tách biệt người sáng tạo thay vì tách theo bài đăng?")
d.bullet("<b>RQ2:</b> Trường thời lượng mang bao nhiêu tín hiệu của siêu dữ liệu thời điểm đăng, và riêng chỉ báo “thời lượng bị ghi bằng 0” mang bao nhiêu?")
d.bullet("<b>RQ2b (post hoc):</b> Các biến kiểm soát đo được về quá trình ghi nhận và việc bài thiếu chú thích làm thay đổi các so sánh về thời lượng và về văn bản như thế nào?")
d.bullet("<b>RQ3:</b> Khi đánh giá tách biệt người sáng tạo, văn bản (chú thích và hashtag) có bổ sung thông tin xếp hạng ngoài siêu dữ liệu hay không, xét ở mức gộp, trong cùng một người sáng tạo, hoặc ở nhóm 10% đứng đầu?")
d.bullet("<b>RQ4:</b> Các kết luận có thay đổi không khi biến mục tiêu là mức tăng lượt xem giữa các lần thu thập thay cho lượt xem tích lũy trên giờ?")
d.run_in("Đóng góp.",
    "Chúng tôi đóng góp (1) một phép rà soát đơn vị đánh giá bằng các giao thức tương ứng nhau, kèm đối chứng hoán vị văn "
    "bản trong từng người sáng tạo; (2) một phép rà soát phép đo thời lượng, tách giá trị được ghi khỏi trạng thái bị ghi "
    "bằng 0, và mở rộng bằng các chẩn đoán theo người sáng tạo, theo thời gian và theo mức đầy đủ của chú thích; và (3) một "
    "cách đánh giá xếp hạng phân biệt mối liên hệ gộp, thứ tự trong cùng một người sáng tạo và khả năng truy xuất nhóm 10% "
    "đứng đầu. Đây là các chẩn đoán cho bộ đánh giá trên một bộ dữ liệu, không phải một kiến trúc dự đoán mới. Bài học có "
    "thể áp dụng rộng hơn là cần rà soát quá trình quan sát dữ liệu và đơn vị đánh giá trước khi diễn giải một mức tăng "
    "điểm biểu kiến là đóng góp của nội dung.")

# ---------------------------------------------------------------- 2 Related work
d.h1("2", "Các nghiên cứu liên quan")
d.run_in("Nội dung và mức độ phổ biến.",
    "Dự đoán mức độ phổ biến phụ thuộc vào cửa sổ quan sát và biến mục tiêu: dự báo từ số đếm ban đầu [1] và ước lượng ở "
    "các mốc thời gian tùy ý [2] giải quyết những bài toán khác với xếp hạng tốc độ hồi cứu. Các mô hình cho video cực ngắn "
    "học biểu diễn tiềm ẩn đa phương thức [15] hoặc bổ sung ngữ cảnh truy xuất được vào dự đoán [16]. Nghiên cứu dự đoán "
    "trên Instagram theo từng hồ sơ cũng phân biệt hiệu quả của các bài trong cùng một hồ sơ với mức độ phổ biến nói chung "
    "[17]. ViTIED cung cấp một bộ dữ liệu TikTok tiếng Việt và một khung dự đoán [3]; một bộ đánh giá tiếng Việt khác khảo "
    "sát số tương tác trên mỗi lượt xem trong các cửa sổ thời gian ở cấp người sáng tạo [4]. Khung ViTIED gốc dùng một cách "
    "đánh giá khác với phép rà soát của chúng tôi (toàn bộ bài đã phát hành, tách biệt người sáng tạo). Vì vậy điểm số của "
    "nó chỉ là bối cảnh cho bộ dữ liệu, không phải mốc so sánh trực tiếp. Nói chung, khác biệt về nhóm bài, chú giải, biến "
    "mục tiêu và cách chia dữ liệu không cho phép so sánh trực tiếp hiệu năng giữa các nghiên cứu này.")
d.run_in("Khởi đầu lạnh và đơn vị đánh giá.",
    "Hệ gợi ý dựa trên nội dung dùng thuộc tính của đối tượng khi chưa có lịch sử tương tác [18]; gợi ý hashtag cho video "
    "ngắn cũng xét đến người dùng khởi đầu lạnh [19]. Bài toán của chúng tôi thì xếp hạng các bài của những người sáng tạo "
    "bị giữ ngoài quá trình khớp mô hình; nó không dùng lịch sử sở thích của người dùng và không dùng biến mục tiêu của "
    "gợi ý cá nhân hóa. Với các quan sát phụ thuộc lẫn nhau, kiểm định chéo cần khớp với đơn vị mà mô hình được kỳ vọng "
    "khái quát hóa [8]; các nghiên cứu về rò rỉ dữ liệu giải thích vì sao một cách chia thuận lợi có thể đang trả lời một "
    "câu hỏi khác [9,10]. Do đó chúng tôi so sánh giao thức chia ngẫu nhiên theo bài với giao thức chia theo nhóm người "
    "sáng tạo, và đánh giá riêng thứ tự bài trong từng người sáng tạo thuộc tập kiểm tra.")
d.run_in("Phép đo và dữ liệu thiếu.",
    "Lượt xem, mức chú ý và mức tương tác là những khái niệm khác nhau: các nghiên cứu về thời gian xem trên YouTube [6], "
    "về tỷ lệ xem trên SnapUGC [5] và về hành vi ở mức từng lượt tiếp xúc với video ngắn [7] đều dùng thông tin mà ViTIED "
    "không có. Các phương pháp xử lý giá trị thiếu cho bài toán dự đoán có thể khai thác quy luật quan sát [20], nhưng khi "
    "quá trình ghi nhận thay đổi thì việc thiếu dữ liệu mang thông tin có thể trở nên không ổn định [14]. Đóng góp của "
    "chúng tôi là một phép rà soát thực nghiệm rủi ro này trên một bộ dữ liệu video ngắn công khai, gồm cả việc bài thiếu "
    "chú thích lẫn cách mã hóa thời lượng.")

# ---------------------------------------------------------------- 3 Data and design
d.h1("3", "Dữ liệu và thiết kế nghiên cứu")
d.h2("3.1", "Bộ dữ liệu và nguồn gốc")
d.p("ViTIED phát hành hai tệp CSV gồm các bài TikTok công khai, được thu thập cho mục đích nghiên cứu học thuật [3].<fn/> "
    "Hai tệp có 7,409 bài thuộc nhóm ban đầu và 1,705 bài thuộc nhóm theo dõi liên tục (streaming), mã bài không trùng nhau, "
    "và có 348 người sáng tạo xuất hiện ở cả hai tệp. Tệp ban đầu có bốn lần chụp (snapshot) cho mỗi bài; tệp streaming có ba "
    "lần (riêng một bài có hai lần). Chúng tôi giữ lần chụp muộn nhất của mỗi bài, thu được 9,114 bài của 384 người sáng "
    "tạo. Các lần thu thập trải từ ngày 23 tháng 6 đến ngày 2 tháng 7 năm 2025. Biến nhóm dữ liệu (ban đầu/streaming) bị "
    "loại khỏi các tập đặc trưng cố định và chỉ dùng trong các chẩn đoán về quá trình ghi nhận. Số đếm ở tệp streaming "
    "thường là chuỗi hiển thị đã làm tròn: 1,111 giá trị lượt xem ở lần chụp muộn nhất có dạng này. Một bộ phân tích chung "
    "chuyển các hậu tố như <tt>K</tt>/<tt>M</tt> thành số, coi <tt>Share</tt> là giá trị thiếu (258 bài ở lần chụp muộn "
    "nhất), và suy ra thời lượng, văn bản đã làm sạch và các đặc trưng thời điểm đăng theo cùng một cách cho cả hai tệp. "
    "Giờ đăng và thứ trong tuần dùng mốc thời gian UTC+07:00 của nguồn; tuổi bài là hiệu giữa hai thời điểm UTC. Số đếm bị "
    "làm tròn vẫn là một hạn chế của nguồn dữ liệu. Chúng tôi phân tích các tệp CSV công khai như dữ liệu thứ cấp; việc "
    "phát hành chúng không cấp quyền phân phối lại video gốc.")
d.p("Trường thời lượng là <tt>00:00</tt> hoặc <tt>0</tt> ở 4,704 bài (51.6%). Tất cả 383 bài có URL dạng bài ảnh đều bị ghi "
    "như vậy, nhưng 49.5% số bài có URL dạng video cũng thế, và 1,074 bài bị ghi 0 lại có thời lượng dương ở một lần thu "
    "thập khác của cùng bài. Vì vậy số 0 là một trạng thái ghi nhận không rõ nguyên nhân, không phải độ dài đo được; chúng "
    "tôi gọi các bản ghi này là <i>bị ghi bằng 0</i> (zero-coded) và không diễn giải chúng là video dài 0 giây hay dưới một "
    "giây. Một chỉ mục media đã lưu có tệp MP4 của 4,348 bài trong bộ dữ liệu, trong đó có 858 bài video bị ghi 0 ở lần "
    "chụp muộn nhất. Một kiểm tra chẩn đoán có chọn lọc đo trực tiếp bảy tệp bị ghi 0 trong số này và bảy tệp đối chứng có "
    "thời lượng dương, từ phần đầu tệp MP4; đây không phải mẫu đại diện và không phải một nhóm mô hình hóa mới. Bảng 1 nêu "
    "quy mô của bộ dữ liệu.")
d.caption("Bảng 1.", "Quy mô bộ dữ liệu (lần chụp muộn nhất của mỗi bài). Tuổi là số giờ từ lúc đăng đến lần thu thập đó.", keep_next=True)
d.table([["Tập con", "Số bài", "Số người sáng tạo", "Bị ghi 0 (%)", "Tuổi trung vị (giờ)"],
         ["Toàn bộ dữ liệu", "9,114", "384", "51.6", "590.0"],
         ["Nhóm ban đầu (tệp huấn luyện)", "7,409", "372", "51.4", "543"],
         ["Nhóm streaming (tệp streaming)", "1,705", "360", "52.6", "877"]],
        [4.6, 1.6, 2.4, 1.8, 2.4])
d.spacer(6)

d.h2("3.2", "Định nghĩa biến mục tiêu")
d.p("Biến mục tiêu chính là một đại lượng thay thế cho tốc độ hồi cứu, với các trọng số kinh nghiệm cố định:")
rm = d.mr
y_line = (d.msub(rm("y"), rm("i")) + rm("=") + rm("log", True) + d.mdelim(
              rm("1+") + d.mfrac(
                  rm("min", True) + d.mdelim(d.msub(rm("W"), rm("i")) + rm(",") + d.msubsup(rm("q"), rm(".99", True), rm("train", True))),
                  rm("max", True) + d.mdelim(d.msub(rm("T"), rm("i")) + rm(",") + rm("1 h", True)))))
w_line = (d.msub(rm("W"), rm("i")) + rm("=") + d.msub(rm("V"), rm("i")) + rm("+3") + d.msub(rm("L"), rm("i")) +
          rm("+5") + d.msub(rm("C"), rm("i")) + rm("+7") + d.msub(rm("S"), rm("i")) + rm("+4") + d.msub(rm("F"), rm("i")))
d.equation([y_line, w_line], "(1)")
d.p("trong đó <i>V, L, C, S, F</i> lần lượt là số lượt xem, thích, bình luận, chia sẻ và lưu quan sát được; <i>T<sub>i</sub></i> "
    "là thời gian từ lúc đăng đến lần thu thập của dòng đó; ngưỡng cắt là phân vị 99 của phần huấn luyện ngoài; và các giá "
    "trị chia sẻ bị thiếu được điền bằng trung vị của phần huấn luyện. Các trọng số kinh nghiệm cố định này được dùng "
    "xuyên suốt và không được học từ người xem. Lượt xem chiếm ưu thế trong <i>W</i>: trên toàn bộ dữ liệu (ngưỡng cắt tính "
    "trên mọi bài, chỉ cho phép kiểm tra mô tả này), hệ số tương quan hạng của <i>y</i> với lượt xem trên giờ không bị cắt "
    "là 0.9988. Vì vậy chúng tôi hiểu <i>y</i> là một đại lượng thay thế cho <i>tốc độ trung bình hồi cứu do lượt xem chi "
    "phối</i>, không phải mức giữ chân hay mức hài lòng của khán giả. Tuổi trung vị của bài là 590.0 giờ (khoảng 30.8–22,403.6 "
    "giờ), và thời điểm đăng với tuổi bài gần như cộng tuyến hoàn toàn (Spearman <i>ρ</i> = −0.993). Biến mục tiêu phụ "
    "<i>y</i><sup>(2)</sup> = log(1 + <i>V<sub>i</sub></i>/max(<i>T<sub>i</sub></i>, 1 h)) không có ngưỡng cắt. Cho phần "
    "tăng trưởng (RQ4), chúng tôi dùng hai biến mục tiêu tính giữa các lần thu thập: log[1 + min{(<i>V</i><sub>last</sub> − "
    "<i>V</i><sub>first</sub>)/Δ<i>t</i>, <i>q</i>}] trên các bài có ít nhất 24 giờ giữa hai lần thu thập (9,009 bài), và cùng "
    "đại lượng đó tính đến lần chụp gần nhất với mốc 48 giờ sau lần đầu (1,889 bài, cửa sổ 42–54 giờ). Với các biến mục "
    "tiêu này, các trường thời lượng lấy từ lần chụp đầu, nên không có thông tin của lần thu thập sau lọt vào đầu vào. "
    "Mức tăng được đo ở các tuổi ban đầu không bằng nhau và không phải là một phép dự báo.")

d.h2("3.3", "Các tập đặc trưng đầu vào")
d.p("Chúng tôi so sánh ba tập đầu vào cố định (Bảng 2). Tập A có sáu đặc trưng siêu dữ liệu (thời điểm đăng và thời lượng "
    "ghi nhận): thời lượng tính bằng giây, giờ đăng, sin và cos của giờ đăng, thứ trong tuần và một chỉ báo cuối tuần. Ở chế "
    "độ chính (chế độ đánh dấu, flag), chỉ báo “thời lượng bị thiếu” được thêm làm một cột đầu vào nữa, nên các mô hình dùng "
    "7, 27 và 391 cột cho A, B và " + BE5 + " (Bảng 2). Tập B thêm văn bản: chuỗi chú thích và chuỗi hashtag được vector hóa "
    "riêng bằng TF–IDF với từ vựng 500 từ (tần suất tài liệu tối thiểu là ba) rồi giảm xuống mười chiều SVD; bộ vector hóa "
    "và SVD chỉ được khớp trên phần huấn luyện ngoài. Tập " + BE5 + " thay 20 cột SVD bằng vector nhúng E5-small đa ngôn ngữ "
    "384 chiều đã đóng băng [12] của văn bản ghép chú thích và hashtag (tiền tố <tt>query:</tt>, gộp trung bình có mặt nạ, "
    "chuẩn hóa L2, không tinh chỉnh). E5 được tính lại cho mọi bài; cấu hình và mã băm của văn bản và vector nhúng đã được "
    "ghi lại, nhưng không lưu lại phiên bản chính xác của mô hình. Các số đếm tại thời điểm thu thập (người theo dõi, tổng "
    "số của người sáng tạo, số lần dùng nhạc, các số đếm tương tác) và tuổi bài bị loại khỏi mọi tập. Vì E5 là một biểu diễn "
    "đã huấn luyện sẵn, chúng tôi báo cáo nó như một kiểm tra độ nhạy về cách biểu diễn văn bản, không phải một thước đo đã "
    "được kiểm chứng của nội dung.")
d.caption("Bảng 2.", "Các tập đầu vào cố định. Số đếm tại thời điểm thu thập và tuổi bài bị loại khỏi mọi tập. Số trong ngoặc là "
          "số cột ở chế độ đánh dấu, nơi có thêm chỉ báo thời lượng bị thiếu.", keep_next=True)
d.table([["Tập", "Thông tin", "Số đặc trưng"],
         ["A", "Thời điểm đăng và thời lượng ghi nhận", "6 (7)"],
         ["B", "A + TF–IDF/SVD của chú thích và hashtag (10+10)", "26 (27)"],
         [BE5, "A + vector nhúng E5-small đã đóng băng của chú thích và hashtag", "390 (391)"]],
        [1.4, 8.0, 2.2], aligns=["l", "l", "r"])
d.spacer(6)
d.run_in("Xử lý thời lượng.",
    "Chúng tôi định nghĩa bảy cách xử lý thời lượng (được đánh giá ở Bảng 4). <i>Giữ nguyên</i> giữ thời lượng đã ghi. "
    "<i>Đánh dấu</i> (cách chính) thay các giá trị bị ghi 0 bằng giá trị thiếu và thêm một chỉ báo; CatBoost xử lý giá trị "
    "thiếu sẵn có, còn Ridge điền bằng trung vị của phần huấn luyện. <i>Bỏ</i> loại cả hai cột. <i>Điền bù</i> lấp số 0 bằng "
    "một giá trị dương ở lần thu thập khác và đánh dấu các số 0 còn lại; cách này dùng thông tin về sau nên chỉ là phép kiểm "
    "tra độ nhạy. <i>Ảnh</i> thêm chỉ báo URL bài ảnh vào thời lượng giữ nguyên. Hai cách còn lại giữ chỉ báo số 0 gốc nhưng "
    "bỏ giá trị hoặc điền bù giá trị. Hình 1b vẽ sáu cách, không gồm cách “ảnh”.")

d.h2("3.4", "Phương sai giữa người sáng tạo và mức tập trung ở nhóm 10% đứng đầu")
d.p("Phân rã hiệu ứng ngẫu nhiên một chiều của <i>y</i> cho ICC = 0.756, nghĩa là phần lớn phương sai được mô hình hóa nằm "
    "giữa các người sáng tạo. Các bài thuộc nhóm 10% đứng đầu tập trung ở ít người: hệ số Gini = 0.781, 49.7% số người "
    "sáng tạo không có bài nào trong nhóm này, và 28 người sáng tạo chiếm một nửa số bài của nhóm. Đây là các thống kê mô tả "
    "cho biến mục tiêu hồi cứu này; chúng không xác định một hiệu ứng nhân quả của người sáng tạo. Chúng là lý do để báo "
    "cáo riêng xếp hạng gộp, xếp hạng trong cùng một người sáng tạo và xếp hạng ở nhóm 10% đứng đầu.")

# ---------------------------------------------------------------- 4 Protocol
d.h1("4", "Quy trình thực nghiệm")
d.run_in("Chia dữ liệu.",
    "Năm hạt giống <tt>GroupShuffleSplit</tt> (42, 123, 456, 789, 1010) chia 384 người sáng tạo thành 307 người huấn luyện "
    "và 77 người kiểm tra, không có người nào trùng nhau giữa hai phía trong mỗi lần chia. Người sáng tạo ở tập kiểm tra lặp "
    "lại giữa các hạt giống, nên năm điểm số này không phải năm mẫu độc lập. Việc điền giá trị thiếu, ngưỡng cắt của biến "
    "mục tiêu, bộ vector hóa văn bản và mọi bước khớp mô hình chỉ dùng phần huấn luyện ngoài. Một phép rà soát giao thức "
    "riêng so sánh <tt>KFold</tt>(5) theo bài với <tt>GroupKFold</tt>(5) theo người sáng tạo. Trung bình của cách chia theo "
    "nhóm là 0.375 cho tập B, trong khi trung bình của chuẩn đánh giá chính (chia ngẫu nhiên lặp lại) là 0.388; các khoảng "
    "chênh chỉ được tính trong phép rà soát năm-fold khớp nhau. Người sáng tạo ở tập kiểm tra không có bài trong tập huấn "
    "luyện và các tổng số ở cấp tài khoản bị loại, nên không thể có mô hình cơ sở dựa trên lịch sử người sáng tạo mà không "
    "rò rỉ nhãn kiểm tra; các mốc ngẫu nhiên bên dưới và mô hình chỉ có chỉ báo trong Bảng 5 đóng vai trò mốc tham chiếu đơn giản.")
d.run_in("Mô hình.",
    "CatBoost [11] dùng 500 vòng lặp, tốc độ học 0.05, độ sâu 6, hàm mất mát RMSE và hạt giống 0. Một mô hình Ridge chuẩn "
    "hóa [21], với hệ số phạt chọn từ 20 giá trị cách đều theo thang logarit bằng kiểm định chéo năm-fold theo nhóm người "
    "sáng tạo, làm mốc tuyến tính cho tập A và B. Siêu tham số được cố định, không chỉnh trên các fold kiểm tra. Bản cài "
    "đặt trên CPU dùng Python 3.10, CatBoost 1.2 và scikit-learn 1.7; phần trích xuất E5 dùng PyTorch và Transformers. "
    "Phiên bản cài đặt chính xác được ghi trong tài liệu tái lập. Một bản cài đặt A/B độc lập tái tạo trung bình các lần "
    "chia với sai lệch khoảng 0.005 về <i>ρ</i>; sai lệch này khác với bất định do lấy mẫu.")
d.run_in("Chỉ số và suy luận.",
    "Chênh lệch điểm chính là trung bình của các hiệu Spearman <i>ρ</i> trên tập kiểm tra qua năm lần chia tách biệt người "
    "sáng tạo. Chúng tôi cũng báo cáo Spearman sau khi căn giữa biến mục tiêu và dự đoán trong từng người sáng tạo của tập "
    "kiểm tra (chỉ với người có ít nhất hai bài và giá trị không hằng), cùng với truy xuất nhóm 10% đứng đầu. Gọi "
    "<m>𝒜</m><sub><i>s</i></sub> là tập các lượt xuất hiện trong tập kiểm tra (<i>s, i</i>) ở hạt giống <i>s</i>, và "
    "<m>𝒜 = ⊎<sub>s</sub> 𝒜<sub>s</sub></m>. Nhãn giữ ngưỡng cắt riêng của phần huấn luyện trong từng lần chia. Với mỗi đặc tả "
    "mô hình/đầu vào <i>m</i>, gọi <i>R<sub>m</sub></i>(<i>D</i>) là Spearman trên <i>D</i>, dùng hạng trung bình cho các giá "
    "trị bằng nhau. Với mô hình ứng viên <i>c</i> và mô hình cơ sở <i>b</i>,")
A = rm("𝒜"); As = d.msub(A, rm("s"))
Rc = lambda x: d.msub(rm("R"), rm("c")) + d.mdelim(x)
Rb = lambda x: d.msub(rm("R"), rm("b")) + d.mdelim(x)
d.equation([d.msub(d.mhat(rm("Δ")), rm("pool", True)) + rm("=") + Rc(A) + rm("−") + Rb(A),
            d.msub(d.mhat(rm("Δ")), rm("seed", True)) + rm("=") + d.mfrac(rm("1"), rm("S")) +
            d.msum(rm("s=1"), rm("S"), rm("[") + Rc(As) + rm("−") + Rb(As) + rm("]"))], "(2)")
d.p("Có ba cách tóm tắt khác nhau cho xếp hạng trong cùng một người sáng tạo. Bảng chính lấy trung bình qua năm lần chia của "
    "Spearman đã căn giữa, trong đó biến mục tiêu thô và dự đoán được căn giữa riêng trong từng người sáng tạo ở từng lần "
    "chia. Điểm “lượt xuất hiện nối nhau” thì chỉ căn giữa một lần sau khi nối mọi lượt xuất hiện ở tập kiểm tra. Spearman "
    "vĩ mô lấy trung bình các tương quan riêng của từng người sáng tạo có ít nhất mười bài trong tập kiểm tra, mỗi người đủ "
    "điều kiện có trọng số bằng nhau. Chúng tôi báo cáo cách đầu làm mức chính cho xếp hạng trong cùng một người sáng tạo; "
    "hai cách sau là chẩn đoán mô tả và không nhất thiết trùng nhau.")
d.p("Chênh lệch trung bình theo lần chia <i>Δ̂</i><sub>seed</sub> là đại lượng chính của phép rà soát; <i>Δ̂</i><sub>pool</sub> trên 9,096 "
    "lượt xuất hiện của 6,218 bài thuộc 264 người sáng tạo là một chẩn đoán riêng. Việc đổi đại lượng này được quyết định "
    "sau khi xem phân tích gộp trước đó và không được đăng ký trước. Cách gộp đo thứ tự trên các lượt xuất hiện ở tập kiểm "
    "tra, còn trung bình theo lần chia lấy trung bình của các mô hình được khớp riêng. Thang dự đoán và ngưỡng cắt của biến "
    "mục tiêu khác nhau giữa các lần chia có thể ảnh hưởng đến thứ tự khi gộp. Các lượt xuất hiện này không độc lập. Mỗi "
    "trong 2,000 lần lấy mẫu bootstrap theo cặp lấy mẫu lại các người sáng tạo duy nhất từ hợp của họ và áp dụng cùng số "
    "lần lặp cho mọi lượt xuất hiện ở các hạt giống. Chúng tôi tính lại chênh lệch theo cặp trong từng lần chia và lấy trung "
    "bình năm chênh lệch cho mỗi lần lấy mẫu. Khoảng phân vị 95% danh nghĩa dùng phân vị 2.5 và 97.5. Khoảng 97.5% đã hiệu "
    "chỉnh Bonferroni (phân vị 1.25–98.75) áp dụng cho hai chênh lệch chính theo lần chia, B−A và " + BE5 + "−B (CatBoost, "
    "biến mục tiêu chính, chế độ đánh dấu). Các khoảng khác đã lưu trong bài ban đầu được tính cho các chênh lệch gộp và được "
    "ghi nhãn như vậy. Suy luận mang tính thăm dò và có điều kiện theo các mô hình đã khớp và các lần chia được dùng lại.")
d.run_in("Chẩn đoán quá trình ghi nhận (post hoc).",
    "Chúng tôi tóm tắt tình trạng bị ghi 0 và thiếu chú thích theo người sáng tạo, nhóm dữ liệu, ngày thu thập muộn nhất và "
    "tứ phân vị tuổi bài. Chú thích bị thiếu nghĩa là chú thích nguồn trống hoặc chỉ gồm khoảng trắng trong bảng chuẩn đánh "
    "giá. Các lần khớp CatBoost bổ sung dùng cùng năm lần chia tách biệt người sáng tạo và cùng cách tạo biến mục tiêu trên "
    "phần huấn luyện. Các biến kiểm soát gồm log tuổi bài, nhóm dữ liệu, ngày và giờ thu thập, giờ đăng và thứ trong tuần; "
    "chúng tôi thêm các chỉ báo thời lượng và thiếu chú thích riêng rẽ và đồng thời. Cả bốn nhánh dùng cấu hình CatBoost "
    "chính cố định. Mọi so sánh về quá trình ghi nhận đều có khoảng bootstrap theo người sáng tạo 95% danh nghĩa và nằm "
    "ngoài hai chênh lệch chính; các chẩn đoán này không phải một họ kiểm định xác nhận thứ hai. Để kiểm tra phần tăng nhờ "
    "văn bản sau các kiểm soát này, chúng tôi cũng thêm log tuổi, nhóm dữ liệu, ngày và giờ thu thập vào từng tập A/B/E5 gốc "
    "ở chế độ đánh dấu (giữ các đặc trưng thời điểm đăng của tập đó). Riêng biệt, chúng tôi thêm một chỉ báo thiếu chú thích "
    "tường minh vào từng tập gốc mà không thêm các kiểm soát khác. Chúng tôi so sánh B−A và E5−B trong từng đặc tả khớp "
    "nhau, và bootstrap sự thay đổi của mỗi mức tăng so với đặc tả gốc, dùng cùng các người sáng tạo được lấy mẫu lại. Phép "
    "kiểm tra bất đối xứng B−(A + cờ chú thích) hỏi liệu việc nêu rõ tình trạng thiếu chú thích ngay trong mô hình cơ sở "
    "siêu dữ liệu có làm giảm mức tăng biểu kiến của văn bản hay không. Một phép kiểm tra mô tả riêng trên toàn bộ dữ liệu "
    "loại ảnh hưởng của hiệu ứng cố định theo người sáng tạo, nhóm dữ liệu, ngày thu thập và một spline bậc ba theo log tuổi "
    "(năm nút) khỏi hạng trung bình của biến mục tiêu và của chỉ báo; tương quan phần dư tóm tắt mối liên hệ hạng tuyến tính "
    "còn lại. Các kiểm soát tại thời điểm thu thập này dùng để chẩn đoán quá trình ghi nhận, không dùng để xác định các đầu "
    "vào có sẵn khi đăng bài.")
d.run_in("Truy xuất và mốc ngẫu nhiên.",
    "Với <i>n</i> lượt xuất hiện ở tập kiểm tra, đặt <i>k</i> = max(1, ⌈0.1<i>n</i>⌉). Precision là phần giao của tập <i>k</i> bài "
    "đứng đầu thực tế và dự đoán, chia cho <i>k</i>. NDCG dùng độ lợi tuyến tính đã dịch về giá trị nhỏ nhất <i>g<sub>i</sub></i> = "
    "<i>y<sub>i</sub></i> − min <i>y</i>, hệ số chiết khấu logarit <i>w<sub>r</sub></i> = 1/log<sub>2</sub>(<i>r</i>+1) và độ lợi chiết "
    "khấu lý tưởng <i>Z</i> [13]. NDCG lấy trung bình trên các điểm dự đoán bằng nhau và bằng 0 nếu <i>Z</i> = 0; còn precision "
    "dùng cách chọn theo <tt>argsort</tt> của NumPy tại các giá trị bằng nhau ở ranh giới. Với thứ tự ngẫu nhiên đều, precision "
    "kỳ vọng là <i>k/n</i> và NDCG kỳ vọng là <i>ḡ</i> Σ<sub>r=1</sub><sup>k</sup> <i>w<sub>r</sub></i>/<i>Z</i>. Các kỳ vọng tham "
    "chiếu này đã được kiểm tra với các hoán vị có hạt giống.")

# ---------------------------------------------------------------- 5 Results
d.h1("5", "Kết quả")
d.h2("5.1", "RQ1: ảnh hưởng của đơn vị đánh giá")
d.p("Với năm fold ở cả hai giao thức, điểm CatBoost chia ngẫu nhiên theo bài và chia theo người sáng tạo trên biến mục tiêu "
    "chính chênh nhau ít khi chỉ dùng siêu dữ liệu (tập A: 0.355 so với 0.346, chênh +0.01), nhưng chênh nhiều khi có văn bản "
    "TF–IDF/SVD (tập B: 0.572 so với 0.375, chênh +0.20) và chênh vừa phải khi có văn bản E5 (" + BE5 + ": 0.496 so với 0.413, "
    "chênh +0.08); xem Bảng 3 và Hình 1a. Các bài thuộc tập kiểm tra của hai giao thức khác nhau, nên các khoảng chênh chỉ là "
    "so sánh mô tả giữa hai giao thức, không phải ước lượng mức rò rỉ.")
d.figure(str(HERE / "fig1_vi.png"), 11.6)
d.caption("Hình 1.", "(a) <i>ρ</i> của CatBoost theo hai giao thức năm-fold, chia theo người sáng tạo và chia ngẫu nhiên theo bài; "
          "các bài kiểm tra của hai giao thức khác nhau nên khoảng chênh chỉ mang tính mô tả. (b) <i>ρ</i> trung bình trên tập "
          "kiểm tra qua năm lần chia tách biệt người sáng tạo, cho ba tập đầu vào dưới sáu cách xử lý thời lượng (trong bảy "
          "cách ở Bảng 4, bỏ cách “giữ nguyên + chỉ báo ảnh”). Các điểm được dịch dọc để dễ nhìn; giữ lại chỉ báo số 0 khôi "
          "phục phần lớn giá trị đã mất.")
d.spacer(4)
d.p("Để xem khoảng chênh này phản ánh nội dung văn bản của từng bài hay phong cách văn bản ở cấp người sáng tạo, chúng tôi "
    "hoán vị nguyên các hàng đặc trưng văn bản giữa các bài của cùng một người sáng tạo, riêng trong phần huấn luyện và phần "
    "kiểm tra (ba hạt giống hoán vị). Cách này giữ phân phối văn bản của từng người sáng tạo nhưng xóa sự tương ứng với bài "
    "cụ thể. <i>ρ</i> của cách chia ngẫu nhiên theo bài chỉ giảm xuống 0.561 với B và 0.484 với " + BE5 + ", nên khoảng chênh "
    "vẫn còn (+0.187 và +0.083), còn điểm chia theo người sáng tạo thay đổi tối đa 0.012. Kết quả phù hợp với việc đặc trưng "
    "văn bản chủ yếu đóng vai trò “dấu hiệu nhận diện” người sáng tạo, nhưng không chứng minh cơ chế đó: chủ đề, khán giả "
    "hay chất lượng ở cấp người sáng tạo cũng sẽ cho kết quả tương tự.")
d.caption("Bảng 3.", "<i>ρ</i> của CatBoost năm-fold khi chia ngẫu nhiên theo bài và khi chia theo người sáng tạo, trên biến mục tiêu "
          "chính (chế độ đánh dấu); các tập kiểm tra của hai cách khác nhau.", keep_next=True)
d.table([["Tập", "<i>ρ</i> chia theo bài (SD)", "<i>ρ</i> chia theo người sáng tạo (SD)", "Chênh"],
         ["A", "0.355 (0.007)", "0.346 (0.051)", "+0.01"],
         ["B", "0.572 (0.011)", "0.375 (0.046)", "+0.20"],
         [BE5, "0.496 (0.014)", "0.413 (0.056)", "+0.08"]],
        [1.6, 3.6, 4.6, 1.8])
d.spacer(6)

d.h2("5.2", "RQ2: thời lượng và chỉ báo thời lượng bị ghi bằng 0")
d.p("Trong các đặc tả đã khớp, cách xử lý thời lượng làm điểm thay đổi nhiều hơn so với sự khác nhau giữa hai cách biểu diễn "
    "văn bản (Bảng 4). Hiệu “đánh dấu trừ bỏ” có trung bình bootstrap 0.281 [0.213, 0.347] cho A, 0.166 [0.116, 0.216] cho B "
    "và 0.109 [0.067, 0.151] cho " + BE5 + " (khoảng phân vị 95%). Các tóm tắt về thời lượng này là trung bình bootstrap, không "
    "phải ước lượng gộp ban đầu. Hai cách “chỉ có chỉ báo” và “giữ chỉ báo” giúp tách trạng thái ghi nhận khỏi giá trị được "
    "ghi. Đây là các phép loại bỏ thành phần phụ thuộc vào mô hình, không phải quy kết nhân quả. Bảng 5 gồm các mốc chỉ có "
    "chỉ báo và chỉ có thời gian. Khi thêm thời gian vào chỉ báo, trung bình theo lần chia là −0.000 nhưng trung bình bootstrap "
    "là +0.083 [+0.049, +0.116]; vì vậy không thể khẳng định có thêm tín hiệu từ thời gian. Mô hình chỉ có chỉ báo chỉ cho "
    "hai mức dự đoán trong mỗi lần chia. Giữa các lần chia, các mức này khác nhau, nên việc nối các lần chia lại làm thay đổi "
    "thứ tự giữa các lần chia và cấu trúc các giá trị bằng nhau trước khi lấy mẫu lại người sáng tạo. Do đó chênh lệch gộp "
    "khác với trung bình của các chênh lệch trong từng lần chia; chúng tôi chưa tách riêng được liệu các giá trị bằng nhau "
    "có phải nguyên nhân duy nhất của sự khác biệt này hay không.")
d.caption("Bảng 4.", "<i>ρ</i> trung bình trên tập kiểm tra (năm lần chia tách biệt người sáng tạo, CatBoost, biến mục tiêu chính) "
          "dưới bảy cách xử lý thời lượng. Chênh lệch giữa các hàng là chênh lệch trung bình theo lần chia; phần văn bản báo cáo "
          "trung bình bootstrap theo cặp với khoảng 95%, hơi khác.", keep_next=True)
d.table([["Cách xử lý thời lượng", "A", "B", BE5],
         ["Giữ nguyên", "0.362", "0.391", "0.431"],
         ["Đánh dấu (cách chính)", "0.361", "0.388", "0.426"],
         ["Bỏ giá trị và chỉ báo", "0.087", "0.223", "0.321"],
         ["Điền bù, đánh dấu các số 0 còn lại", "0.329", "0.354", "0.400"],
         ["Giữ nguyên + chỉ báo URL bài ảnh", "0.359", "0.387", "0.430"],
         ["Bỏ giá trị, giữ chỉ báo", "0.316", "0.365", "0.414"],
         ["Điền bù giá trị, giữ chỉ báo gốc", "0.370", "0.399", "0.431"]],
        [6.0, 1.8, 1.8, 1.8])
d.spacer(8)
d.caption("Bảng 5.", "Chỉ báo thời lượng bằng 0 và các đặc trưng thời gian, CatBoost, biến mục tiêu chính, trung bình qua năm lần chia.", keep_next=True)
d.table([["Đầu vào", "#", "<i>ρ</i> gộp (SD)", "<i>ρ</i> căn giữa", "NDCG@10%", "P@10%"],
         ["Chỉ có chỉ báo thời lượng bằng 0", "1", "0.316 (0.104)", "0.129", "0.596", "0.150"],
         ["Chỉ có các đặc trưng thời gian", "5", "0.087 (0.027)", "0.024", "0.537", "0.116"],
         ["Chỉ báo + các đặc trưng thời gian", "6", "0.316 (0.086)", "0.092", "0.604", "0.191"],
         ["Tập A (chế độ đánh dấu)", "7", "0.361 (0.070)", "0.114", "0.696", "0.224"]],
        [4.0, 0.6, 2.1, 1.7, 2.0, 1.4])
d.spacer(8)
d.p("Cách điền bù số 0 từ lần thu thập khác và bỏ chỉ báo của các bài đã điền cho kết quả kém hơn cách đánh dấu (tập A: 0.329 "
    "so với 0.361); điền cùng các giá trị đó nhưng giữ chỉ báo gốc (hàng cuối của Bảng 4) đưa điểm về mức của cách đánh dấu "
    "hoặc cao hơn chút ít. Điều này gợi ý rằng phần điểm mất đi khi điền bù đến từ việc bỏ trạng thái ghi nhận chứ không phải "
    "từ các giá trị được điền, dù các cách xử lý này không cho phép kiểm tra thêm giả thuyết đó. Thêm chỉ báo URL bài ảnh (đọc "
    "từ URL của bài) vào cách giữ nguyên không mang lại lợi ích (ảnh trừ giữ nguyên: −0.002 [−0.006, +0.001] cho A, −0.004 "
    "[−0.010, +0.002] cho B, −0.001 [−0.008, +0.005] cho " + BE5 + "). Các kết quả này cho biết phần lớn giá trị dự đoán biểu "
    "kiến của trường thời lượng đến từ việc nó có bị ghi bằng 0 hay không. Chúng không cho biết vì sao: trạng thái bị ghi 0 có "
    "thể phản ánh loại bài, điều kiện thu thập hoặc hành vi của nền tảng, và bộ dữ liệu không đủ để tách các nguyên nhân này.")
d.p("Kiểm tra trực tiếp các tệp MP4 đã lưu được chọn cho thấy cả bảy bài video bị ghi 0 có thời lượng từ 15.883 đến 69.567 giây; "
    "bảy bài đối chứng có thời lượng dương lệch so với số giây nguyên được ghi tối đa 0.938 giây. Điều này xác nhận rằng một "
    "số bản ghi bị ghi 0 không thực sự có độ dài bằng 0. Trong chỉ mục, 858 bài video bị ghi 0 có tệp tải thành công là một tập "
    "con được chọn, chiếm 18.2% tổng số bài bị ghi 0, và chỉ có 14 tệp được đo; do đó không xác định được cả tỷ lệ trong toàn "
    "bộ dữ liệu lẫn hiệu năng mô hình sau khi thay bằng thời lượng media.")

d.h2("5.3", "RQ3: văn bản, xếp hạng trong cùng người sáng tạo và ở nhóm 10% đứng đầu")
d.p("Bảng 6 nêu chuẩn đánh giá ở chế độ đánh dấu. Bảng 7 dùng đại lượng trung bình theo lần chia cho hai so sánh chính và chỉ "
    "đưa ước lượng điểm trên các lượt xuất hiện nối nhau như một chẩn đoán. B−A là +0.027 (KTC 95% [−0.019, +0.073], KTC đã hiệu "
    "chỉnh [−0.024, +0.080]); cả hai khoảng đều chứa 0. " + BE5 + "−B là +0.038 (KTC 95% [+0.006, +0.067], KTC đã hiệu chỉnh "
    "[+0.002, +0.072]); cả hai khoảng đều không chứa 0. Các kiểm tra phụ trên chênh lệch gộp cho: E5−B +0.040 [+0.007, +0.075] "
    "với biến mục tiêu lượt xem/giờ; B−A +0.065 [+0.010, +0.117] và E5−B +0.033 [−0.001, +0.067] ở lần chụp đầu tiên; và Ridge "
    "B−A +0.050 [−0.000, +0.095] ở lần chụp muộn nhất. Các kiểm tra này dùng khoảng danh nghĩa và một đại lượng khác.")
d.caption("Bảng 6.", "Chuẩn đánh giá tách biệt người sáng tạo, biến mục tiêu chính, chế độ đánh dấu, lần chụp muộn nhất; trung bình qua "
          "năm lần chia (SD của <i>ρ</i> gộp giữa các lần chia). Hàng “xếp ngẫu nhiên” cho điểm truy xuất kỳ vọng.", keep_next=True)
d.table([["Mô hình", "Tập", "<i>ρ</i> gộp (SD)", "<i>ρ</i> căn giữa", "NDCG@10%", "P@10%"],
         ["CatBoost", "A", "0.361 (0.070)", "0.114", "0.696", "0.224"],
         ["CatBoost", "B", "0.388 (0.064)", "0.114", "0.680", "0.265"],
         ["CatBoost", BE5, "0.426 (0.089)", "0.106", "0.697", "0.276"],
         ["Ridge", "A", "0.353 (0.072)", "0.104", "0.686", "0.211"],
         ["Ridge", "B", "0.397 (0.077)", "0.088", "0.696", "0.259"],
         ["Xếp ngẫu nhiên", "–", "–", "–", "0.508", "0.100"]],
        [2.8, 1.2, 2.5, 2.0, 1.9, 1.6], mid_before=(6,))
d.note("Kỳ vọng khi xếp ngẫu nhiên, trung bình trên năm tập kiểm tra chính: P@10% = 0.1003 và NDCG@10% = 0.5079 (mốc ngẫu nhiên "
       "ở mục Quy trình thực nghiệm).")
d.spacer(8)
d.caption("Bảng 7.", "Hai chênh lệch chính của CatBoost trên biến mục tiêu chính ở lần chụp muộn nhất. Các khoảng lấy mẫu lại theo người "
          "sáng tạo và tính lại trung bình của năm chênh lệch trong từng lần chia; chẩn đoán gộp là ước lượng điểm trên các lượt "
          "xuất hiện nối nhau. Khoảng Bonferroni áp dụng cho họ hai so sánh này.", keep_next=True)
d.table([["So sánh", "Δ trung bình theo lần chia", "Trung bình bootstrap", "KTC 95%", "KTC Bonferroni 97.5%", "Δ chẩn đoán gộp"],
         ["B−A", "+0.027", "+0.027", "[−0.019, +0.073]", "[−0.024, +0.080]", "+0.030"],
         [BE5 + "−B", "+0.038", "+0.037", "[+0.006, +0.067]", "[+0.002, +0.072]", "+0.041"]],
        [1.5, 2.0, 1.9, 2.3, 2.5, 2.0])
d.spacer(8)
d.p("Trên biến mục tiêu chính, các khoảng bootstrap theo cặp không cho thấy bằng chứng về cải thiện trong cùng một người sáng tạo "
    "hay ở nhóm 10% đứng đầu. Các giá trị căn giữa trong bảng chính là trung bình theo lần chia. Để so sánh, căn giữa trên các "
    "lượt xuất hiện nối nhau cho 0.1142, 0.1115 và 0.1059 với A/B/E5; Spearman vĩ mô trong từng người sáng tạo là 0.104, 0.102 và "
    "0.105 trên 377 phép đánh giá người sáng tạo–lần chia đủ điều kiện. Trên 236 nhóm người sáng tạo–lần chia mà cả dự đoán "
    "của mô hình chỉ có chỉ báo thời lượng bằng 0 lẫn dự đoán của E5 đều có biến thiên (5,573 lượt xuất hiện), hiệu căn giữa theo "
    "cặp E5 trừ mô hình chỉ báo là −0.024 (KTC 95% [−0.056, +0.008]); khoảng này chứa 0. Các tóm tắt này dùng đơn vị trọng số và "
    "căn giữa khác nhau, như đã định nghĩa trong quy trình.")
d.run_in("Mô hình boosting thứ hai.",
    "Để kiểm tra quy luật không riêng của CatBoost, chúng tôi khớp một cấu hình LightGBM được khai báo trước [22] (500 cây, tốc "
    "độ học 0.05, tối đa 31 lá và độ sâu 6, tối thiểu 20 mẫu mỗi lá, hạt giống 0, bốn luồng, không tinh chỉnh hay dừng sớm) "
    "trên cùng các lần chia, biến mục tiêu và đầu vào. <i>ρ</i> trung bình theo lần chia của LightGBM là 0.344, 0.371 và 0.418 với "
    "A/B/E5. Chênh lệch gộp ban đầu B−A là +0.028 [−0.017, +0.071] và E5−B là +0.051 [+0.020, +0.083], khớp với kiểu khoảng của "
    "CatBoost. Các hiệu “đánh dấu trừ bỏ” của thời lượng vẫn dương ở cả hai cài đặt.")
d.run_in("Khớp số chiều văn bản.",
    "Ở 20 chiều văn bản, E5 nén bằng PCA trừ TF–IDF/SVD cho mức tăng gộp +0.0251 [−0.0045, +0.0544]. E5 đầy đủ trừ E5 nén cho "
    "+0.0161, với khoảng Bonferroni 97.5% [−0.0019, +0.0341]. Khoảng thứ nhất là 95% danh nghĩa; khoảng thứ hai được hiệu chỉnh "
    "trong họ so sánh số chiều riêng. Do đó, không thể quy mức tăng của biểu diễn cho sự tương hợp ngữ nghĩa một cách độc lập với "
    "số chiều.")

d.h2("5.4", "RQ4: mức tăng giữa các lần thu thập")
d.p("Bảng 8 thay lượt xem tích lũy trên giờ bằng mức tăng giữa các lần thu thập của cùng một bài, với các trường thời lượng lấy "
    "từ lần thu thập đầu. Trong mục này, giá trị trung tâm của các chênh lệch là trung bình bootstrap với khoảng phân vị 95%. Với "
    "cửa sổ ít nhất 24 giờ giữa hai lần thu thập (9,009 bài), <i>ρ</i> gộp cao hơn nhiều khi có văn bản: B−A là +0.192 [+0.144, "
    "+0.238], NDCG@10% +0.103 [+0.058, +0.148] và P@10% +0.050 [+0.002, +0.097], trong khi <i>ρ</i> căn giữa theo người sáng "
    "tạo cho +0.004 [−0.033, +0.039]. E5 so với TF–IDF/SVD cho <i>ρ</i> gộp −0.003 [−0.025, +0.019], nên không có bằng chứng về "
    "mức tăng của E5 trên biến mục tiêu này. Với mức tăng đến lần chụp gần mốc 48 giờ nhất (1,889 bài), các khoảng đều chứa 0 "
    "cho B−A (+0.072 [−0.019, +0.150]) và cho " + BE5 + "−B (+0.021 [−0.056, +0.101]). Như vậy, mức tăng nhờ văn bản được "
    "xác nhận ở các chỉ số gộp và nhóm 10% đứng đầu trong điều kiện cửa sổ thay đổi ≥24 giờ, nhưng không xác nhận được trong cùng "
    "một người sáng tạo, và chưa kết luận được ở điều kiện gần 48 giờ. Hai điều kiện này khác nhau về quy mô tập bài và tuổi "
    "ban đầu, nên đây không phải hiệu ứng riêng của độ dài cửa sổ; kết quả phù hợp với việc văn bản một lần nữa mang thông tin "
    "ở cấp người sáng tạo.")
d.caption("Bảng 8.", "Biến mục tiêu mức tăng giữa các lần thu thập (CatBoost, chế độ đánh dấu với thời lượng của lần thu thập đầu, năm "
          "lần chia tách biệt người sáng tạo).", keep_next=True)
d.table([["Cửa sổ", "Tập", "<i>ρ</i> gộp (SD)", "<i>ρ</i> căn giữa", "NDCG@10%", "P@10%"],
         ["≥24 giờ", "A", "0.273 (0.025)", "0.047", "0.443", "0.180"],
         ["≥24 giờ", "B", "0.460 (0.027)", "0.053", "0.532", "0.234"],
         ["≥24 giờ", BE5, "0.457 (0.015)", "0.044", "0.525", "0.187"],
         ["≈48 giờ", "A", "0.121 (0.056)", "0.069", "0.360", "0.165"],
         ["≈48 giờ", "B", "0.190 (0.046)", "0.053", "0.410", "0.183"],
         ["≈48 giờ", BE5, "0.207 (0.066)", "0.002", "0.422", "0.197"]],
        [2.2, 1.2, 2.6, 2.0, 2.0, 1.6], mid_before=(4,))
d.spacer(8)

d.h2("5.5", "RQ2b: quá trình ghi nhận và mức đầy đủ của chú thích")
d.p("Thời lượng bị ghi 0 không phải là hằng số đối với đa số người sáng tạo: 237 trong 384 người sáng tạo có cả hai trạng thái "
    "ghi nhận, 106 người chỉ có số 0 và 41 người không có số 0 nào. Tỷ lệ này dao động từ 16.7% đến 89.4% giữa các ngày thu thập "
    "muộn nhất và từ 44.3% đến 61.5% giữa các tứ phân vị tuổi bài. Hai nhóm dữ liệu có tỷ lệ số 0 chung gần nhau (Bảng 1); vì "
    "vậy chỉ dựa vào nhóm dữ liệu sẽ bỏ sót phần lớn tính không đồng nhất này. Cần có nhật ký thu thập để phân biệt thành phần "
    "người sáng tạo, loại bài và điều kiện ghi nhận.")
d.p("Chỉ riêng các biến kiểm soát đạt <i>ρ</i> trung bình theo lần chia = 0.386, gần với 0.388 của tập B và cao hơn 0.361 của tập "
    "A trên cùng các lần chia. Đây là một mô hình chung gồm tuổi, nhóm dữ liệu và thời điểm thu thập, không phải kết quả chỉ của "
    "tuổi. Tuổi cũng xuất hiện ở mẫu số của biến mục tiêu, nên phép so sánh này minh họa trực tiếp bản chất hồi cứu của bài "
    "toán. Bảng 9 kiểm tra các mức tăng còn lại của văn bản trên cùng một nền kiểm soát.")
d.p("Chú thích bị thiếu ở 8.6% số bài (nhóm ban đầu 8.1%, nhóm streaming 10.6%). Một chú thích bị thiếu đã cho vector TF–IDF của "
    "chú thích bằng 0, dù hashtag vẫn có thể còn. Việc thiếu chú thích thêm một mức tăng nhỏ cho riêng các biến kiểm soát (+0.018 "
    "[+0.005, +0.031]); các lần khớp có cờ chú thích tường minh chưa cho kết luận về sự thay đổi của mức tăng do văn bản. Cờ "
    "tường minh giúp mô hình siêu dữ liệu tiếp cận trực tiếp tình trạng thiếu chú thích.")
d.caption("Bảng 9.", "Chẩn đoán post hoc về quá trình ghi nhận. Mức là <i>ρ</i> trung bình năm lần chia; mức tăng là các chênh lệch gộp "
          "ban đầu với khoảng bootstrap theo người sáng tạo 95% danh nghĩa (2,000 lần lấy mẫu). Mỗi hàng ghi rõ mô hình so sánh; "
          "A/B/E5 giữ các đặc trưng ở chế độ đánh dấu.", keep_next=True)
d.table([["Đầu vào", "<i>ρ</i> trung bình", "Mức tăng gộp [KTC 95%]"],
         ["(a) Các chỉ báo ghi nhận trên nền biến kiểm soát"],
         ["Chỉ có biến kiểm soát", "0.386", "—"],
         ["Kiểm soát + chỉ báo số 0 (so với kiểm soát)", "0.469", "+0.088 [+0.049, +0.127]"],
         ["Kiểm soát + cờ chú thích (so với kiểm soát)", "0.400", "+0.018 [+0.005, +0.031]"],
         ["Kiểm soát + cả hai cờ (so với nhánh chỉ báo số 0)", "0.471", "+0.003 [−0.005, +0.010]"],
         ["(b) So sánh văn bản khi có biến kiểm soát hoặc cờ chú thích"],
         ["A + kiểm soát (so với kiểm soát)", "0.494", "+0.115 [+0.078, +0.154]"],
         ["B + kiểm soát (so với A + kiểm soát)", "0.543", "+0.048 [−0.001, +0.102]"],
         [BE5 + " + kiểm soát (so với B + kiểm soát)", "0.572", "+0.031 [+0.005, +0.058]"],
         ["A + cờ chú thích (so với A)", "0.361", "−0.001 [−0.006, +0.005]"],
         ["B + cờ chú thích so với A + cờ chú thích", "0.389", "+0.031 [−0.013, +0.079]"],
         ["B so với A + cờ chú thích", "0.388", "+0.030 [−0.015, +0.078]"]],
        [6.6, 2.0, 3.6], aligns=["l", "c", "c"], merged=(1, 6), mid_before=(1, 6))
d.spacer(8)
d.p("Sự thay đổi của mức tăng B−A khi có biến kiểm soát là +0.018 [−0.027, +0.066]. Sự thay đổi của mức tăng E5−B khi có biến "
    "kiểm soát là −0.009 [−0.041, +0.022]. Sự thay đổi của mức tăng B−A khi cả hai tập đều có cờ chú thích là +0.002 [−0.008, "
    "+0.010]. Phép so sánh riêng chỉ ở mô hình cơ sở, B−(A + cờ chú thích), là +0.030 [−0.015, +0.078]. Các khoảng này quá rộng "
    "để khẳng định tính ổn định hoặc loại trừ khả năng mức tăng ban đầu bị suy giảm. Khi kiểm soát hiệu ứng cố định theo người "
    "sáng tạo cùng các biến thời gian/nhóm dữ liệu đo được, tương quan hạng riêng phần mô tả trên toàn bộ dữ liệu vẫn là −0.139 "
    "đối với việc bị ghi 0 và −0.037 đối với việc thiếu chú thích. Các chẩn đoán này mô tả những mối liên hệ quan sát được, không "
    "xác định cơ chế của công cụ thu thập.")
d.run_in("Độ nhạy khi kiểm soát tuổi (post hoc).",
    "Với cùng các biến kiểm soát về nhóm dữ liệu, ngày/giờ thu thập và giờ/thứ đăng, mức tăng theo lần chia của chỉ báo thời "
    "lượng bằng 0 là +0.068 (KTC 95% [+0.036, +0.101]) khi không có log tuổi bài và +0.083 ([+0.046, +0.120]) khi có. Chênh "
    "lệch theo cặp giữa hai mức tăng là +0.016 ([−0.007, +0.037]). Mức tăng vẫn còn trong cả hai đặc tả, nhưng khoảng của "
    "chênh lệch đó chứa 0. Trong các lần khớp chẩn đoán này, các đặc trưng lịch đăng dùng UTC để khớp với phân tích kiểm soát "
    "ghi nhận ban đầu; còn đặc trưng thời điểm đăng của chuẩn đánh giá cố định dùng UTC+07:00 của nguồn. Không cấu hình chẩn "
    "đoán nào là mô hình dùng thông tin tại thời điểm đăng, vì các trường thời điểm thu thập nằm trong các biến kiểm soát.")
d.run_in("Độ nhạy với chuỗi Share (post hoc).",
    "Khi coi 258 chuỗi <tt>Share</tt> ở lần chụp muộn nhất là số 0 thay cho giá trị thiếu được điền bằng trung vị huấn luyện, rồi "
    "khớp lại CatBoost trên cùng năm lần chia, chênh lệch chính B−A theo lần chia thành +0.030 (KTC 95% [−0.017, +0.074]) và "
    "E5−B thành +0.039 ([+0.005, +0.069]). Các thay đổi theo cặp so với đặc tả gốc lần lượt là +0.003 ([−0.003, +0.010]) và "
    "+0.001 ([−0.008, +0.009]). Các khoảng thăm dò này không giải quyết được ý nghĩa của <tt>Share</tt>; chúng chỉ cho thấy so "
    "sánh chính về văn bản không bị thay đổi đáng kể bởi cách mã hóa lại cụ thể này.")

# ---------------------------------------------------------------- 6 Discussion
d.h1("6", "Thảo luận và hạn chế")
d.run_in("Bằng chứng ủng hộ điều gì.",
    "Có ba phát hiện. Thứ nhất, khi dùng văn bản, điểm khi tách biệt người sáng tạo thấp hơn điểm khi chia ngẫu nhiên theo bài, "
    "và việc hoán vị văn bản trong từng người sáng tạo vẫn giữ phần lớn khoảng chênh. Chủ đề, khán giả và chất lượng của người "
    "sáng tạo vẫn là những cách giải thích khả dĩ. Thứ hai, việc bị ghi bằng 0 mang phần lớn tín hiệu siêu dữ liệu và vẫn còn "
    "một mức tăng sau khi kiểm soát các biến thời gian/nhóm dữ liệu đo được. Phép rà soát quá trình ghi nhận cho thấy sự khác "
    "nhau giữa các người sáng tạo và các ngày thu thập, và có kiểm tra riêng cho việc bài thiếu chú thích. Thứ ba, mức tăng nhờ "
    "văn bản phụ thuộc vào cách biểu diễn và lần chụp; bằng chứng khi khớp số chiều vẫn chưa kết luận được. Các khoảng của sự "
    "thay đổi mức tăng quá rộng để khẳng định tính ổn định hoặc loại trừ khả năng suy giảm ở quy mô của các mức tăng văn bản ban "
    "đầu. Các khoảng trên biến mục tiêu chính không cho thấy bằng chứng cải thiện trong cùng một người sáng tạo hay ở nhóm 10% "
    "đứng đầu, trong khi mức tăng với cửa sổ thay đổi cho thấy cải thiện về chỉ số gộp và truy xuất của B so với A. LightGBM cho "
    "kiểu kết quả chính tương tự. Đây là các chẩn đoán bổ sung cho nhau trên một bộ dữ liệu, không phải các lần lặp lại độc lập.")
d.run_in("Giới hạn về khái niệm và phép đo.",
    "Biến mục tiêu là tốc độ trung bình do lượt xem chi phối ở các tuổi bài không bằng nhau, không có mức giữ chân, số lượt "
    "tiếp xúc hay mốc dự báo chung. Tuổi gần như cộng tuyến hoàn toàn với thời điểm đăng và còn nằm ở mẫu số của biến mục "
    "tiêu. Các biến mục tiêu mức tăng làm giảm nhưng không loại bỏ sự phụ thuộc vào tuổi ban đầu không bằng nhau; số đếm ở "
    "tệp streaming là chuỗi hiển thị đã làm tròn. Các mối liên hệ này không ủng hộ kết luận nhân quả về tác động của nội dung "
    "hay về khả năng lan truyền sớm. Nguyên nhân của thời lượng bằng 0 vẫn chưa biết. Chỉ 1,074 số 0 có giá trị dương ở lần thu "
    "thập khác, và việc điền bù từ lần thu thập sau không dùng được làm đầu vào tại thời điểm đăng. Kiểm tra MP4 được chọn xác "
    "lập thời lượng khác 0 ở bảy bản ghi nhưng không kiểm chứng toàn bộ các tệp đã lưu, cũng không cung cấp một nhóm đại diện "
    "có thời lượng được điền bù. Vì vậy chúng tôi không thực hiện lần khớp lại bốn nhánh với thời lượng từ media. Phiên bản chính "
    "xác của E5 không được lưu, và mức phù hợp của nó với chú thích mạng xã hội tiếng Việt chưa được kiểm chứng ở đây.")
d.run_in("Giới hạn thống kê.",
    "Năm lần chia dùng lại các người sáng tạo. Khoảng bootstrap theo người sáng tạo định lượng sự biến thiên giữa các người sáng "
    "tạo có mặt trong dữ liệu, có điều kiện theo các mô hình đã khớp; chúng không bao gồm bất định do khớp lại mô hình. Các hiệu "
    "chỉnh riêng chỉ bao phủ họ so sánh chính và họ so sánh số chiều khớp nhau. Thứ tự giữa các mô hình ảnh hưởng đến suy luận "
    "gộp, như chẩn đoán chỉ báo minh họa. Các phép kiểm tra quá trình ghi nhận và các khoảng của sự thay đổi mức tăng là post hoc "
    "và danh nghĩa. Tương quan phần dư sau khi loại hiệu ứng cố định theo người sáng tạo là các tóm tắt mô tả trên toàn bộ dữ "
    "liệu. Nghiên cứu gồm hai cài đặt boosting và một mô hình tuyến tính tham chiếu, không chỉnh trên tập kiểm tra; khả năng "
    "chuyển sang các mô hình và bộ dữ liệu khác vẫn để ngỏ. Do giới hạn tính toán, các hoán vị văn bản chỉ được thực hiện với "
    "ba hạt giống lặp lại. Hàm mất mát xếp hạng theo nhóm người sáng tạo hoặc biến mục tiêu đã loại phần dư là hướng tiếp "
    "theo, không phải phương pháp được đánh giá ở đây.")
d.run_in("Đạo đức và khả năng tái lập.",
    "Chúng tôi dùng lại các tệp CSV ViTIED công khai [3] và một chỉ mục học thuật gồm 4,348 bài đã được tải trước từ các URL công "
    "khai. Trong các bài có thời lượng bằng 0, chỉ 18.2% tải thành công, nên đây là một tập con được chọn rất mạnh; vì vậy chúng "
    "tôi tránh một lần khớp lại đầy đủ thiếu đại diện và chỉ kiểm tra trực tiếp phần đầu tệp của 14 tệp MP4 mẫu. Chúng tôi không "
    "phân phối lại media gốc để tuân thủ điều khoản của nền tảng. Kho mã đi kèm có mã nguồn, hạt giống, các lần chia, dự đoán đã "
    "lưu, các bảng được tạo ra và hướng dẫn kiểm chứng. Bộ nhớ đệm vector nhúng E5 không được đưa vào do giới hạn kích thước tệp, "
    "nhưng có thể tái tạo bằng các tập lệnh kèm theo và mô hình E5-small đa ngôn ngữ công khai.")

# ---------------------------------------------------------------- 7 Conclusion
d.h1("7", "Kết luận")
d.p("Phép rà soát trên ViTIED cho thấy đơn vị đánh giá và trạng thái ghi nhận làm thay đổi đáng kể điểm xếp hạng mức tiếp cận "
    "hồi cứu. Việc thời lượng bị ghi bằng 0 mang phần lớn tín hiệu siêu dữ liệu biểu kiến; bảy tệp MP4 bị ghi 0 được kiểm tra "
    "đều có thời lượng dương, và mức tăng xếp hạng của chỉ báo này vẫn còn khi có và khi không có kiểm soát log tuổi. Các khoảng "
    "của sự thay đổi mức tăng vẫn quá rộng để khẳng định tính ổn định hoặc loại trừ khả năng suy giảm ở quy mô của các mức tăng "
    "văn bản ban đầu. Văn bản đặc có ưu thế vừa phải về trung bình theo lần chia trên biến mục tiêu chính, kể cả trong kiểm tra "
    "độ nhạy với chuỗi Share, nhưng các kiểm tra về số chiều và lần chụp giới hạn cách diễn giải, và các cải thiện trong cùng "
    "một người sáng tạo và ở nhóm 10% đứng đầu vẫn chưa kết luận được. Các chuẩn đánh giá video ngắn nên báo cáo kiểm tra trạng "
    "thái ghi nhận và mức đầy đủ của chú thích cùng với đơn vị đánh giá và mốc thời gian của biến mục tiêu. Độ lớn hiệu ứng "
    "chỉ đúng với bộ dữ liệu này và quá trình quan sát của nó.")

# ---------------------------------------------------------------- References (LNCS style, numbering identical to the English PDF)
d.h1("", "Tài liệu tham khảo")
REFS = [
 "Szabo, G., Huberman, B.A.: Predicting the popularity of online content. Commun. ACM 53(8), 80–88 (2010). https://doi.org/10.1145/1787234.1787254",
 "Haimovich, D., et al.: Popularity prediction for social media over arbitrary time horizons. Proc. VLDB Endow. 15(4), 841–849 (2022). https://doi.org/10.14778/3503585.3503593",
 "Ho, M.N., et al.: ViTIED: A Vietnamese TikTok influencer engagement dataset and big data-driven predictive framework. In: RIVF, pp. 938–943 (2025). https://doi.org/10.1109/RIVF68649.2025.11365168",
 "Ung, H.-L., Do, T.-H.: A two-tiered Vietnamese benchmark dataset for TikTok engagement prediction in the cosmetics sector. In: RIVF, pp. 534–539 (2025). https://doi.org/10.1109/RIVF68649.2025.11365035",
 "Li, D., et al.: Delving deep into engagement prediction of short videos. In: ECCV 2024. LNCS, vol. 15112, pp. 289–306. Springer, Cham (2024). https://doi.org/10.1007/978-3-031-72949-2_17",
 "Wu, S., Rizoiu, M.-A., Xie, L.: Beyond views: Measuring and predicting engagement in online videos. In: ICWSM, vol. 12(1), pp. 434–443 (2018). https://doi.org/10.1609/icwsm.v12i1.15031",
 "Shang, Y., Gao, C., Li, N., Li, Y.: A large-scale dataset with behavior, attributes, and content of mobile short-video platform. In: Companion Proceedings of the ACM Web Conference, pp. 793–796 (2025). https://doi.org/10.1145/3701716.3715296",
 "Roberts, D.R., et al.: Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40(8), 913–929 (2017). https://doi.org/10.1111/ecog.02881",
 "Kaufman, S., et al.: Leakage in data mining: Formulation, detection, and avoidance. ACM Trans. Knowl. Discov. Data 6(4), 1–21 (2012)",
 "Kapoor, S., Narayanan, A.: Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9), 100804 (2023). https://doi.org/10.1016/j.patter.2023.100804",
 "Prokhorenkova, L., et al.: CatBoost: Unbiased boosting with categorical features. In: NeurIPS (2018)",
 "Wang, L., et al.: Multilingual E5 text embeddings: A technical report. arXiv:2402.05672 (2024). https://doi.org/10.48550/arXiv.2402.05672",
 "Järvelin, K., Kekäläinen, J.: Cumulated gain-based evaluation of IR techniques. ACM Trans. Inf. Syst. 20(4), 422–446 (2002)",
 "Rockenschaub, P., Xian, Z., Zamanian, A., Piperno, M., Ciora, O.-A., Pachl, E., Ahmidi, N.: Robust prediction under missingness shifts. arXiv:2406.16484 (2024). https://doi.org/10.48550/arXiv.2406.16484",
 "Xie, J., et al.: A multimodal variational encoder-decoder framework for micro-video popularity prediction. In: WWW 2020, pp. 2542–2548 (2020). https://doi.org/10.1145/3366423.3380004",
 "Cheng, Z., Li, J., Lang, J., Zhong, T., Zhou, F.: In-context prompt-augmented micro-video popularity prediction. In: AAAI, vol. 39(11), pp. 11527–11535 (2025). https://doi.org/10.1609/aaai.v39i11.33254",
 "Viola, M., Brunelli, L., Susto, G.A.: Instagram images and videos popularity prediction: A deep learning-based approach. In: AIABI 2021. CEUR Workshop Proceedings, vol. 3102, paper 2 (2021)",
 "van den Oord, A., Dieleman, S., Schrauwen, B.: Deep content-based music recommendation. In: NeurIPS, vol. 26 (2013)",
 "Bansal, S., Gowda, K., Ur Rehman, M.Z., Raghaw, C.S., Kumar, N.: A hybrid filtering for micro-video hashtag recommendation using graph-based deep neural network. Eng. Appl. Artif. Intell. 138, 109417 (2024). https://doi.org/10.1016/j.engappai.2024.109417",
 "Josse, J., et al.: On the consistency of supervised learning with missing values. Stat. Pap. 65(9), 5447–5479 (2024). https://doi.org/10.1007/s00362-024-01550-4",
 "Pedregosa, F., et al.: Scikit-learn: Machine learning in Python. J. Mach. Learn. Res. 12, 2825–2830 (2011)",
 "Ke, G., et al.: LightGBM: A highly efficient gradient boosting decision tree. In: NeurIPS, vol. 30, pp. 3146–3154 (2017)",
]
for i, r in enumerate(REFS, 1):
    p = d.doc.add_paragraph(style="LNCS Ref")
    p.paragraph_format.tab_stops.add_tab_stop(__import__("docx").shared.Cm(0.6))
    p.add_run("%d.\t%s" % (i, r))

d.set_footnotes(["Nguồn công khai: https://github.com/dthn-anna/ViTIED/tree/main/Dataset."])
d.save(str(OUT), "Thời lượng bị ghi bằng 0 và đơn vị đánh giá trong xếp hạng mức tiếp cận hồi cứu trên ViTIED", "Nga Le-Thi-Thu et al.")
print("saved", OUT)
