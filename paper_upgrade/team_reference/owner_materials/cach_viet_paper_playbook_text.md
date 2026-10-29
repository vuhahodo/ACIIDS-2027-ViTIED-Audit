---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/owner-materials/cach-viet-paper-playbook-text
title: cach_viet_paper_playbook_text
type: note
---

=== p1 ===
Playbook: làm và viết một paper
chuẩn IEEE Transactions
Từmột vòng major revision ởmột tạp chí IEEE Transactions tới một chuỗi kinh nghiệm
cho các bài sau
Tài liệu chia sẻ. Gộp ba mạch: (i) quy trình làm việc người–AI, (ii) kỷluật thực nghiệm & lập
luận, (iii) cách dựng formulation và viết theo phong cách Transaction. Viết từtrải nghiệm
thật của một bài solo-author, đểdùng lại và đểchia sẻ.
ĐỗPhúc Hảo
(Member, IEEE)
Khoa Công nghệThông tin, Trường Đại học Kiến trúc Đà Nẵng, Đà Nẵng, Việt Nam
haodp@dau.edu.vn
Một câu tóm tắt
Một tuyên bốlợi thếhấp dẫn nhưng mong manh, qua từng lớp nghiêm cẩn (sửa cách
đo nhiễu →ablation cùng tham số→đa-seed) đã hội tụvềsựthật: lợi thếbiểu kiến
không đến từthành phần mới. Bài được viết lại trung thực thành một nghiên cứu
dependability cộng một defense hoạt động được. Playbook này ghi lại cách đi tới đó,
và nâng nó thành công thức chung cho một bài chuẩn Transaction.
Phiên bản công khai
•
palette học thuật navy/steel/amber
•
đúc kết từmột vòng major
revision.

=== p2 ===
Mục lục
1
Bối cảnh và mục đích
2
2
Quy trình làm việc người–AI
2
2.1
Vòng lặp có kỷluật . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
2
2.2
Nguyên tắc vận hành rút ra . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
2
2.3
Phân vai người và trợlý . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3
3
Định nghĩa bài toán chuẩn Transaction (anti-toy)
3
3.1
Bài kiểm anti-toy . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3
3.2
Threat model và nhiễu phải đúng thang
. . . . . . . . . . . . . . . . . . . . . . .
3
3.3
Hình thức hóa: ký hiệu và bài toán cứng . . . . . . . . . . . . . . . . . . . . . . .
4
4
Bộkỷluật thực nghiệm
4
4.1
Ablation cùng tham số. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
4
4.2
Kiểm soát confound . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
5
4.3
Đa-seed, luôn luôn . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
5
4.4
Metric tổng hợp chống cherry-pick
. . . . . . . . . . . . . . . . . . . . . . . . . .
5
4.5
Audit shortcut và nhiễu held-out . . . . . . . . . . . . . . . . . . . . . . . . . . . .
5
4.6
Ba cờđỏ. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
5
5
Lập luận và cách kểchuyện
5
5.1
Hội tụ, không phải trôi dạt . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
6
5.2
Reframe trung thực khi tuyên bốchính sụp . . . . . . . . . . . . . . . . . . . . .
6
6
Phong cách viết Transaction
6
6.1
Một bài Transaction khác conference ởđâu . . . . . . . . . . . . . . . . . . . . .
6
6.2
Formulation cứng: Optimization-to-Learning . . . . . . . . . . . . . . . . . . . .
6
6.3
Evaluation là phép thửbác bỏ
. . . . . . . . . . . . . . . . . . . . . . . . . . . . .
7
6.4
Figure và table chuẩn Transaction . . . . . . . . . . . . . . . . . . . . . . . . . . .
7
6.5
Related work và định vị
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
7
6.6
Cấu trúc và văn phong . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
7
7
Cơ chếrevise một bài Transaction
7
7.1
Hai bản từmột nguồn
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
7
7.2
Thư phản hồi từng comment
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
8
8
Verify cuối: kiểm tra đa-chiều độc lập
8
9
Chuỗi kinh nghiệm và checklist nộp
8
9.1
Chuỗi cho các paper sau . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
8
9.2
Checklist trước khi nộp . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
9
10 Lời kết
9

