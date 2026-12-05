from __future__ import annotations

import hashlib
import random
from typing import Any

from scripts.data_banks.grammar_theories_full import CANONICAL_TOPICS, GRAMMAR_THEORIES


def _pick_balanced_answers(idx: int, opts_values: list[str], correct_val: str) -> tuple[dict[str, str], str]:
    letters = ["A", "B", "C", "D"]
    rng = random.Random(idx * 7919 + sum(ord(c) for c in correct_val))
    shuffled = list(opts_values)
    rng.shuffle(shuffled)
    opt_map = {letters[i]: shuffled[i] for i in range(4)}
    corr_letter = next(k for k, v in opt_map.items() if v == correct_val)
    return opt_map, corr_letter


def _make_q(
    idx: int,
    topic: str,
    prompt: str,
    options_list: list[str],
    correct_val: str,
    formula: str,
    exp_vi: str,
    trans_vi: str,
    distractor_notes: dict[str, str],
    vocab: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    opt_map, corr_letter = _pick_balanced_answers(idx, options_list, correct_val)
    dist = {}
    for k, val in opt_map.items():
        if k == corr_letter:
            dist[k] = f"ĐÚNG — '{val}' khớp chuẩn cấu trúc ngữ pháp & nghĩa câu."
        else:
            dist[k] = distractor_notes.get(val, f"SAI — '{val}' không phù hợp từ loại/cấu trúc của câu.")
    qid_hash = hashlib.md5(f"{topic}::{prompt}".encode("utf-8")).hexdigest()[:10]
    return {
        "id": f"gram_{qid_hash}",
        "exam_id": "toeic_grammar_bank",
        "question_number": idx,
        "part": 5,
        "group_id": f"gram_g_{qid_hash}",
        "group_title": f"Grammar Drill #{idx}",
        "group_passage": "",
        "group_passage_vi": "",
        "prompt": prompt,
        "options": opt_map,
        "correct_option": corr_letter,
        "audio_url": "",
        "image_url": "",
        "transcript": prompt.replace("______", correct_val),
        "transcript_vi": trans_vi,
        "speaker_accents": "",
        "grammar_topic": topic,
        "grammar_formula": formula,
        "explanation_vi": exp_vi,
        "distractor_analysis": dist,
        "key_vocab": vocab or [],
    }


def _gen_topic_1(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[0]
    # (noun, verb, adj, adv, n_vi, adj_vi, adv_vi, obj_phrase, obj_vi)
    families = [
        ("efficiency", "optimize", "efficient", "efficiently", "hiệu suất", "hiệu quả", "một cách hiệu quả", "sorting process", "quy trình phân loại"),
        ("reliability", "rely", "reliable", "reliably", "độ tin cậy", "đáng tin cậy", "một cách tin cậy", "delivery schedule", "lịch giao hàng"),
        ("clarity", "clarify", "clear", "clearly", "sự rõ ràng", "rõ ràng", "một cách rõ ràng", "safety instruction", "chỉ dẫn an toàn"),
        ("accuracy", "verify", "accurate", "accurately", "độ chính xác", "chính xác", "một cách chính xác", "financial forecast", "dự báo tài chính"),
        ("promptness", "expedite", "prompt", "promptly", "sự kịp thời", "nhanh chóng", "ngay lập tức", "customer response", "phản hồi khách hàng"),
        ("creativity", "create", "creative", "creatively", "sự sáng tạo", "sáng tạo", "một cách sáng tạo", "ad campaign", "chiến dịch quảng cáo"),
        ("sustainability", "sustain", "sustainable", "sustainably", "tính bền vững", "bền vững", "một cách bền vững", "energy project", "dự án năng lượng"),
        ("confidentiality", "secure", "confidential", "confidentially", "tính bảo mật", "bảo mật", "một cách bảo mật", "client file", "hồ sơ khách hàng"),
        ("affordability", "afford", "affordable", "affordably", "giá phải chăng", "hợp túi tiền", "với giá phải chăng", "software plan", "gói phần mềm"),
        ("productivity", "produce", "productive", "productively", "năng suất", "năng suất cao", "một cách hiệu quả", "remote workshop", "buổi làm việc từ xa"),
        ("flexibility", "adapt", "flexible", "flexibly", "sự linh hoạt", "linh hoạt", "một cách linh hoạt", "work policy", "chính sách làm việc"),
        ("consistency", "maintain", "consistent", "consistently", "sự nhất quán", "nhất quán", "một cách đều đặn", "quality standard", "tiêu chuẩn chất lượng"),
        ("exclusivity", "exclude", "exclusive", "exclusively", "tính độc quyền", "độc quyền", "dành riêng", "loyalty offer", "ưu đãi thành viên"),
        ("attractiveness", "attract", "attractive", "attractively", "sức hấp dẫn", "hấp dẫn", "một cách bắt mắt", "retail display", "kệ trưng bày bán lẻ"),
        ("decisiveness", "decide", "decisive", "decisively", "sự quyết đoán", "quyết đoán", "một cách quyết đoán", "team leadership", "lãnh đạo nhóm"),
        ("thoroughness", "inspect", "thorough", "thoroughly", "sự kỹ lưỡng", "kỹ lưỡng", "một cách kỹ lưỡng", "safety audit", "kiểm toán an toàn"),
        ("prosperity", "prosper", "prosperous", "prosperously", "sự thịnh vượng", "phát đạt", "một cách phát đạt", "regional branch", "chi nhánh khu vực"),
        ("punctuality", "schedule", "punctual", "punctually", "sự đúng giờ", "đúng giờ", "một cách đúng giờ", "flight departure", "chuyến bay khởi hành"),
        ("convenience", "facilitate", "convenient", "conveniently", "sự tiện lợi", "thuận tiện", "một cách thuận tiện", "shuttle route", "tuyến xe trung chuyển"),
        ("popularity", "popularize", "popular", "popularly", "sự phổ biến", "được ưa chuộng", "rộng rãi", "mobile app", "ứng dụng di động"),
        ("competitiveness", "compete", "competitive", "competitively", "tính cạnh tranh", "cạnh tranh", "một cách cạnh tranh", "wholesale rate", "mức giá bán sỉ"),
        ("generosity", "donate", "generous", "generously", "lòng hào phóng", "hào phóng", "một cách hào phóng", "grant fund", "quỹ tài trợ"),
    ]
    actors = ["The regional director", "Our logistics team", "The accounting office", "Every branch supervisor", "The marketing coordinator", "Our IT department"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for fam in families:
        n, v, adj, adv, n_vi, adj_vi, adv_vi, obj, obj_vi = fam
        for act in actors:
            patterns = [
                (
                    f"{act} designed a ______ {obj} for next quarter.",
                    [n, v, adj, adv],
                    adj,
                    "a/an + Adj + Noun",
                    f"Giữa mạo từ 'a' và cụm danh từ '{obj}' cần Tính từ '{adj}' ({adj_vi}).",
                    f"{act} đã thiết kế một {obj_vi} {adj_vi} cho quý tới.",
                    {n: f"SAI — '{n}' là danh từ.", v: f"SAI — '{v}' là động từ.", adv: f"SAI — '{adv}' là trạng từ."},
                ),
                (
                    f"{act} managed the {obj} ______ throughout the year.",
                    [n, v, adj, adv],
                    adv,
                    "Verb + Object + Adv (Trạng từ bổ nghĩa cho động từ 'managed')",
                    f"Cuối mệnh đề đã đủ S+V+O, cần Trạng từ '{adv}' ({adv_vi}) bổ nghĩa cách thức cho động từ 'managed'.",
                    f"{act} đã quản lý {obj_vi} {adv_vi} suốt cả năm.",
                    {n: f"SAI — '{n}' là danh từ.", v: f"SAI — '{v}' là động từ.", adj: f"SAI — '{adj}' là tính từ."},
                ),
                (
                    f"The remarkable ______ of the new {obj} impressed every stakeholder.",
                    [n, v, adj, adv],
                    n,
                    "The + Adj (remarkable) + Noun + of",
                    f"Sau mạo từ 'The' và tính từ 'remarkable', trước giới từ 'of' cần Danh từ '{n}' ({n_vi}).",
                    f"{n_vi.capitalize()} đáng chú ý của {obj_vi} mới đã gây ấn tượng với mọi cổ đông.",
                    {v: f"SAI — '{v}' là động từ.", adj: f"SAI — '{adj}' là tính từ.", adv: f"SAI — '{adv}' là trạng từ."},
                ),
                (
                    f"Wait until the {obj} is ______ updated before sending it.",
                    [n, v, adj, adv],
                    adv,
                    "be + Adv + V3/Adj (Trạng từ bổ nghĩa cho phân từ 'updated')",
                    f"Giữa 'is' và quá khứ phân từ 'updated' cần Trạng từ '{adv}' để bổ nghĩa mức độ.",
                    f"Hãy đợi tới khi {obj_vi} được cập nhật {adv_vi} trước khi gửi đi.",
                    {n: f"SAI — '{n}' là danh từ.", v: f"SAI — '{v}' là động từ.", adj: f"SAI — '{adj}' là tính từ."},
                ),
            ]
            for p_txt, opts, corr, form, exp, tr, dnotes in patterns:
                if p_txt in seen:
                    continue
                seen.add(p_txt)
                items.append(_make_q(idx, topic, p_txt, opts, corr, form, exp, tr, dnotes))
                idx += 1
                if len(items) >= target:
                    return items
    return items


def _gen_topic_2(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[1]
    subjects = ["the logistics division", "our accounting team", "the marketing department", "the Seattle warehouse", "our engineering group", "the regional office", "the customer support desk", "the legal committee", "the procurement unit", "our Tokyo branch"]
    objects = [
        ("the annual budget report", "báo cáo ngân sách năm", "finalize", "finalized", "finalizing"),
        ("the quarterly sales audit", "kiểm toán doanh số quý", "complete", "completed", "completing"),
        ("all client shipping labels", "mọi nhãn giao hàng khách", "verify", "verified", "verifying"),
        ("the updated safety manual", "sổ tay an toàn cập nhật", "publish", "published", "publishing"),
        ("the new accounting software", "phần mềm kế toán mới", "install", "installed", "installing"),
        ("damaged warehouse equipment", "thiết bị kho hư hỏng", "replace", "replaced", "replacing"),
        ("overseas customs documents", "chứng từ hải quan quốc tế", "approve", "approved", "approving"),
        ("downtown renovation permits", "giấy phép cải tạo trung tâm", "issue", "issued", "issuing"),
    ]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for subj in subjects:
        for obj, obj_vi, v0, v3, ving in objects:
            pats = [
                (
                    f"Yesterday afternoon, {subj} ______ {obj} ahead of schedule.",
                    [v0, v3, f"will {v0}", f"is {ving}"],
                    v3,
                    "Yesterday + Past Simple (V2/ed)",
                    f"Có trạng từ quá khứ xác định 'Yesterday afternoon' -> động từ chia Quá khứ đơn '{v3}'.",
                    f"Chiều hôm qua, {subj} đã hoàn tất {obj_vi} trước tiến độ.",
                    {v0: "SAI — Nguyên mẫu/hiện tại không khớp 'Yesterday'.", f"will {v0}": "SAI — Tương lai đơn sai mốc.", f"is {ving}": "SAI — Tiếp diễn hiện tại sai mốc."},
                ),
                (
                    f"By the time the CEO arrives next Friday, {subj} ______ {obj}.",
                    [v3, f"has {v3}", f"will have {v3}", f"was {ving}"],
                    f"will have {v3}",
                    "By the time + Hiện tại đơn, S + will have + V3 (Tương lai hoàn thành)",
                    "Mệnh đề 'By the time + V(hiện tại)' chỉ mốc tương lai -> mệnh đề chính chia Tương lai hoàn thành 'will have + V3'.",
                    f"Trước khi Tổng giám đốc tới vào thứ Sáu tới, {subj} sẽ đã hoàn thành {obj_vi}.",
                    {v3: "SAI — Quá khứ đơn sai mốc tương lai.", f"has {v3}": "SAI — Hiện tại hoàn thành không đi với 'next Friday'.", f"was {ving}": "SAI — Quá khứ tiếp diễn."},
                ),
                (
                    f"All copies of {obj} must ______ by {subj} before Friday at five.",
                    [v0, f"be {v3}", f"have {v3}", ving],
                    f"be {v3}",
                    "Modal (must/should/will) + be + V3/ed (Bị động)",
                    f"Chủ ngữ là vật ('All copies of {obj}') lại có 'by {subj}' nên sau động từ khuyết thiếu 'must' cần Bị động 'be {v3}'.",
                    f"Mọi bản sao của {obj_vi} phải được xử lý bởi {subj} trước 5 giờ thứ Sáu.",
                    {v0: "SAI — Chủ động sai với chủ ngữ vật.", f"have {v3}": "SAI — Thiếu bị động.", ving: "SAI — Không dùng V-ing sau 'must'."},
                ),
                (
                    f"Since January, {subj} ______ {obj} on a weekly basis.",
                    [f"has {v3}", v3, f"had {v3}", f"will {v0}"],
                    f"has {v3}",
                    "Since + mốc thời gian -> Hiện tại hoàn thành (has/have + V3)",
                    "Dấu hiệu 'Since January' kéo dài từ quá khứ tới hiện tại -> dùng Hiện tại hoàn thành.",
                    f"Kể từ tháng Giêng, {subj} đã thực hiện {obj_vi} đều đặn hằng tuần.",
                    {v3: "SAI — Quá khứ đơn không đi với 'Since' kéo dài tới nay.", f"had {v3}": "SAI — Quá khứ hoàn thành thiếu mốc quá khứ thứ hai.", f"will {v0}": "SAI — Tương lai đơn."},
                ),
            ]
            for p_txt, opts, corr, form, exp, tr, dnotes in pats:
                if p_txt in seen:
                    continue
                seen.add(p_txt)
                items.append(_make_q(idx, topic, p_txt, opts, corr, form, exp, tr, dnotes))
                idx += 1
                if len(items) >= target:
                    return items
    return items


def _gen_topic_3(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[2]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    nouns_sing = [
        "A complete list", "A detailed summary", "The annual schedule", "A series",
        "Every batch", "Each carton", "The latest catalog", "A new directory",
        "The quarterly report", "The updated roster", "The revised inventory", "An official index",
    ]
    nouns_plur = [
        "certified suppliers", "regional warehouses", "conference venues", "shipping carriers",
        "safety guidelines", "marketing brochures", "airport shuttles", "rental contracts",
        "ergonomic chairs", "digital tablets", "retail partners", "warranty claims",
    ]
    singular_leads = [
        "the branch director", "the senior accountant", "the regional coordinator",
        "our legal advisor", "the facility manager", "the marketing lead",
        "the safety inspector", "the project supervisor",
    ]
    for ns in nouns_sing:
        for np_ in nouns_plur:
            p1 = f"{ns} of {np_} ______ currently posted on our intranet portal."
            if p1 not in seen:
                seen.add(p1)
                items.append(_make_q(
                    idx, topic, p1, ["is", "are", "were", "have been"], "is",
                    "Danh từ chính trước 'of' (số ít) + ... + Động từ số ít",
                    f"Chủ ngữ thực là '{ns}' (số ít) trước giới từ 'of', thêm trạng từ 'currently' (hiện tại) -> chọn 'is'.",
                    f"{ns} gồm {np_} hiện được đăng trên cổng thông tin nội bộ.",
                    {"are": "SAI — Bẫy chia theo danh từ số nhiều sau 'of'.", "were": "SAI — Quá khứ số nhiều.", "have been": "SAI — Số nhiều."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    for lead in singular_leads:
        for np_ in nouns_plur:
            p2 = f"Neither {lead} nor the {np_} ______ notified about the revised deadline."
            if p2 not in seen:
                seen.add(p2)
                items.append(_make_q(
                    idx, topic, p2, ["was", "were", "is", "has been"], "were",
                    "Neither S1 nor S2 + Động từ chia theo S2 gần nhất",
                    f"Chủ ngữ S2 gần động từ nhất là '{np_}' (số nhiều) -> chọn 'were'.",
                    f"Cả {lead} lẫn {np_} đều không được báo về hạn chót sửa đổi.",
                    {"was": "SAI — Chia số ít theo S1.", "is": "SAI — Số ít.", "has been": "SAI — Số ít."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    return items


def _gen_topic_4(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[3]
    people = ["The regional director", "Any employee", "The technical writer", "Each sales associate", "The clinic receptionist", "Every warehouse supervisor", "The senior accountant", "Our event coordinator", "The visiting curator", "The lead engineer"]
    places = ["conference center", "logistics warehouse", "downtown bistro", "botanical glasshouse", "retail flagship store", "research laboratory", "port terminal", "hotel ballroom", "public library", "transit depot", "training auditorium"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for peo in people:
        for pla in places:
            p1 = f"{peo} ______ manages the {pla} will host Friday's orientation."
            if p1 not in seen:
                seen.add(p1)
                items.append(_make_q(
                    idx, topic, p1, ["who", "whom", "whose", "which"], "who",
                    "Người + who + Verb (Đại từ quan hệ chủ ngữ chỉ người)",
                    f"Danh từ chỉ người '{peo}' đứng trước, ngay sau chỗ trống là động từ 'manages' -> chọn 'who'.",
                    f"{peo} người quản lý {pla} sẽ chủ trì buổi định hướng thứ Sáu.",
                    {"whom": "SAI — 'whom' làm tân ngữ, không đứng trước động từ 'manages'.", "whose": "SAI — 'whose' phải đi với danh từ.", "which": "SAI — 'which' dùng cho vật."},
                ))
                idx += 1
            p2 = f"The newly built {pla}, ______ opened last spring, serves over 500 clients daily."
            if p2 not in seen:
                seen.add(p2)
                items.append(_make_q(
                    idx, topic, p2, ["which", "that", "what", "where"], "which",
                    "Dấu phẩy (,) + which + V (CẤM dùng 'that' sau dấu phẩy!)",
                    f"Mệnh đề quan hệ không xác định có dấu phẩy cho vật '{pla}', lại thiếu chủ ngữ trước động từ 'opened' -> bắt buộc dùng 'which'.",
                    f"{pla} mới xây, nơi khai trương mùa xuân trước, phục vụ hơn 500 khách mỗi ngày.",
                    {"that": "SAI — Tuyệt đối không dùng 'that' sau dấu phẩy.", "what": "SAI — 'what' không đứng sau danh từ.", "where": "SAI — Thiếu chủ ngữ sau chỗ trống nên không dùng 'where'."},
                ))
                idx += 1
            p3 = f"{peo} ______ office overlooks the {pla} approved the new schedule."
            if p3 not in seen:
                seen.add(p3)
                items.append(_make_q(
                    idx, topic, p3, ["whose", "who", "whom", "which"], "whose",
                    "Người + whose + Danh từ (chỉ sở hữu)",
                    "Sau chỗ trống là danh từ 'office' thuộc sở hữu của người đứng trước -> dùng 'whose'.",
                    f"{peo} có văn phòng nhìn ra {pla} đã duyệt lịch trình mới.",
                    {"who": "SAI — Thiếu quan hệ sở hữu.", "whom": "SAI — Tân ngữ.", "which": "SAI — Không chỉ sở hữu người."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    return items


def _gen_topic_5(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[4]
    nouns_passive = [("receipts", "itemized", "itemize", "itemizing", "item"), ("documents", "attached", "attach", "attaching", "attachment"), ("budgets", "revised", "revise", "revising", "revision"), ("contracts", "signed", "sign", "signing", "signature"), ("labels", "printed", "print", "printing", "printer"), ("machines", "imported", "import", "importing", "importation"), ("guidelines", "updated", "update", "updating", "upkeep"), ("parcels", "damaged", "damage", "damaging", "damages"), ("rooms", "reserved", "reserve", "reserving", "reservation"), ("proposals", "approved", "approve", "approving", "approval"), ("records", "encrypted", "encrypt", "encrypting", "encryption"), ("invoices", "overdue", "submit", "submitted", "submitting")]
    feelings = [
        ("satisfied", "satisfying", "satisfy", "satisfaction", "warranty policy"),
        ("interested", "interesting", "interest", "interests", "solar expansion"),
        ("pleased", "pleasing", "please", "pleasure", "new office layout"),
        ("concerned", "concerning", "concern", "concerns", "shipping delay"),
        ("impressed", "impressive", "impress", "impression", "sales forecast"),
        ("thrilled", "thrilling", "thrill", "thrills", "loyalty discount"),
        ("confused", "confusing", "confuse", "confusion", "upload guide"),
        ("delighted", "delighting", "delight", "delights", "hotel service"),
    ]
    contexts = ["at the accounting desk", "in the regional warehouse", "during the quarterly review", "on the intranet portal", "before Friday's deadline", "at the main terminal", "for the client workshop", "in our Austin branch", "under the warranty plan", "near the front entrance"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for noun, ved, v0, ving, nform in nouns_passive:
        for ctx in contexts:
            if noun == "invoices":
                ved, v0, ving, nform = "submitted", "submit", "submitting", "submission"
            p1 = f"Please review all ______ {noun} {ctx} before locking the cabinet."
            if p1 not in seen:
                seen.add(p1)
                items.append(_make_q(
                    idx, topic, p1, [ved, v0, ving, nform], ved,
                    "V-ed + Danh từ (Tính từ phân từ mang nghĩa bị động: đã được...)",
                    f"Danh từ '{noun}' không tự thực hiện hành động mà đã được xử lý sẵn -> dùng quá khứ phân từ '{ved}'.",
                    f"Vui lòng xem lại toàn bộ {noun} đã được xử lý {ctx} trước khi khóa tủ.",
                    {v0: "SAI — Động từ nguyên mẫu.", ving: "SAI — V-ing mang nghĩa chủ động.", nform: "SAI — Danh từ."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    for ped, ping, v0, nform, topic_n in feelings:
        for ctx in contexts:
            for who in ["Customers", "Employees", "Shareholders", "Visitors", "Consultants", "Suppliers"]:
                p2 = f"{who} ______ with the {topic_n} {ctx} signed the feedback form."
                if p2 not in seen:
                    seen.add(p2)
                    items.append(_make_q(
                        idx, topic, p2, [ped, ping, v0, nform], ped,
                        "N (chỉ người) + V-ed (miêu tả cảm xúc của người)",
                        f"Miêu tả trạng thái cảm xúc của '{who}' (rút gọn mệnh đề 'who were {ped}') -> dùng phân từ '-ed'.",
                        f"{who} cảm thấy hài lòng/quan tâm về kết quả {ctx} đã ký phiếu phản hồi.",
                        {ping: "SAI — '-ing' mô tả bản chất sự việc, không mô tả cảm nhận của người.", v0: "SAI — Nguyên mẫu.", nform: "SAI — Danh từ."},
                    ))
                    idx += 1
                if len(items) >= target:
                    return items
    return items


def _gen_topic_6(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[5]
    np_challenges = ["the sudden power outage", "heavy highway traffic", "tight quarterly deadlines", "strict budget constraints", "minor mechanical checks", "rainy weekend weather", "high seasonal demand", "temporary stock shortages", "downtown street construction", "overnight server updates", "unexpected flight delays", "rising fuel expenses"]
    outcomes = ["our team met every target", "the conference started on time", "production resumed within minutes", "client satisfaction remained high", "retail sales grew by 12%", "orders arrived ahead of schedule", "staff collaborated smoothly", "the opening drew large crowds", "warranty claims stayed low", "the shuttle ran every 20 minutes"]
    clauses_contrast = ["the CEO had a busy schedule", "air freight cost more", "the room was recently renovated", "tickets sold out quickly", "two speakers arrived late", "our primary vendor needed five days", "the software update was optional", "parking spaces were limited", "the weather turned cold", "new hires worked remotely"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for np_c in np_challenges:
        for out in outcomes:
            p1 = f"______ {np_c}, {out}."
            if p1 not in seen:
                seen.add(p1)
                items.append(_make_q(
                    idx, topic, p1, ["Despite", "Although", "Even though", "Whereas"], "Despite",
                    "Despite / In spite of + Cụm Danh từ (Không có động từ chia thì)",
                    f"'{np_c}' là Cụm danh từ (không có S+V), nên dùng giới từ 'Despite'.",
                    f"Mặc dù gặp phải {np_c}, {out}.",
                    {"Although": "SAI — Liên từ, sau phải có mệnh đề S+V.", "Even though": "SAI — Liên từ (+ S+V).", "Whereas": "SAI — Liên từ tương phản (+ S+V)."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    for cl in clauses_contrast:
        for out in outcomes:
            p2 = f"______ {cl}, {out}."
            if p2 not in seen:
                seen.add(p2)
                items.append(_make_q(
                    idx, topic, p2, ["Even though", "Despite", "In spite of", "Due to"], "Even though",
                    "Even though / Although + Mệnh đề (S + V)",
                    f"'{cl}' là một Mệnh đề hoàn chỉnh có đủ Chủ ngữ + Động từ -> phải dùng liên từ 'Even though'.",
                    f"Mặc dù {cl}, {out}.",
                    {"Despite": "SAI — Giới từ (+ Noun).", "In spite of": "SAI — Giới từ (+ Noun).", "Due to": "SAI — Giới từ chỉ nguyên nhân."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    return items


def _gen_topic_7(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[6]
    authorities = ["The HR committee", "Management", "The safety board", "Our legal counsel", "The regional director", "The finance panel", "The IT lead", "The facility manager"]
    subjects_subj = ["every new intern", "each delivery driver", "the branch accountant", "every lab visitor", "the project coordinator", "any returning traveler", "the warehouse clerk"]
    verbs_subj = [
        ("attend", "attends", "attended", "attending", "the orientation workshop"),
        ("submit", "submits", "submitted", "submitting", "all expense claims"),
        ("verify", "verifies", "verified", "verifying", "the shipping invoice"),
        ("wear", "wears", "wore", "wearing", "a temporary badge"),
        ("review", "reviews", "reviewed", "reviewing", "the updated policy"),
        ("report", "reports", "reported", "reporting", "any equipment fault"),
    ]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for auth in authorities:
        for sb in subjects_subj:
            for v0, vs, ved, ving, obj_s in verbs_subj:
                p1 = f"{auth} strongly recommends that {sb} ______ {obj_s} on time."
                if p1 not in seen:
                    seen.add(p1)
                    items.append(_make_q(
                        idx, topic, p1, [v0, vs, ved, ving], v0,
                        "recommend / suggest / require + that + S + V0 (Thức giả định)",
                        f"Động từ 'recommends' kích hoạt Thức giả định -> động từ sau 'that' luôn nguyên mẫu '{v0}', bất kể chủ ngữ '{sb}' là số ít!",
                        f"{auth} khuyến nghị {sb} thực hiện {obj_s} đúng hạn.",
                        {vs: "SAI — Bẫy chia thì hiện tại số ít.", ved: "SAI — Sai dạng quá khứ.", ving: "SAI — Thiếu động từ chính."},
                    ))
                    idx += 1
                if len(items) >= target:
                    return items
    return items


def _gen_topic_8(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[7]
    items_n = ["charger", "keyboard", "laptop", "projector", "microphone", "crate", "printer", "badge", "brochure", "monitor", "receipt", "scanner", "briefcase", "suitcase", "tablet"]
    actions_p = ["was defective", "was out of toner", "had static noise", "was missing a label", "arrived late", "needed firmware updates", "remained locked", "was misplaced", "stopped working", "had water damage", "was outdated", "broke yesterday", "failed inspection", "was unlabeled"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for it in items_n:
        for ac in actions_p:
            p1 = f"One office {it} {ac}, so the coordinator requested ______ one right away."
            if p1 not in seen:
                seen.add(p1)
                items.append(_make_q(
                    idx, topic, p1, ["another", "other", "others", "the others"], "another",
                    "another + danh từ/đại từ đếm được số ít ('one')",
                    f"Sau chỗ trống là đại từ số ít 'one' thay cho '{it}' -> chọn 'another'.",
                    f"Một chiếc {it} {ac}, nên điều phối viên yêu cầu một chiếc khác ngay.",
                    {"other": "SAI — 'other' đi với danh từ số nhiều/không đếm được.", "others": "SAI — Đứng một mình.", "the others": "SAI — Đứng một mình."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    return items


def _gen_topic_9(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[8]
    adjs = [("faster", "nhanh hơn"), ("clearer", "rõ ràng hơn"), ("cheaper", "rẻ hơn"), ("quicker", "nhanh gọn hơn"), ("brighter", "sáng sủa hơn"), ("quieter", "yên tĩnh hơn"), ("simpler", "đơn giản hơn"), ("safer", "an toàn hơn"), ("lighter", "nhẹ hơn"), ("stronger", "mạnh mẽ hơn"), ("wider", "rộng hơn"), ("longer", "lâu hơn")]
    nouns_sys = ["CloudFlow CRM", "the updated scanner", "the solar generator", "our mobile app", "the electric shuttle", "Analytics Pro 4.2", "ground freight", "the new keyboard", "digital invoicing", "the glasshouse vent", "online registration", "automated sorting", "the LED lighting", "the downtown café", "wireless sync", "our new website", "the hybrid policy", "the automated drop box"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for adj_er, adj_vi in adjs:
        for sys_n in nouns_sys:
            p1 = f"Staff reported that {sys_n} operates ______ {adj_er} than the previous version."
            if p1 not in seen:
                seen.add(p1)
                items.append(_make_q(
                    idx, topic, p1, ["much", "very", "too", "so"], "much",
                    "much / far / even + So sánh hơn + than (CẤM 'very/too/so')",
                    f"Trước dạng so sánh hơn '{adj_er}' bắt buộc dùng từ nhấn mạnh so sánh như 'much/far/even', không dùng 'very/too/so'.",
                    f"Nhân viên báo cáo {sys_n} hoạt động {adj_vi} nhiều so với phiên bản trước.",
                    {"very": "SAI — Không dùng 'very' trước so sánh hơn.", "too": "SAI — Không dùng 'too' trước so sánh hơn.", "so": "SAI — Không nhấn mạnh so sánh hơn bằng 'so'."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    return items


def _gen_topic_10(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[9]
    gerund_verbs = [("avoided", "tránh"), ("considered", "cân nhắc"), ("postponed", "hoãn"), ("recommended", "khuyên"), ("finished", "hoàn thành"), ("delayed", "trì hoãn"), ("discussed", "thảo luận"), ("enjoyed", "thích thú")]
    actions_v = [
        ("sharing", "share", "to share", "shared", "chia sẻ", "quarterly pricing figures"),
        ("updating", "update", "to update", "updated", "cập nhật", "the client database"),
        ("signing", "sign", "to sign", "signed", "ký kết", "the service agreement"),
        ("sending", "send", "to send", "sent", "gửi đi", "promotional brochures"),
        ("ordering", "order", "to order", "ordered", "đặt mua", "replacement toner"),
        ("relocating", "relocate", "to relocate", "relocated", "di dời", "the regional warehouse"),
        ("launching", "launch", "to launch", "launched", "ra mắt", "the summer campaign"),
        ("reviewing", "review", "to review", "reviewed", "rà soát", "annual tax records"),
    ]
    subjects_g = ["The marketing director", "Our legal counsel", "The warehouse team", "Ms. Ortiz"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for gv, gv_vi in gerund_verbs:
        for ving, v0, tov, ved, act_vi, obj_g in actions_v:
            for sb in subjects_g:
                p1 = f"{sb} {gv} ______ {obj_g} until Friday afternoon."
                if p1 not in seen:
                    seen.add(p1)
                    items.append(_make_q(
                        idx, topic, p1, [ving, v0, tov, ved], ving,
                        f"{gv} + V-ing (Động từ bắt buộc theo sau là Danh động từ)",
                        f"Động từ '{gv}' luôn đi trực tiếp với V-ing -> chọn '{ving}' ({act_vi}).",
                        f"{sb} đã {gv_vi} việc {act_vi} {obj_g} cho tới chiều thứ Sáu.",
                        {v0: "SAI — Không dùng V0.", tov: "SAI — Không dùng to-V sau động từ này.", ved: "SAI — Sai dạng phân từ."},
                    ))
                    idx += 1
                if len(items) >= target:
                    return items
    return items


def _gen_topic_11(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[10]
    pairs_a = ["the warehouse supervisor", "the marketing lead", "the senior accountant", "our Seattle coordinator", "the visiting curator", "the IT specialist", "the branch manager", "our legal advisor", "the facility director", "the sales representative", "the head chef", "the safety inspector"]
    pairs_b = ["the regional interns", "two overseas suppliers", "the delivery drivers", "all frontline cashiers", "the carpentry crew", "several travel consultants", "the retail partners", "newly hired analysts", "the guest speakers", "our finance officers", "the clinic receptionists", "the security guards", "the event volunteers", "the support agents", "the museum guides", "the transit planners", "the lab technicians", "the HR assistants"]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for a in pairs_a:
        for b in pairs_b:
            p1 = f"Both {a} ______ {b} attended this morning's safety briefing."
            if p1 not in seen:
                seen.add(p1)
                items.append(_make_q(
                    idx, topic, p1, ["and", "or", "nor", "but"], "and",
                    "Both A and B (Cặp liên từ tương quan)",
                    "Đi với 'Both' ở đầu câu luôn phải là liên từ 'and'.",
                    f"Cả {a} lẫn {b} đều đã tham dự buổi họp giao ban sáng nay.",
                    {"or": "SAI — 'or' đi với 'either'.", "nor": "SAI — 'nor' đi với 'neither'.", "but": "SAI — 'but (also)' đi với 'not only'."},
                ))
                idx += 1
            if len(items) >= target:
                return items
    return items


def _gen_topic_12(target: int = 205) -> list[dict[str, Any]]:
    topic = CANONICAL_TOPICS[11]
    collocations = [
        ("The bridge project finished on schedule and within ______.", ["budget", "budgeting", "budgetary", "budgets"], "budget", "on schedule and within budget", "Hoàn thành đúng tiến độ và trong phạm vi ngân sách."),
        ("All external vendors must comply ______ strict safety rules.", ["with", "to", "for", "at"], "with", "comply with + N (tuân thủ quy định)", "Mọi nhà cung cấp ngoài phải tuân thủ quy định an toàn nghiêm ngặt."),
        ("Full-time staff are eligible ______ paid relocation benefits.", ["for", "with", "at", "by"], "for", "be eligible for + N (đủ điều kiện hưởng)", "Nhân viên toàn thời gian đủ điều kiện hưởng trợ cấp chuyển chỗ."),
        ("New traffic regulations will take ______ starting January first.", ["effect", "affect", "effort", "efficient"], "effect", "take effect (có hiệu lực)", "Quy định giao thông mới bắt đầu có hiệu lực từ ngày 1/1."),
        ("Customers must obtain a badge prior ______ entering the lab.", ["to", "for", "with", "from"], "to", "prior to + N/V-ing (= before)", "Khách phải nhận thẻ trước khi bước vào phòng thí nghiệm."),
        ("Please notify the landlord 30 days in ______ before moving.", ["advance", "advice", "adverse", "advent"], "advance", "in advance (trước thời hạn)", "Vui lòng thông báo trước cho chủ nhà 30 ngày trước khi dọn đi."),
        ("Loyalty card members receive a display stand free of ______.", ["charge", "change", "costly", "cash"], "charge", "free of charge (miễn phí)", "Thành viên thẻ tích điểm được tặng kệ trưng bày miễn phí."),
        ("The midnight-black model is temporarily out of ______.", ["stock", "store", "stack", "supply"], "stock", "out of stock (tạm hết hàng trong kho)", "Mẫu đen tuyền hiện tạm hết hàng trong kho."),
        ("Do not rely solely ______ one overseas supplier for urgent mugs.", ["on", "at", "in", "by"], "on", "rely on + N (dựa vào, phụ thuộc vào)", "Đừng phụ thuộc hoàn toàn vào một nhà cung cấp nước ngoài."),
        ("New patients should fill ______ the health form on the tablet.", ["out", "on", "at", "by"], "out", "fill out + form (điền đầy đủ biểu mẫu)", "Bệnh nhân mới nên điền mẫu đơn sức khỏe trên máy tính bảng."),
        ("Mr. Tanaka is responsible ______ updating the client database.", ["for", "with", "to", "on"], "for", "be responsible for + N/V-ing (chịu trách nhiệm)", "Ông Tanaka chịu trách nhiệm cập nhật cơ sở dữ liệu khách hàng."),
        ("The training kit consists ______ three printed workbooks.", ["of", "with", "for", "in"], "of", "consist of + N (bao gồm)", "Bộ tài liệu đào tạo gồm ba quyển bài tập in."),
    ]
    prefixes = [
        "According to management, ", "As noted in Monday's memo, ", "Under revised guidelines, ",
        "Effective immediately, ", "Please remember that ", "Our coordinator confirmed that ",
        "In accordance with HR policy, ", "To avoid delays, ", "Starting next quarter, ",
        "During peak season, ", "As stated in the handbook, ", "Per the service agreement, ",
        "Following yesterday's audit, ", "In our Seattle branch, ", "For corporate clients, ",
        "During the annual expo, ", "Regarding your recent order, ", "Across all regional hubs, ",
    ]
    items: list[dict[str, Any]] = []
    seen = set()
    idx = 1
    for pref in prefixes:
        for base_q, opts, corr, form, tr in collocations:
            lower_q = base_q[0].lower() + base_q[1:]
            p_txt = f"{pref}{lower_q}"
            if p_txt in seen:
                continue
            seen.add(p_txt)
            items.append(_make_q(
                idx, topic, p_txt, opts, corr, form,
                f"Cụm từ cố định chuẩn TOEIC: '{form}'.",
                tr,
                {},
            ))
            idx += 1
            if len(items) >= target:
                return items
    return items


def generate_all_2400_grammar_questions() -> list[dict[str, Any]]:
    generators = [
        _gen_topic_1,
        _gen_topic_2,
        _gen_topic_3,
        _gen_topic_4,
        _gen_topic_5,
        _gen_topic_6,
        _gen_topic_7,
        _gen_topic_8,
        _gen_topic_9,
        _gen_topic_10,
        _gen_topic_11,
        _gen_topic_12,
    ]
    all_q: list[dict[str, Any]] = []
    q_num = 1
    for gen in generators:
        batch = gen(target=205)
        for item in batch:
            item["question_number"] = q_num
            all_q.append(item)
            q_num += 1
    return all_q
