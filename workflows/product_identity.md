# Product Identity Gate

從產品頁 JSON-LD、canonical URL 與可用結構化資料擷取候選。每一筆需含來源頁、canonical URL、商品名稱、SKU／Variant（若有）、辨識屬性、reference assets 與證據狀態。

`evidence_status` 必須為 `sufficient`，且至少一張核准 reference asset 才能出圖。多商品、衝突 Variant、失效頁面或商品圖不足均回傳 `blocked_product_identity`。
