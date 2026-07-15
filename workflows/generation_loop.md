# Generation and Repair Loop

生成器與驗證器必須分開配置。每次只生成一個 attempt，保存 attempt ID、Creative ID、product identity、模型、prompt 版本、reference hashes、輸出位置、時間與參數。

驗證失敗先分類為 prompt、reference、backend、source、policy 或不可修復；repair 只能修正報告指出的問題，不能改動已核准 Funnel、JTBD、Hook、商品或構圖。每概念最多三次。
