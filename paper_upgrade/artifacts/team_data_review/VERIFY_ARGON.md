---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-argon
title: VERIFY_ARGON
type: note
---

## Final narrow recheck, 2026-10-27

**Final verdict: PASS for the regenerated v5 review package.** The prior `9{,` error is corrected to `9.096` in `04_formulas_explained_vi.md`. The stale `references.bib` is absent from both the package and manifest. `01_paper/submission_v5.pdf` has SHA-256 `602337d2283a7f8c3727216ee267b28744b586dad45c0b74d76bfde34f9c798f`, matching the rebuilt manuscript PDF. The v5 references in `03`–`06` were checked against the manuscript: Tables 3–9 and Fig. 1a/1b where cited, and Eqs. 2–6, including the duration and bootstrap explanations. Table 11 is identified only as the former threshold table in the version history.

The previous ten corrections remain intact: Argon's role is marked UNVERIFIED; the data counts are readable; the claim and licensing wording are scoped; references and review questions are corrected; ethics is left unresolved; the one-page claim and hook references are gone; terminology is corrected. Search of package Markdown/source plus extracted PDF text found zero hook mentions. Manifest verification found 27 payload entries and 27 payload files, no missing or extra paths, and no hash or byte-count mismatch. The owner-only ethics, AICON overlap, anonymity, and release statuses remain UNVERIFIED in the package, as required.

## G7R narrow recheck, 2026-10-27

**Verdict: FAIL — one exact correction remains.** G7R corrected the previously flagged role wording, summary data counts and claim scope, licensing statement, current v4 equation/table references (including Fig. 1a), Q1/Q7/Q8/Q12, ethics checklist, one-page claim, hook mentions, and the requested terminology in the identified locations. The package has 26 payloads plus `MANIFEST.csv`; all 26 listed SHA-256 hashes and byte counts match the files, with no unlisted files. Embedded v4 PDF SHA-256 is `045a6843cb566ca0b131645e2098b4df310e9b59eb7d6c181a9efd6104bbb75a`. No new raw data, internal bus/agent names, or declared ethics/anonymity status were found.

**Required exact fix:** `04_formulas_explained_vi.md`, line 15, still reads `9{, lượt xuất hiện kiểm tra gộp.` Replace the broken count with **`9.096 lượt xuất hiện kiểm tra gộp`**, from `\vNAppear = 9{,}096` in `tables_v3/numbers_v3.tex`. Fix its generator `task_b94_build_argon_package.py`, regenerate the package and manifest, and rerun the narrow check. The corrected `02_summary_vi.md` counts do not fix this separate occurrence. This G7R verdict supersedes the original verdict below for the regenerated file set; the original findings are retained as audit history.

# VERIFY ARGON — package review, 2026-10-27

**Verdict: FAIL pending corrections below.** This is a read-only review of the 27-file package as inspected at `paper_upgrade/review_package_for_argon/`. The core paper and the numeric payloads checked are accurate, but the cover/summary include unsupported or overbroad statements, the summary has malformed counts, and several equation/table references are stale. Do not send this copy as a polished reviewer package until the listed text is corrected and the manifest is regenerated.

## Checks passed

- The package contains 26 payload files plus `MANIFEST.csv` (27 total). Every manifest row matches the corresponding file's SHA-256 and byte count; no unmanifested files were present.
- Embedded `01_paper/submission_v4.pdf` SHA-256 is exactly `045a6843cb566ca0b131645e2098b4df310e9b59eb7d6c181a9efd6104bbb75a` (15 pages).
- Generated v4 table/macro values agree: table rounds random-order P@10%/NDCG@10% to `0.100`/`0.508`, matching macros `0.1003`/`0.5079`; rank components `+0.0430` and `-0.0023` match their macros and the paper's exploratory decomposition. The package's listed primary contrasts, interval endpoints, duration contrasts, and protocol figures match the manuscript's printed values on spot-check. Treat printed rounded values as rounded, not exact reproductions.
- The package does not contain raw source CSVs, raw video/media, prediction-level files, the team review directory, named agents/coordinators, or internal bus/run instructions. It contains no hook feature/data file, but it does mention hook-based work in the README and version history. Because the requested exclusion says “no hook,” the package does not yet meet that requirement literally; remove those historical references as specified below.
- No author ethics approval, consent, exemption, reuse permission, anonymity status, release commitment, or AICON overlap resolution is asserted as settled. Those are presented as owner checklist items, although the checklist wording about ethics should be neutralized below.
- The paper's own claims are appropriately scoped in the abstract and conclusion: retrospective association, no causal claim, no early-virality claim, and no deployable cold-start inference. The package itself needs the corrections below to meet that same standard.

