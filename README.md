# Meta Ads Generator for Codex

將產品頁轉成可驗證的 Meta 靜態創意工作流，而不是單純出四張看似相近的圖片。

## 保證與限制

- 會分開保存 Funnel 與 Schwartz Awareness，並以 Creative DNA 控制概念差異。
- 每張 image brief 都要綁定 `product_identity_id` 和核准商品素材。
- 每次 attempt 都有獨立目錄與 manifest，不覆寫歷史。
- 只有 Final Gate 的 `approved` 能設為 `live_ready: true`。
- 離線測試可驗證 Gate 邏輯；真實產品視覺一致性仍取決於來源素材、generation backend、verifier backend 與人工覆核。

## 安裝至 Codex

此 Fork 是唯一來源。將 Codex Skill 目錄建立為 symbolic link 指向此 Repository：

```bash
ln -s /absolute/path/to/meta-ads-generator-skill ~/.codex/skills/meta-ads-generator
```

重新開啟 Codex 工作階段後，以 `/meta-ads-generator <產品網址>` 或「為這個商品做 Meta 廣告」觸發。

## 驗證

```bash
python3 scripts/run_regression_tests.py
cat test-results/report.md
```

預期結果包含：錯商品阻擋、正確商品通過、重試耗盡停止、無 reference conditioning 不可自動上線。

## 輸出結構

```text
outputs/<run-id>/
  product-candidates.json
  product-identity.json
  asset-manifest.json
  concepts.json
  creative-01-attempt-01/
    generation-manifest.json
    verification-report.json
  final-manifest.json
  learning-note.md
```

詳見 [setup.md](setup.md)、[workflows](workflows/) 與 [docs](docs/)。