=== p3 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
1 Bối cảnh và mục đích
Tài liệu này đúc kết từmột tình huống thật: một bài báo nhận major revision ởmột tạp
chí IEEE Transactions hàng đầu, với hai reviewer cùng yêu cầu một thứ: hãy chứng minh
lợi thếrobustness được báo cáo thực sựđến từthành phần mới được đềxuất, chứkhông
phải từcác lựa chọn kiến trúc cổđiển đi kèm.
Khi làm đúng các thí nghiệm họđòi, kết luận ban đầu đảo ngược. Thay vì giấu, chúng
tôi viết lại bài một cách trung thực, và quá trình đó đểlại ba mạch kinh nghiệm, cũng là
ba phần của playbook: quy trình làm việc hiệu quảgiữa người và trợlý AI; kỷluật thực
nghiệm và lập luận; và cách dựng bài toán & viết theo phong cách Transaction.
Bài học
Bài học bao trùm: đểdữliệu định hình câu chuyện, đừng chốt câu chuyện trước
rồi nhồi số. Ởvenue top, reviewer chạy lại code của bạn, nên sựtrung thực không
chỉlà đạo đức mà là chiến lược: nó là con đường ngắn nhất tới một kết quảđứng
vững. Một bài Transaction tốt được dựng theo trình tựngược với trực giác: làm cứng
bài toán và thực nghiệm trước, đểcâu chuyện tựnổi lên sau.
2 Quy trình làm việc người–AI
2.1 Vòng lặp có kỷluật
Toàn bộvòng revise đi theo một vòng lặp, gom thành bốn pha. Mỗi bước nhỏ, kiểm chứng
được, và luôn quay lại đọc sốliệu thật trước khi quyết bước tiếp.
A. Chuẩn bị
đọc paper + review
phân tích cơ hội
kéo code,
soi lỗhổng
B. Thực thi
sửa theo từng
comment
smoke test
(dữliệu giả)
push git →
chạy server
C. Đọc & quyết
đọc REPORT
+ sốliệu
verdict: như
kỳvọng?
D. Hoàn thiện
reframe trung thực
verify đa-chiều
sẵn sàng nộp
lặp lại với độchặt cao hơn
Hình 1: Vòng lặp làm việc theo bốn pha. Mấu chốt là pha C: luôn đọc sốliệu thật rồi mới
quyết, và sẵn sàng lặp lại với rigor cao hơn (mũi tên cam) thay vì bảo vệmột kết luận đã
định.
2.2 Nguyên tắc vận hành rút ra
• Bước nhỏ, kiểm chứng được. Mỗi thay đổi code đều smoke test trên dữliệu giảtrước
khi đẩy lên server. Bắt lỗi ởlocal rẻhơn bắt lỗi sau hai giờchạy GPU.
• Mọi mẻdài đều bọc tmux. Server dùng chung dễbịkill (OOM); tmux cộng log ra file giúp
không mất tiến trình và xem lại được.
• Log ra file + một REPORT tổng hợp. Mỗi lần chạy tựsinh REPORT.md: bảng sốcộng verdict
tựđộng. Người chỉcần push, trợlý đọc đúng một file.
2

