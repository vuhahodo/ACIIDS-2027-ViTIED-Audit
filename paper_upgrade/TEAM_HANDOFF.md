---
permalink: rivf-engagement-benchmark/paper-upgrade/team-handoff
title: TEAM_HANDOFF
type: note
---

# Hướng dẫn cho team: đọc project và làm tiếp (2026-10-27)

Tài liệu này để team (và AI mà team dùng) hiểu bài ACIIDS đang ở đâu, quy tắc bắt buộc, và cách tiếp tục nghiên cứu. Viết cho người trong team, không giả định đã đọc lịch sử trao đổi.

## 1. Bài đang ở đâu
- Bản nộp an toàn: `paper_upgrade/aciids_lncs_draft/submission_v5.pdf` (15 trang, đã Codex kiểm). v6 chỉ là bản mở rộng, chỉ dùng nếu `artifacts/autopilot/AUTOPILOT_FINAL_REPORT.md` nói đã kiểm.
- Bài là **kiểm toán đo lường hồi cứu** trên ViTIED công khai (9.114 bài, 384 creator): đơn vị đánh giá (bài hay creator), cờ duration bằng 0, biểu diễn văn bản. Không phải mô hình dự báo viral mới.
- Đọc theo thứ tự: `INSIGHTS_PHAT_TRIEN_BAI.md` → `FINAL_PLAN_V6.md` → `artifacts/team_data_review/ASTRA_DIRECTION.md` và `DIRECTION_THINK.md` → `artifacts/autopilot/STATUS.md`.

## 2. Quy tắc bắt buộc (nếu vi phạm bài mất giá trị)
1. **Không dùng mô tả hook do AI sinh** (14 descriptor, cột `hook`, `hook_*`) trong kết quả chính. Transcript của team chỉ là phần mở rộng thăm dò trên tập con, và phải ghi "chưa kiểm định".
2. **Không viết "đã validated", kappa hay độ chính xác** cho nhãn AI cho đến khi có `agreement_report.json` và các file chấm của lần kiểm 200 mẫu. Cần team cung cấp: cách chọn 200 mẫu, số người chấm, kết quả. Thiết kế hiện có chỉ phủ chú thích 5 giây đầu, không phủ toàn bộ transcript.
3. **Không tuyên bố nhân quả, dự báo sớm, "state of the art", "đầu tiên".** Kết quả null báo là null.
4. **Mọi con số trong bài phải truy về CSV/macro**, không gõ tay. Không lấy số từ tài liệu phản biện nội bộ hay từ prompt AI.
5. **Không sửa v4/v5 tại chỗ.** Muốn đổi, sao chép sang file mới.
6. Mục tác giả, đạo đức, điều khoản dữ liệu ViTIED, kế hoạch release, kiểm tra tương đồng: chỉ chủ dự án quyết.

## 3. Cách dùng AI để đọc và nghiên cứu tiếp
- **Giao AI đọc repo trước khi hỏi.** Prompt mẫu đã chuẩn hóa: `artifacts/agent_bus/PROMPT_FINAL_ASTRA.md` (đóng vai Area Chair, ràng buộc trung thực, yêu cầu một file đầu ra). Dùng cho Astra, Codex hoặc mô hình khác. Với mô hình không đọc được repo, dán kèm `submission_v5.tex` và `RESULTS_G11.md`.
- **Phân vai nhiều AI** (đã dùng và hiệu quả): một AI làm việc thực nghiệm (chạy code theo spec), một AI khác chỉ **kiểm** (đọc, đối chiếu CSV, không sửa), một người/AI điều phối. Không để cùng một AI vừa làm vừa tự chấm PASS: Gemini từng báo "tối đa 0,001" trong khi giá trị thật là 0,0016, và chỉ lần kiểm độc lập mới bắt được.
- **Mỗi task AI có spec ghi sẵn** (`artifacts/agent_bus/gemini_task_G*.md`): danh sách file được phép tạo, thiết kế đóng băng, họ kiểm định, test âm tính (cố tình chèn rò rỉ thì script phải lỗi). Muốn thêm thí nghiệm, copy một spec và sửa.
- **Hỏi AI những câu kiểm chứng được**, không hỏi "bài có hay không". Ví dụ: rò rỉ nào có thể có, estimand có định nghĩa chưa, comparator có công bằng không, câu nào trong bài không có CSV chống lưng.
- **Kiểm chéo mọi trích dẫn AI đề xuất** (DOI, tác giả, năm, venue) bằng cách mở trang gốc. AI từng bịa hoặc nhầm; `artifacts/literature_candidates/` mới chỉ là danh sách nội bộ.
- **Cảnh giác prompt kiểu "tạo đột phá"**: mô hình sẽ bịa số để đáp ứng. Prompt tốt đưa sự thật đã kiểm, giới hạn rõ, và đòi nêu UNVERIFIED.

## 4. Việc team có thể làm tiếp (ưu tiên)
1. Cung cấp kết quả kiểm 200 mẫu (`agreement_report.json`, file JSON chấm, mô tả cách chọn mẫu). Đây là chứng cứ độ tin cậy thật cho phần transcript.
2. Hỏi lại nguồn gốc: số video 7.915 so với 7.916 file JSON, "27 đặc trưng" so với bảng 18 và 68 cột, run log của pipeline.
3. Tìm dataset công khai thứ hai có duration, caption và lượt xem theo thời gian (kiểm giấy phép) để tái lập phát hiện duration và creator-disjoint.
4. Xác minh các bài trong `artifacts/literature_candidates/candidates.csv` (mở từng bài), tìm pipeline tạp chí/Scopus để áp nguyên tắc "thay một mắt xích".
5. Bài tiếp theo (không cho bản nộp này): kiểm định nhãn AI bằng người chấm mù, mô hình đa phương thức, giao thức lịch sử creator.

