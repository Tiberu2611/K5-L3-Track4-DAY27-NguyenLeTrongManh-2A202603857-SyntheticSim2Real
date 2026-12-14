"""CP3 · Khử mẫu gần trùng, chống rò rỉ tập kiểm định và tính cỡ mẫu hiệu dụng (ESS)."""
from __future__ import annotations

import numpy as np


def cosine_sim_matrix(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Tính ma trận độ tương đồng cosine kích thước (N, M) giữa A (N, D) và B (M, D).

    An toàn với vector không (chia cho max(||v||_2, 1e-12)).
    Ví dụ: A = [[1, 0]], B = [[1, 1], [0, 2]] -> [[0.707107, 0.0]].
    """
    def normalize_rows(X):
        X = np.asarray(X, dtype=float)
        norms = np.linalg.norm(X, axis=1, keepdims=True)
        return X / np.maximum(norms, 1e-12)

    return normalize_rows(A) @ normalize_rows(B).T


def dedup_and_decontaminate(
    embs: np.ndarray,
    candidate_mask: np.ndarray,
    val_embs: np.ndarray,
    dup_thresh: float = 0.95,
    leak_thresh: float = 0.95,
) -> tuple[np.ndarray, dict]:
    """Khử rò rỉ sang tập kiểm định thật (decontamination) và khử trùng lặp nội bộ (near-dedup).

    Quy tắc theo thứ tự trên các mẫu có `candidate_mask[i] == True`:
        1. Chống rò rỉ: nếu độ tương đồng cosine lớn nhất giữa mẫu i và `val_embs` >= `leak_thresh`
           (khi `len(val_embs) > 0`), loại mẫu i và tăng `dropped_val_leak`.
        2. Khử trùng lặp tham lam theo thứ tự chỉ số tăng dần: duyệt các ứng viên còn lại,
           giữ mẫu i nếu chưa có mẫu nào đã giữ trước đó có cosine similarity với i >= `dup_thresh`;
           ngược lại loại mẫu i và tăng `dropped_duplicate`.

    Trả về `(final_keep_mask, stats)` với `stats` gồm:
        `candidates_in`, `dropped_val_leak`, `dropped_duplicate`, `kept_final`.
    """
    candidates = np.flatnonzero(candidate_mask)
    n_candidates = len(candidates)
    if len(val_embs) > 0:
        sim_to_val = cosine_sim_matrix(embs[candidates], val_embs)
        leaked = np.any(sim_to_val >= leak_thresh, axis=1)
        candidates = candidates[~leaked]

    # Duyệt theo chỉ số gốc. Chỉ mẫu đã giữ mới có thể loại mẫu sau.
    remaining = embs[candidates]
    similarity = cosine_sim_matrix(remaining, remaining)
    kept = np.zeros(len(candidates), dtype=bool)
    for i in range(len(candidates)):
        if not np.any(similarity[i, kept] >= dup_thresh):
            kept[i] = True

    final_keep_mask = np.zeros(len(embs), dtype=bool)
    final_keep_mask[candidates] = kept
    n_kept = int(np.count_nonzero(kept))
    return final_keep_mask, {
        "candidates_in": n_candidates,
        "dropped_val_leak": n_candidates - len(candidates),
        "dropped_duplicate": len(candidates) - n_kept,
        "kept_final": n_kept,
    }


def effective_sample_size(weights: np.ndarray) -> float:
    """Tính cỡ mẫu hiệu dụng Kish: ESS = (sum w_i)^2 / sum(w_i^2) cho trọng số không âm.

    Ví dụ (Slide 95): 980 mẫu trọng số 1 và 20 mẫu hiếm lặp lại ×10 (trọng số 10):
    tổng số lượt mẫu = 1180, nhưng sum(w^2) = 980 + 2000 = 2980 -> ESS = 1180^2 / 2980 ≈ 467.25.
    Trả về 0.0 nếu mảng rỗng hoặc tổng trọng số <= 0.
    """
    weights = np.asarray(weights, dtype=float)
    total = weights.sum()
    if total <= 0:
        return 0.0
    return float(total ** 2 / np.sum(weights ** 2))


def select_informative_budget(
    labels: np.ndarray,
    v1_probs: np.ndarray,
    keep_mask: np.ndarray,
    budget_k: int = 120,
    min_class_ratio: float = 0.40,
) -> np.ndarray:
    """Chọn tối đa `budget_k` mẫu hữu ích nhất (bất định cao nhất) từ các mẫu đã qua lọc `keep_mask`,
    đồng thời bảo đảm cân bằng lớp (Active / Hard-Example Curation dưới ngân sách cố định).

    Độ bất định của mẫu i dưới model hiện tại `v1`: `u_i = 1.0 - |2 * p_i - 1.0|` (cao nhất bằng 1.0 khi p = 0.5).
    Quy tắc chọn tất định:
        1. Chỉ xét các chỉ số `i` có `keep_mask[i] == True`. Nếu tổng số ứng viên <= `budget_k`, giữ toàn bộ.
        2. Tách ứng viên thành 2 nhóm `pos` (`label == 1`) và `neg` (`label == 0`), mỗi nhóm sắp xếp theo
           `u_i` GIẢM DẦN (hoà thì chỉ số `i` nhỏ hơn đứng trước).
        3. Định mức tối thiểu mỗi lớp: `q = int(math.floor(budget_k * min_class_ratio))`.
           Lấy trước tối đa `q` mẫu đầu từ `pos` và tối đa `q` mẫu đầu từ `neg`.
        4. Phần ngân sách còn dư (`budget_k - len(chosen)`) lấy tiếp từ các ứng viên chưa chọn của cả hai lớp
           theo `u_i` GIẢM DẦN (hoà thì chỉ số `i` nhỏ hơn đứng trước).
        5. Trả về mảng bool `selected_mask` dài bằng `len(labels)`.
    """
    selected = np.zeros(len(labels), dtype=bool)
    candidates = np.flatnonzero(keep_mask)
    if budget_k <= 0:
        return selected
    if len(candidates) <= budget_k:
        selected[candidates] = True
        return selected

    # flatnonzero trả chỉ số tăng dần, nên sắp xếp ổn định giữ đúng thứ tự khi hoà.
    uncertainty = 1.0 - np.abs(2.0 * v1_probs[candidates] - 1.0)
    ranked = candidates[np.argsort(-uncertainty, kind="stable")]
    quota = int(np.clip(np.floor(budget_k * min_class_ratio), 0, budget_k // 2))
    for label in (0, 1):
        by_class = ranked[labels[ranked] == label]
        selected[by_class[:quota]] = True

    slots = budget_k - np.count_nonzero(selected)
    remaining = ranked[~selected[ranked]]
    selected[remaining[:slots]] = True
    return selected