=== p4 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
• Harness tách biệt. Không sửa code gốc; dựng riêng một bộgồm model ablation, bộđánh
giá robustness đa-seed, defense, và script audit. Đầu tư này trảlại gấp nhiều lần qua các
vòng lặp.
2.3 Phân vai người và trợlý
Trợlý viết code, phân tích, soạn bản nháp và thư phản hồi; người chạy server, cung cấp dữ
liệu, và quyết định chiến lược (giữvenue hay đổi, có làm thêm thí nghiệm không). Đồng bộ
qua git: trợlý push code, người pull và chạy, push kết quả; trợlý pull và đọc. Ranh giới này
giữcho mỗi bên làm đúng phần mạnh của mình.
3 Định nghĩa bài toán chuẩn Transaction (anti-toy)
Sai lầm tốn kém nhất nằm ngay ởđịnh nghĩa, trước cảkhi chạy mô hình. Một bài Transaction
bắt đầu từmột bài toán đã được làm cứng, không phải một “toy problem”.
3.1 Bài kiểm anti-toy
Trước khi dựng mô hình, chạy bốn phép ép sau (rút từmột bộskill nội bộtên transaction-architect):
1. Giết lý tưởng hóa. Thay CSI hoàn hảo bằng sai sốước lượng; node tĩnh bằng tính di
động cao / Doppler; tải cốđịnh bằng phân phối ngẫu nhiên (Gamma, Poisson). Trong bài
robustness: thay “ảnh sạch” bằng một protocol nhiễu thực tế, định nghĩa chặt.
2. Tiêm xung đột. Ép trade-off. Nếu tối đa throughput, thêm ràng buộc năng lượng / jitter
đểkhông thểchỉ“tăng công suất”. Trong bài robustness: clean accuracy cao phải đánh
đổi với độbền dưới nhiễu.
3. Tiêm độphức tạp. Đảm bảo bài toán là MINLP / không lồi, hoặc có ràng buộc ghép (lựa
chọn của biến này giới hạn vùng khảthi của biến kia).
4. Biện minh quy mô. Nếu kịch bản nhỏ, ép quy mô lớn (N > 1000) đểAI / lượng tửlà lời
giải hợp lý duy nhất.
Việc cần làm
Viết trước một mục “Reviewer 2” cho chính mình: liệt kê những giảđịnh ngây thơ
khiến bài bịreject ngay. Mỗi giảđịnh đó là một chỗphải làm cứng. Làm việc này
trước khi viết một dòng kết quả.
3.2 Threat model và nhiễu phải đúng thang
Trong bài robustness ảnh, mô hình chuẩn hóa đầu vào (trừmean, chia std). Câu hỏi sống
còn: cộng nhiễu trước hay sau chuẩn hóa? Lệch thang là nguồn của một “điểm sụp đổ” giả.
Chuẩn đúng
Áp nhiễu lên ảnh chưa chuẩn hóa trong [0, 1], clamp về[0, 1], rồi mới chuẩn hóa
bên trong model. Luôn ghi rõ σ đo trên thang nào, và lấy mẫu mức nhiễu dày quanh
vùng chuyển tiếp.
3

=== p5 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
Cộng nhiễu SAU chuẩn hóa (cách cũ, sai): σ đo trên thang đã chuẩn hóa
0
0.2
0.4
0.6
0.8
1.0
σ=0.4 trông như “điểm sụp đổ”
Quy vềthang ảnh [0, 1] (chia cho ≈0.225): cùng điểm đó thực ra rất nhẹ
0
0.045
0.09
0.135
0.18
0.225
σ=0.4 thật ra chỉ≈0.09
cùng một điểm
Hình 2: Cùng một con sốσ mang ý nghĩa khác hẳn tùy thang. Cộng nhiễu sau chuẩn hóa
(đỏ) khiến σ=0.4 trông “vừa phải” nhưng quy vềảnh [0, 1] chỉ≈0.09 (xanh), một mức rất
nhẹ. Lệch thang ≈4−5 lần này tạo ra điểm sụp đổgiảvà một gap robustness ảo.
3.3 Hình thức hóa: ký hiệu và bài toán cứng
Một bài Transaction trình bày bài toán dưới dạng hình thức, với tập / chỉsốrõ ràng và ràng
buộc ghép. Ví dụmột khung tổng quát (P1):
P1 :
min
{xi}, θ L
(
θ; D′(σ)
)
s.t.
∑
i∈N xi ≤B
(ngân sách / ràng buộc tài nguyên)
gj(xi, θ) ≤0, ∀j ∈M
(ràng buộc ghép biến)
Eδ∼P
[
Acc(θ; I + δ)
]
≥τ
(yêu cầu dependability dưới nhiễu)
ởđây D′(σ) là tập dữliệu đã nhiễu hóa ởmức σ, δ ∼P là nhiễu ngẫu nhiên, và ràng buộc
cuối biến “robustness” thành một điều kiện định lượng chứkhông phải một lời hứa. Ràng
buộc ghép gj là thứkhiến bài toán không lồi và không thểgiải tầm thường.
4 Bộkỷluật thực nghiệm
Đây là phần quan trọng nhất. Trước khi tuyên bốthành phần X mang lại lợi ích, đi đủbộ
kiểm dưới đây.
4.1 Ablation cùng tham số
Dựng baseline chỉkhác đúng X: cùng backbone, cùng bottleneck, cùng sốtham số(khớp tới
vài chục tham số). Nếu một baseline cổđiển ngang X, lợi ích không đến từX. Ví dụ: nhiều
head phân loại (linear / bottleneck phi tuyến / MLP / thành phần mới) gắn trên cùng một
backbone, khớp sốtham số.
4