## Required exact corrections

1. **Argon's role is UNVERIFIED.** `00_README_Argon.md` calls Argon “Independent External Reviewer / Academic Advisor,” but the role/relationship is unknown. Replace that line with:  
   `**Intended reader:** Argon (role and relationship to the authors UNVERIFIED; review requested by the project owner).`  
   Also change “được chuẩn bị dành riêng cho Argon” to “được chuẩn bị để xin ý kiến của Argon”; do not represent independence or academic-advisor status as established.

2. **Malformed counts in `02_summary_vi.md`.** Replace the Data paragraph with:  
   `Nghiên cứu sử dụng toàn bộ 9.114 bài đăng từ 384 nhà sáng tạo trong bộ dữ liệu công khai ViTIED, gồm tệp training (7.409 bài) và tệp streaming (1.705 bài). Trường thời lượng được mã hóa bằng 0 ở 4.704 bài đăng (51,6%).`  
   Current `9{, video`, `7{, video`, etc. are broken remnants of TeX macros and are not readable Vietnamese.

3. **Overgeneralized summary claim.** In `02_summary_vi.md`, replace the “Honest Claim in One Sentence” with:  
   `Các kết quả là mối liên hệ hồi cứu trong một tập dữ liệu quan sát công khai. Phép hoán vị văn bản trong từng creator phù hợp với khả năng văn bản mang thông tin ở cấp creator, nhưng không chứng minh cơ chế đó; cờ thời lượng zero-coded là một tín hiệu dự báo trong các cấu hình metadata đã khảo sát. Kết quả không xác lập dự báo lan truyền sớm, tác động nhân quả của văn bản, hay khả năng khái quát sang nền tảng khác.`  
   The current “phần lớn tín hiệu xếp hạng phản ánh đặc trưng định danh nhà sáng tạo ...” improperly generalizes a qualified interpretation of one permutation pattern and the duration ablation to all ranking signal. Add “đối với kết quả chính” to the sentence describing no within-creator/top-decile gain, so it does not erase the exploratory ≥24-hour growth result.

4. **Unsupported licensing/privacy assertion in `00_README_Argon.md`.** Replace “Việc phân phối lại tệp media thô không thuộc phạm vi cấp phép công khai và vi phạm quyền riêng tư của nền tảng” with:  
   `Gói này không kèm tệp video hoặc dữ liệu CSV cấp hàng. Căn cứ cho phép truy cập, sử dụng và phân phối lại từng loại dữ liệu cần được tác giả xác nhận theo điều khoản nguồn và quy định áp dụng.`  
   Whether redistribution violates a license or platform privacy is **UNVERIFIED** from this package; do not claim a violation as fact. The paper may accurately say it does not redistribute media, but the package cannot establish licensing status.

5. **Stale references in `03_claims_and_evidence.md`.** Update the row locations to current v4 numbering: (1) Table 7 for levels and Table 6 for primary contrasts; (2) Table 3 and Figure 1 (verify panel letter against the figure before retaining “1a”); (3) Tables 4–5 and Eq. 6; (4) Table 9 for paired centered/retrieval contrasts, Table 7 for levels, Eq. 2 for rank decomposition. Make row 4 explicitly say “đối với kết quả chính”; current phrasing reads as a claim across all outcomes. Replace “Supported (Được hỗ trợ đầy đủ)” with “Supported for the stated descriptive estimates; inferential interpretation is conditional/exploratory” (Vietnamese equivalent) because the paper reports exploratory contrasts conditional on saved fits and reused splits, not confirmatory proof.

