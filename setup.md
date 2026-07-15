# Setup

## 安全設定

複製 `config.example.json` 成本機 `config.json`，但不得將 key 寫入其中。憑證僅能從設定的環境變數讀取，例如：

```bash
export OPENAI_API_KEY='...'
export IMAGE_GENERATION_MODEL='...'
export IMAGE_VERIFICATION_MODEL='...'
```

`config.json`、`.env`、輸出與測試報告均已被 `.gitignore` 排除。

## Backend 設定

Generation 與 verification 是兩個獨立設定。每個 generation backend 必須宣告：

```json
{"supports_image_reference": true, "supports_multiple_references": true, "supports_text_rendering": true, "supports_seed": false}
```

若 `supports_image_reference` 為 false，workflow 必須把 `live_ready` 保持為 false，並要求人工檢查。

## 執行前檢查

1. 指定產品 URL、campaign goal、輸出資料夾。
2. 確認 Funnel 推論與 Awareness。
3. 確認單一 `product_identity_id` 與核准 reference assets。
4. 先核准概念，再允許 API 成本。
5. 執行 `python3 scripts/run_regression_tests.py`。

此 Repository 不會替使用者建立金鑰、不會觸碰 Meta Ads，也不會自動發布素材。
