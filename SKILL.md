---
name: meta-ads-generator
description: 產生可追蹤、策略不重複且經商品身份驗證的 Meta 靜態廣告。當使用者說「為這個商品做 Meta 廣告」、「生成 Meta 廣告素材」或 `/meta-ads-generator <產品網址>` 時使用。
---

# Meta Ads Generator

將產品頁轉成 Meta 靜態素材，但只有通過商品身份與 Final Gate 的素材才可標示 `live_ready: true`。

## 必要輸入

- 產品或活動頁 URL、campaign goal、輸出資料夾。
- Funnel（TOFU / MOFU / BOFU），或允許推論後由使用者確認。
- 明確商品或允許探索商品候選；多 Variant 時不得自行猜選。

## 執行流程

1. 擷取頁面證據與產品候選，保存 canonical URL、SKU／Variant（若有）、商品圖與來源。
2. 輸出 Funnel 推論、Awareness、信心與 `requires_confirmation: true`；兩者不得視為同義。
3. 每個概念建立 Creative DNA：Funnel、Awareness、JTBD、Maslow、說服機制、行為原理、證據、角度、構圖與 CTA。
4. 執行 pairwise 去重；鎖定通過概念，只重寫衝突概念，最多三輪。
5. 先取得概念人工核准，再建立具 `product_identity_id` 的 image brief。
6. 建立商品 reference asset manifest（來源、SHA-256、尺寸、角色、核准狀態）。證據不足即 `blocked_product_identity`。
7. 一次只生成一個 attempt，使用不可覆寫名稱如 `creative-01-attempt-02`，記錄 backend、prompt 版本與參考圖 hash。
8. 依序跑 deterministic QA、商品屬性驗證、失敗分類與最小修復。不得用相同 prompt 無限重試。
9. 交由 Final Gate 決定狀態；僅 `approved` 可設定 `live_ready: true`。
10. 輸出 Learning Note 與 `rule_update_proposal`；不得自行改寫全域規則。

## Hard gates

- 商品身份、Variant 或核准商品圖不充分：停止，不出圖。
- 錯商品、輪廓實質變動、錯 Logo、無證據宣稱、缺驗證報告：阻擋，不可被高分抵銷。
- Backend 不支援商品 reference conditioning：不可自動上線，至少 `approved_with_manual_check`。
- 每概念最多 3 次；耗盡後 `failed_max_retries`。
- 不操作 Meta Ads、Shopify 正式環境，也不在 Git 寫入 API Key。

## 本機驗證

```bash
python3 scripts/run_regression_tests.py
```

輸出會建立 `test-results/report.json` 與 `test-results/report.md`。真實圖像 Backend 只在環境變數已配置且使用者明確要求時才呼叫。