=== p6 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
4.2 Kiểm soát confound
Một thay đổi tưởng như thuộc thành phần mới thường kéo theo một thay đổi cổđiển đi
kèm (vd “rộng hơn” ởtầng trung gian). Đểcô lập đúng phần mới, so ởcùng độrộng tầng
trung gian, không phải cùng một siêu tham sốbềngoài. Mọi lợi thếbiểu kiến phải được
truy vềđúng biến gây ra nó.
4.3 Đa-seed, luôn luôn
Robustness single-seed dao động lớn và bịa ra lợi thế. Báo cáo mean±std qua ≥3 seed. Một
thứhạng nằm trong sai sốkhông phải một kết quả.
50
75
100
AURC
95
Single-seed
(1 lần chạy)
“advantage!”
79
Đa-seed
(3 lần, mean±std)
±19: không tin được
Hình 3: Minh họa: một lần chạy may mắn cho 95 và trông như có lợi thế; trung bình ba seed
chỉcòn 79 với độlệch ±19. “Lợi thế” đó là artifact của bất ổn huấn luyện.
4.4 Metric tổng hợp chống cherry-pick
Tóm cảđường cong bằng AURC (diện tích dưới đường accuracy–severity trên một dải cố
định) và σ∗(mức nghiêm trọng tới hạn). Hai metric này không cho phép chọn một điểm σ
đẹp; chúng buộc báo cáo toàn bộhành vi.
4.5 Audit shortcut và nhiễu held-out
Khi accuracy gần hoàn hảo, giải mã / soi đầu vào tìm shortcut tương quan với nhãn (một
thuộc tính bềmặt như kích thước / độphức tạp đầu vào), rồi test trên subset đã khửshortcut.
Với một defense, test trên loại nhiễu chưa train (blur / JPEG); nếu không, nó chỉlà “học đúng
tập test”.
4.6 Ba cờđỏ
Cảnh báo
“Hãy điều tra, đừng tin”: (1) accuracy 100% / AUC = 1.0 (nghi shortcut); (2) loss về0
tức thì (bài toán tách được tầm thường); (3) sweep lộn xộn / không đơn điệu (bất ổn
huấn luyện, không phải kiến trúc).
5 Lập luận và cách kểchuyện
5