6. **Stale equation numbers in `04_formulas_explained_vi.md`, `05_changes_since_first_draft.md`, and `06_questions_for_Argon.md`.** Current v4 is Eq. 2 (rank covariance), Eqs. 3–4 (estimands/bootstrap), Eq. 5 (random reference), Eq. 6 (duration identity). Replace old Eq. 11/12–13/14/16 references accordingly. In particular, the change log currently calls Eq. 14 random reference, Eq. 16 duration identity, Eq. 11 rank decomposition; all are wrong for v4.

7. **Neutralize leading reviewer questions in `06_questions_for_Argon.md`.** Suggested exact replacements:
   - Q1: `Bài báo được định vị là kiểm toán thực nghiệm về cách giao thức đánh giá, trường thời lượng và cách biểu diễn văn bản liên hệ với kết quả xếp hạng. Theo bạn, định vị và phạm vi đóng góp này có rõ và phù hợp với độc giả ACIIDS không? Vì sao?`
   - Q8: `Phép hoán vị hàng đặc trưng văn bản trong từng creator hỗ trợ những diễn giải nào về chênh lệch giữa post-random và creator-disjoint, và những diễn giải nào chưa được dữ liệu phân biệt?`
   - Q12: `Kết quả top-decile của bài báo nên được trình bày ở đâu và với mức nhấn mạnh nào, xét các khoảng tin cậy và việc chúng khác nhau theo outcome?`
   Also change Q7 from asking whether the existing characterization “đã đủ thận trọng chưa” to asking what interpretation of E5 is warranted by the evidence and its limitations. These forms invite critique without presupposing the desired answer.

8. **Neutralize ethics checklist in `07_limitations_and_open_items.md`.** Replace “Khẳng định tính tuân thủ...” with:  
   `Xác nhận tình trạng xem xét/phê duyệt hoặc căn cứ xác định không cần xem xét đạo đức, cùng tình trạng quản trị và điều khoản sử dụng dữ liệu. Các nội dung này hiện UNVERIFIED; không suy ra miễn trừ chỉ từ việc dữ liệu công khai.`

9. **README length claim.** `02_summary_vi.md` is described as “súc tích 1 trang”; it is a multi-section Markdown document with five result groups, not a verified one-page rendered artifact. Replace with “bản tóm tắt bằng tiếng Việt” unless a rendered one-page version is actually checked.

10. **Remove hook references to meet the package exclusion literally.** In `00_README_Argon.md`, remove the current exclusion item 2 about “AI Hook Descriptors”; replace it with `Bản v4 chỉ sử dụng các trường trong hai tệp CSV công khai của ViTIED được liệt kê trong bài báo.` In `05_changes_since_first_draft.md`, replace the heading “Bản thảo thử nghiệm ban đầu (Hook-based Multimodal Draft)” and its two bullets with: `### 1. Bản thảo phạm vi ban đầu` and `- Phân tích trước đây dùng một tập con 7.046 bài; bản v4 chuyển sang toàn bộ 9.114 bài trong hai tệp CSV ViTIED.` Remove the phrase “Hook-free” from the v2 heading. This preserves the material change in corpus support without shipping legacy hook-related discussion.

## Vietnamese / outside-reader assessment

The Vietnamese is generally understandable and technical terms are often usefully paired with English, but it mixes English labels, Vietnamese prose, and TeX macros unevenly. Fixing the count placeholders and terminology (“hạt chia mẫu” → “seed chia mẫu” or “lần chia mẫu”; “Tăng trưởng văn bản” → “mức tăng nhờ văn bản”) will improve clarity. The package should address Argon neutrally by name without assuming role, independence, or authority. Its review questions should ask what the evidence supports rather than whether the current authors' preferred framing is persuasive.

## Verification boundary

Manifest and selected numeric checks were performed read-only against the package and frozen v4 files. The v4 PDF hash is confirmed; no package files were changed or sent to Argon. Exact authorship, ethics, permissions, data-license interpretation, ACIIDS policy, and Argon's role remain **UNVERIFIED** and require owner confirmation. After applying the corrections, regenerate `MANIFEST.csv` and rerun the package hash check; a PASS would then apply only to that specific file set and hash.
