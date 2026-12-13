---
description: "左右移動平台功能的任務清單"
---

# Tasks: 左右移動平台

**Input**: Design documents from `/specs/001-moving-platforms/`

**Prerequisites**: plan.md（必要）、spec.md（必要）、research.md、data-model.md、quickstart.md

**Tests**: 本專案憲章禁止撰寫自動化測試，以下驗收均以直接執行遊戲進行真人操作。

**Organization**: 任務依使用者故事分階段，支援獨立實作與驗收。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 可平行執行，對應不同檔案且不依賴尚未完成的任務。
- **[Story]**: 使用者故事編號，例如 US1、US2、US3。
- 描述包含明確檔案路徑。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 確認既有單檔遊戲可用並掌握本功能的實作位置。

- [ ] T001 確認現有 Pygame 專案入口與功能相關符號位於 [class10/prj0ai.py](../../../class10/prj0ai.py)，包括藍色精靈來源、視窗尺寸、`Platform`、`Spring`、`update_camera()`、`reset_game()` 與主迴圈；確認沿用既有資源、不新增檔案或套件。

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 建立平台與彈簧的最小資料關係，供所有使用者故事共用。

**CRITICAL**: 此階段完成前不得開始使用者故事實作。

- [ ] T002 在 [class10/prj0ai.py](../../../class10/prj0ai.py) 的 `Platform` 類別新增 `is_moving` 與 `speed` 欄位，對應 [data-model.md](./data-model.md) 的 `Platform.is_moving` 與 `Platform.speed`；預設保持靜止。
- [ ] T003 在 [class10/prj0ai.py](../../../class10/prj0ai.py) 的 `Spring` 類別新增 `platform` 與 `offset_x` 關係欄位，對應 [data-model.md](./data-model.md) 的 `Spring.platform` 與 `Spring.offset_x`，並讓建構時接收所屬平台。
- [ ] T004 在 [class10/prj0ai.py](../../../class10/prj0ai.py) 新增平台水平更新方法；限制平台矩形左右端不得超出 400 像素視窗邊界並反轉速度，對應 [data-model.md](./data-model.md) 的 `Platform.update()` 與限制規則。
- [ ] T005 在 [class10/prj0ai.py](../../../class10/prj0ai.py) 新增彈簧平台跟隨方法，使彈簧的水平座標由所屬平台與相對水平偏移計算，對應 [data-model.md](./data-model.md) 的 `Spring.follow_platform()`；保留既有垂直相機移動。

**Checkpoint**: 平台與彈簧資料／方法準備完成，可開始各使用者故事實作。

---

## Phase 3: User Story 1 - 遇見左右移動的平台 (Priority: P1)

**Goal**: 分數超過 50 後讓新的一般平台有機會左右移動並於邊界折返；低分與特殊平台維持靜止。

**Independent Test**: 執行遊戲至分數 50 以下及超過 50，觀察新生成一般平台是否依規則靜止或以 25% 概率移動，以及平台是否每影格移動約 2 像素並在左右邊界反向。

- [ ] T006 [US1] 修改 [class10/prj0ai.py](../../../class10/prj0ai.py) 的 `update_camera()` 一般平台建立分支：分數嚴格大於 50 時每個新一般平台獨立套用 25% 機率，對應 [data-model.md](./data-model.md) 的 `game_score.score`。
- [ ] T007 [US1] 在 [class10/prj0ai.py](../../../class10/prj0ai.py) 的一般平台建立分支設定移動平台速度為正 2 或負 2，並將紅色特殊平台建立分支設為靜止，對應 [data-model.md](./data-model.md) 的 `Platform.is_moving`、`Platform.speed` 與紅色特殊平台限制。
- [ ] T008 [US1] 修改 [class10/prj0ai.py](../../../class10/prj0ai.py) 的初始平台與 `reset_game()` 建立分支，明確將 `is_moving` 設為假，對應 [data-model.md](./data-model.md) 的初始／重置平台限制。
- [ ] T009 [US1] 修改 [class10/prj0ai.py](../../../class10/prj0ai.py) 主迴圈，於 `update_camera()` 呼叫後、主角重力與碰撞檢查前依序呼叫所有平台的 `update()`；各平台折返時夾回邊界並反轉方向。
- [ ] T010 [US1] 執行快速驗收場景 1 至 3；確認分數不高於 50 不產生移動平台、超過 50 的新一般平台約有 25% 移動、每影格水平位移約 2 像素且不超出視窗左右邊界。