## 5. Trước khi đẩy lên GitHub (chủ dự án kiểm)
- **Dữ liệu transcript của team**: `artifacts/matched_transcripts/matched_table.csv` chứa **văn bản transcript** và `artifacts/transcript_extension/` có dự đoán theo hàng và embedding (~22 MB). Xác nhận quyền phân phối trước khi đẩy; nếu chưa chắc, thêm vào `.gitignore` hoặc không commit.
- **Dữ liệu ViTIED thô** và dự đoán theo hàng: kiểm điều khoản nguồn.
- **Thư mục `team_reference/`**: chứa văn bản tài liệu của team và bài báo của chủ dự án; kiểm xem có được công khai không.
- **Không commit** `catboost_info/`, các tệp tạm, file `.env`/khóa API (nếu có).
- File PDF `ACIIDS_FINAL_FOR_SUBMISSION.pdf` đang là bản cũ; Gemini từng rebuild làm lệch 1 byte. Chọn `git restore` hoặc đưa v5/v6 đúng.
- Chạy `git status` và đọc từng file mới trước khi commit; tôi (Claude) chưa commit gì.
- Nhánh hiện tại: `feature/paper-upgrade`.
---

## 6. Mục tiêu hội nghị: ACIIDS 2027 (đọc trước khi làm)
- Hội nghị nộp bài: **ACIIDS 2027** (Intelligent Information and Database Systems), định dạng **LNCS (Springer)**, **12–15 trang kể cả tài liệu tham khảo**, hạn **31/10/2026**. (Hạng hội nghị và giờ chốt chính xác do chủ dự án báo, cần kiểm lại trên trang chính thức.)
- ACIIDS ưa bài có **phương pháp rõ, thực nghiệm kiểm soát chặt, trình bày trung thực**, không cần mô hình nặng. Bài này đi theo hướng "kiểm toán đo lường" (đơn vị đánh giá, duration, biểu diễn văn bản), nên đóng góp là **giao thức và công thức kiểm chứng được**, không phải điểm số cao hơn.
- Mọi việc mới phải trả lời được: "reviewer ACIIDS sẽ hỏi gì, và có số liệu nào bảo vệ câu trả lời không?"

## 7. Làm việc với Git (dành cho người chưa quen), bằng AI
Repo: https://github.com/thanhkira16/RIVF (nhánh làm việc: `feature/paper-upgrade`). Bạn không cần nhớ lệnh git: giao cho AI (Claude Code, Codex...) làm theo hai prompt dưới. **Luôn đọc kết quả AI báo trước khi cho nó push.**

**Bước 1: kéo code về (làm một lần, hoặc mỗi khi bắt đầu ngày mới)** — dán prompt này cho AI đang mở trong thư mục project:
```
Hãy kéo code mới nhất của repo này về giúp tôi, không làm mất công việc chưa lưu.
1) Chạy git status và cho tôi xem có file nào đang sửa dở.
2) Nếu có thay đổi chưa commit, DỪNG và hỏi tôi, không tự xóa hay ghi đè.
3) Nếu sạch: git fetch origin rồi git checkout feature/paper-upgrade rồi git pull origin feature/paper-upgrade.
4) Đọc paper_upgrade/TEAM_HANDOFF.md, paper_upgrade/INSIGHTS_PHAT_TRIEN_BAI.md và paper_upgrade/FINAL_PLAN_V6.md, rồi tóm tắt cho tôi bằng tiếng Việt: bài đang ở đâu, việc nào còn mở. Không sửa file nào ở bước này.
```

**Bước 2: sau khi làm xong, commit và push chuyên nghiệp** — dán prompt này:
```
Tôi đã làm xong một phần việc. Hãy commit và push giúp tôi theo quy trình chuyên nghiệp, từng bước và hỏi tôi trước khi push:
1) Chạy git status và git diff --stat, liệt kê file đã đổi và giải thích ngắn từng file.
2) KHÔNG đưa vào commit: dữ liệu thô, file dự đoán theo hàng, văn bản transcript của team, khóa/API key, catboost_info/, file tạm, file PDF build nháp. Nếu nghi ngờ file nào, hỏi tôi.
3) Chia thành các commit nhỏ theo chủ đề (ví dụ: code thí nghiệm riêng, kết quả/báo cáo riêng, tài liệu riêng). Dùng git add từng nhóm file, không dùng git add -A.
4) Viết message theo Conventional Commits, tiếng Anh, dòng đầu <= 72 ký tự, dạng "feat(paper): ...", "fix(...)", "docs(...)", "chore(...)", kèm thân giải thích LÀM GÌ và VÌ SAO, và ghi số liệu từ file CSV nếu có.
5) Cho tôi xem git log --oneline và danh sách commit sẽ push, chờ tôi đồng ý.
6) Sau khi tôi đồng ý: git push origin feature/paper-upgrade. Không dùng --force. Không push lên main.
7) Báo kết quả push và link commit.
```
Lưu ý cho người mới: `commit` là lưu một mốc trên máy bạn; `push` mới đưa mốc đó lên GitHub. Không bao giờ dùng `--force`; nếu AI đề nghị, hãy dừng và hỏi.