=== p7 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
5.1 Hội tụ, không phải trôi dạt
Khi kết quả“đổi” qua các vòng, câu hỏi sống còn: nó hội tụhay dao động? Nếu mỗi lần tăng
độchặt mà kết luận đi cùng một hướng, đó là dấu hiệu của một kết quảthật.
Sốgốc
post-norm,
1 seed,
chỉso linear
“lợi thếlớn”
+ sửa noise
model
+ ablation
phi tuyến
do
tanh+bottleneck
+ đa-seed
thành phần mới
bét, variance lớn
Kết luận
ổn định
KHÔNG lợi thế
rigor ↑
rigor ↑
rigor ↑
Hình 4: Mỗi lớp nghiêm cẩn đẩy kết luận vềcùng một phía. Đó là hội tụtới sựthật. Quá
trình lặp này vô hình với reviewer: họchỉđọc bản cuối nhất quán.
5.2 Reframe trung thực khi tuyên bốchính sụp
Một kết quảâm được làm nghiêm cẩn, cộng một đóng góp dương, là một bài đăng được.
Một kết quảdương bịa ra là một lần reject cộng mất uy tín.
Công thức reframe
Negative (tuyên bốcũ sụp) + Cautionary methodology (chỉra vì sao tuyên bốsai
+ giao thức đểtránh) + Positive (một defense / đóng góp xây dựng hoạt động được).
Reviewer từng nghi ngờđúng hướng thường tôn trọng một bản revise xác nhận nghi
ngờcủa họmột cách nghiêm cẩn.
6 Phong cách viết Transaction
6.1 Một bài Transaction khác conference ởđâu
Conference
Transaction
Bài toán
một ý mới, phạm vi hẹp
formulation cứng, ràng buộc ghép,
quy mô lớn
Thực nghiệm
đủchứng minh ý
ablation cô lập + đa-seed + sensitivity +
so SOTA
Bềsâu
“nó chạy”
“vì sao chạy, khi nào hỏng, so với gì”
Hình
minh họa ý tưởng
figure kết quả+ figure dòng chảy/kiến
trúc
Văn phong
gọn, bán ý tưởng
chặt, định nghĩa hình thức, không over-
claim
Bảng 1: Khác biệt cốt lõi. Transaction đòi bềsâu và sựchặt chẽ, không chỉmột ý mới.
6.2 Formulation cứng: Optimization-to-Learning
Một bài mạnh cần ba lớp: (1) nền toán chặt (tối ưu: BCD, MM, đối ngẫu Lagrange); (2) xử
lý bất định thực tế(mô hình ngẫu nhiên); (3) bước chuyển hợp lý sang AI nâng cao (DRL
6

=== p8 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
/ KAN / lượng tử) đểmởrộng quy mô. Trình bày bài toán cứng P1 (Mục 3.3), rồi roadmap
kép: Bước 1 một phương pháp toán cho ca đơn giản hóa; Bước 2 vì sao Bước 1 hỏng ởquy
mô lớn nên cần “vũ khí” AI / lượng tử.
6.3 Evaluation là phép thửbác bỏ
Ablation không phải đểtrang trí, mà là phép thửcó thểbác bỏluận điểm chính. Thiết kếmỗi
thí nghiệm sao cho nếu luận điểm sai, thí nghiệm sẽcho thấy điều đó. Đây là khác biệt giữa
“chứng minh tôi đúng” và “cốgắng chứng minh tôi sai, và thất bại”. Reviewer phân biệt
được hai thứnày.
6.4 Figure và table chuẩn Transaction
• Hai loại figure. Figure kết quả(đường cong có error bar, sinh từCSV) và figure dòng chảy
/ kiến trúc (vẽbằng TikZ, không dùng ảnh bitmap). Mọi figure phải nhìn tận mắt sau khi
render.
• Mọi sốkhớp CSV. Sinh lại figure bằng script từkết quả; bỏbảng nào có sốkhông tái lập
được (chúng tôi đã bỏmột bảng latency vì các con sốms là đo một lần, không tái lập).
• Bảng có header màu, zebra, booktabs. Dễđọc, đồng nhất; metric tổng hợp (AURC, σ∗)
đặt ởcột cuối.
6.5 Related work và định vị
Cite văn liệu cho mọi kỹthuật “đã biết” bạn dùng (vd noise-aware training quy vềcommon-
corruptions); định vịđóng góp trung thực so với chúng; đừng bán một method đã biết là
mới. Một câu định vịthẳng thắn mạnh hơn mười câu tựkhen.
6.6 Cấu trúc và văn phong
Theo IMRaD chặt: Introduction (đóng góp liệt kê rõ), Related work (khoảng trống), Method
(formulation + thuật toán), Experiments (setup + ablation + sensitivity), Discussion (vì sao /
giới hạn), Conclusion. Math inline dùng $...$; bài toán tối ưu trong aligned. Tên bài nói đóng
góp trung thực, không phải tuyên bố-người-hùng. Phần kỹthuật bằng tiếng Anh; không
over-claim.
7 Cơ chếrevise một bài Transaction
7.1 Hai bản từmột nguồn
Giữmột body.tex chung và hai driver: main.tex (sạch, định nghĩa \rev{#1}=#1) và main_highlight.tex
(bôi vàng, soul + \hl). Sửa ởbody.tex là đồng bộcảhai; reviewer nhận cảbản đánh dấu lẫn
bản sạch.
Cảnh báo
Gói soul (\hl) vỡvới \url, \cite, \texttt có gạch dưới, và math hiển thị. Đểnhững thứ
đó ngoài vùng highlight; math inline ngắn thường ổn.
7

=== p9 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
7.2 Thư phản hồi từng comment
Trảlời từng comment kèm sốliệu mới; mởđầu bằng một general response thẳng thắn nói
kết luận đã đổi và vì sao. Trích reviewer trong một box, đặt câu trảlời ngay dưới, và trỏtới
đúng mục / bảng / figure trong bản đã sửa. Build thành PDF riêng.
8 Verify cuối: kiểm tra đa-chiều độc lập
Trước khi nộp, kiểm bản cuối bằng các luồng độc lập, mỗi luồng đối chiếu với một nguồn
sựthật riêng, đểkhông “tựchấm bài mình”.
Bản cuối
(paper)
1. Sốvs data (CSV)
2. Figures & refs
3. Quét tàn
dư kết quảcũ
4. Tables
5. Build & references
✓
✓
✓
✓
✓
Hình 5: Năm luồng verify độc lập. Các lỗi thật (một con sốsingle-seed sót, một caption tràn,
một câu khẳng định cũ) được bắt và sửa, rồi build lại sạch.
Việc cần làm
Bộkiểm tối thiểu mỗi luồng build: 0 lỗi LaTeX, 0 Overfull \hbox, 0 undefined reference,
0 undefined citation, 0 cảnh báo bibtex. Mọi sốtrong prose/bảng/figure truy được về
CSV tới từng chữsố.
9 Chuỗi kinh nghiệm và checklist nộp
9.1 Chuỗi cho các paper sau
Gộp các skill và bài học thành một dây chuyền dùng lại được:
transaction-architect
formulation cứng
paper-to-code
thực nghiệm sâu
bộkỷluật
(đa-seed, audit)
tikz-figure
figure kết quả
+ dòng chảy
reframe
trung thực
hai bản
+ response letter
verify đa-chiều
→nộp
Hình 6: Dây chuyền tái dùng: làm cứng bài toán →thực nghiệm sâu →bộkỷluật →figure
chuẩn →(nếu tuyên bốsụp) reframe trung thực →hai bản + thư phản hồi →verify →nộp.
8

=== p10 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
9.2 Checklist trước khi nộp
Bảng 2 là cổng kiểm cuối: chạy qua nó trước khi nhấn nút nộp, xem mỗi dòng “chưa xong”
là một việc phải làm chứkhông phải mục đểbỏqua. Mười hai hạng mục đi theo đúng trình
tựdây chuyền ởMục 9.1, từlàm cứng bài toán tới verify. Đáng chú ý nhất: mục 3 (đa-seed
cho mọi bảng/figure chính) giữcho bài không tựmâu thuẫn, còn mục 6 (defense trên nhiễu
held-out) cùng một dataset thứhai là hai đòn-bẩy tùy chọn nhưng mạnh nhất đểnâng bài
từ“rigorous negative” lên “nghiên cứu hoàn chỉnh”. Còn một dòng bắt buộc ×, bài chưa
sẵn sàng nộp.
#
Hạng mục
Xong
1
Bài toán qua bài kiểm anti-toy; threat model đúng thang, ghi rõ
✓
2
Ablation cùng tham sốcô lập đúng thành phần được tuyên bố
✓
3
Đa-seed: mọi bảng/figure chính có mean±std
✓
4
Confound được kiểm soát (vd cùng độrộng bottleneck)
✓
5
Audit shortcut dataset + eval trên subset đã khử
✓
6
Defense (nếu có) test trên nhiễu held-out
× tùy chọn
7
Tên/abstract/kết luận nói đóng góp trung thực
✓
8
Thư phản hồi từng comment kèm sốliệu
✓
9
Bản sạch + bản highlight đồng bộtừmột nguồn
✓
10
Figure sinh từCSV, đã nhìn tận mắt; bỏsốkhông tái lập
✓
11
Bio tác giả, provenance dataset, Data & Code availability
✓
12
Verify đa-chiều: build sạch, mọi sốkhớp CSV
✓
Bảng 2: Checklist trước khi nhấn nút nộp. Mục 6 và một dataset thứhai là hai đòn-bẩy tùy
chọn đểnâng từ“rigorous negative” lên “nghiên cứu hoàn chỉnh”.
10 Lời kết
Tài liệu này bắt đầu từmột tình huống không vui: một tuyên bốtrung tâm, “thành phần
mới giúp mô hình bền hơn trước nhiễu”, đã sụp đổkhi bịkiểm chứng nghiêm túc. Nhưng
chính chỗđó lại là bài học lớn nhất. Khi con sốđẹp đến từmột seed may mắn, một thang
nhiễu mơ hồ, hay một shortcut trong dữliệu, thì việc trung thực không phải là mất mát mà
là cách duy nhất giữcho công trình đứng vững được lâu. Một negative result chặt chẽcộng
với một defense thực sựhoạt động vẫn là một bài đăng được; một positive result được tô
vẽthì sớm muộn cũng đổ, kéo theo uy tín của tác giả.
Điều tôi muốn người đọc mang theo không phải các con sốAURC hay chi tiết của một
bài cụthể, mà là trình tự: làm cứng bài toán trước, dựng thực nghiệm đủkỷluật đểnó
không thểnói dối, rồi mới đểcâu chuyện tựnổi lên từdữliệu. Phong cách Transaction
không nằm ởcâu chữhoa mỹ, mà ởchỗmỗi khẳng định đều có một thí nghiệm đứng sau
và mỗi con sốđều bảo vệđược trước bất kỳai hỏi tới. Áp dây chuyền trong Mục 9 ngay từ
đầu, thay vì khám phá lại nó trong một vòng revise căng thẳng, ta tiết kiệm hàng tháng và
viết ra những bài mà chính mình tin tưởng. Tài liệu sẽcòn được cập nhật sau mỗi bài báo;
nếu nó giúp một đồng nghiệp tránh được một vòng revise, hoặc giúp một nghiên cứu sinh
dám báo cáo đúng những gì thí nghiệm cho thấy, thì nó đã làm xong việc của mình.
9

=== p11 ===
Playbook: làm & viết paper robustness
đúc kết từmột vòng major revision
Đúc kết
Bài bền nhất không phải bài có con sốđẹp nhất, mà là bài mà tác giảbảo vệđược
từng con sốtrước bất kỳreviewer nào. Một bài Transaction được dựng ngược với
trực giác: làm cứng bài toán và thực nghiệm trước, đểcâu chuyện trung thực tựnổi
lên. Lần sau, áp dây chuyền này ngay từđầu thay vì khám phá lại nó trong một vòng
revise.
Biên soạn bởi ĐỗPhúc Hảo (Phuc Hao Do), Member IEEE.
Khoa Công nghệThông tin, Trường Đại học Kiến trúc Đà Nẵng • haodp@dau.edu.vn
Đúc kết từmột vòng major revision ởtạp chí IEEE Transactions, 2026.
10