**Checkpoint**: User Story 1 可獨立完整驗收，分數門檻、生成機率與平台折返行為均生效。

---

## Phase 4: User Story 2 - 使用隨平台移動的彈簧 (Priority: P2)

**Goal**: 新生成的彈簧保存所屬平台並在平台水平移動或折返時同步座標。

**Independent Test**: 尋找放置於藍色移動平台上的彈簧，觀察平台往返時彈簧不偏離，並由主角觸發彈簧確認碰撞仍正常。

- [ ] T011 [P] [US2] 修改 [class10/prj0ai.py](../../../class10/prj0ai.py) 的 `update_camera()` 彈簧建立分支，建立 [data-model.md](./data-model.md) 所定義的 `Spring.platform` 關係與 `Spring.offset_x` 相對偏移，即使平台不是移動平台也傳入所屬平台。
- [ ] T012 [P] [US2] 修改 [class10/prj0ai.py](../../../class10/prj0ai.py) 的 `reset_game()` 彈簧建立分支，建立所屬平台關係並保持既有垂直相機移動方式，對應 [data-model.md](./data-model.md) 的彈簧限制。
- [ ] T013 [US2] 修改 [class10/prj0ai.py](../../../class10/prj0ai.py) 主迴圈，在平台更新後且主角重力與碰撞檢查前呼叫所有彈簧的 `follow_platform()`，確保折返後仍保持相對位置。
- [ ] T014 [US2] 執行快速驗收場景 4；確認彈簧在移動平台往返及折返期間始終位於原相對位置，並可正常觸發主角較高跳躍。

**Checkpoint**: User Story 2 可獨立驗收，彈簧與平台的水平座標及碰撞觸發保持一致。

---

## Phase 5: User Story 3 - 辨識平台種類 (Priority: P3)

**Goal**: 移動平台呈現明顯藍色差異，而初始平台與紅色特殊平台始終保持靜止。

**Independent Test**: 比較藍色移動平台、綠色一般平台及紅色特殊平台；確認藍色精靈或純藍色備援有效、初始與紅色平台不移動。

- [ ] T015 [P] [US3] 修改 [class10/prj0ai.py](../../../class10/prj0ai.py) 的 `Platform.draw()`：移動平台優先使用 `src.png` 中座標 `(0, 36, 116, 30)` 的藍色精靈，尺寸維持平台矩形尺寸；對應 [data-model.md](./data-model.md) 的 `Platform.sprites` 與移動平台繪製規則。
- [ ] T016 [P] [US3] 在 [class10/prj0ai.py](../../../class10/prj0ai.py) 的移動平台繪製分支加入純藍色備援 RGB `(0, 120, 255)`；精靈不可用時整個平台仍可辨識且一般／特殊平台維持既有繪製行為。
- [ ] T017 [US3] 執行快速驗收場景 5；確認藍色精靈可用時顯示指定圖像，精靈不可用時整體為 `(0, 120, 255)`，且初始平台與紅色特殊平台保持靜止。

**Checkpoint**: User Story 3 可獨立驗收，視覺差異、備援畫面與靜止例外均符合規格。

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: 完成全功能整合檢查與最終手動驗收，不新增自動化測試。

- [ ] T018 [P] 總覽 [class10/prj0ai.py](../../../class10/prj0ai.py) 的平台建立與彈簧建立呼叫點，確認沒有遺漏 [data-model.md](./data-model.md) 所列的平台欄位或彈簧平台關聯。
- [ ] T019 執行 [specs/001-moving-platforms/quickstart.md](./quickstart.md) 的全部場景，實際開啟遊戲視窗並用鍵盤操作完成驗收。
- [ ] T020 核對 [specs/001-moving-platforms/spec.md](./spec.md) 的 FR-001 至 FR-006 與本功能的實際畫面／操作行為，確認差異後僅修正本功能所需的最小內容。
- [ ] T021 確認最終差異僅涉及 [class10/prj0ai.py](../../../class10/prj0ai.py) 與 [specs/001-moving-platforms/tasks.md](./tasks.md)，未新增套件、資產目錄或拆分程式碼。

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 無依賴，可立即開始。
- **Foundational (Phase 2)**: 依賴 Setup 完成，並阻擋所有使用者故事。
- **User Stories (Phase 3+)**: 都依賴 Foundational 完成。
  - 有人力時可平行實作。
  - 建議依 P1 → P2 → P3 順序交付。
- **Polish (Final Phase)**: 依賴所有選擇交付的使用者故事完成。

### User Story Dependencies

- **User Story 1 (P1)**: 可在 Foundational 完成後開始，不依賴其他故事。
- **User Story 2 (P2)**: 可在 Foundational 完成後開始，與 US1 共用平台更新但可獨立驗收。
- **User Story 3 (P3)**: 可在 Foundational 完成後開始，與 US1 共用平台屬性但可獨立驗收外觀。

### Within Each User Story

- 基礎欄位與方法完成後再實作各故事建立分支。
- 平台移動需先建立，再加入主迴圈更新順序。
- 彈簧關聯需先建立，再加入平台後的同步更新。
- 繪製方法與備援畫面須在平台屬性存在後實作。
- 每個故事完成後進行該故事獨立的真人遊戲驗收。

---

## Parallel Opportunities

- Phase 2 中，T002 與 T003 可先由不同工作項目平行修改，T004、T005 需依各自欄位存在後再完成。
- Phase 3 中，平台建立與主迴圈更新有彼此依賴，不應標為平行；T010 必須在實作後執行。
- Phase 4 中，T011 與 T012 可平行修改兩個彈簧建立位置；T013 在關聯欄位完成後執行。
- Phase 5 中，T015 與 T016 可在不同繪製分支內平行處理；T017 在繪製完成後執行。
- 不同使用者故事可由多人平行處理，但均需先完成 Phase 2。

---

## Parallel Example: User Story 1

```text
T006 一般平台建立分支加入分數門檻與 25% 機率
T007 移動平台速度與紅色特殊平台靜止設定
T008 初始平台與 reset_game() 平台靜止設定

依序整合主迴圈：T006-T008 完成後執行 T009，再進行 T010 真人驗收。
```

## Parallel Example: User Story 2

```text
T011：update_camera() 彈簧關聯建立
T012：reset_game() 彈簧關聯建立

關聯與 follow_platform() 完成後執行 T013，再進行 T014 真人驗收。
```

## Parallel Example: User Story 3

```text
T015：藍色精靈繪製
T016：純藍色備援繪製

繼續執行 T017：藍色精靈、備援畫面與靜止平台真人驗收。
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. 完成 Phase 1：Setup。
2. 完成 Phase 2：Foundational。
3. 完成 Phase 3：User Story 1。
4. **STOP and VALIDATE**：依 T010 直接執行遊戲並完成門檻、機率、移動與折返驗收。
5. 僅在 MVP 驗收通過後再加入 User Story 2 與 3。

### Incremental Delivery

1. 完成 Setup + Foundational，確保平台與彈簧資料基礎可用。
2. 加入 User Story 1，驗收後交付核心移動平台。
3. 加入 User Story 2，驗收後交付彈簧同步。
4. 加入 User Story 3，驗收後交付視覺差異與靜止例外。
5. 每個故事都應能獨立驗收且不破壞既有遊戲行為。

### Parallel Team Strategy

1. 團隊先共同完成 Setup + Foundational。
2. Foundational 完成後：
   - 開發者 A：User Story 1。
   - 開發者 B：User Story 2。
   - 開發者 C：User Story 3。
3. 各故事完成後依 quickstart.md 執行真人整合驗收。

---

## Notes

- [P] 表示不同檔案或不同獨立修改點；本功能憲章限制仍只修改既有單一程式碼檔案。
- [Story] 標籤只出現在使用者故事階段任務中。
- 每個使用者故事都可獨立驗收，不使用自動化測試。
- 資料模型中的欄位限制已以 `data-model.md` 與 `Entity.field` 明確引用在對應實作任務中。
- 每項功能完成後必須實際開啟遊戲視窗並用鍵盤操作，未完成真人遊玩不得標記完成。
