# 研究テーマ引継ぎ用ドキュメント：デジタル行政サービスと市民の政府信頼（クロスレベル・メタ回帰分析＋国際パネル検証）

* **ID**: `001`
* **作成日**: 2026年12月20日
* **ステータス**: `selected`（個別リポジトリ移行準備中）
* **前提条件**: **追加アンケート・独自実験は一切不要**（既存実証研究のメタ分析＋公的オープンデータの二次解析のみで査読付き国際誌への投稿を目指す設計）
* **基本ルール**: [`netch-git/paper-template`](https://github.com/netch-git/paper-template) 準拠

---

## 1. 研究テーマ概要・仮タイトル

### 切り口・領域
地域DX・デジタルガバメント領域における「**e-government paradox（行政デジタル化が必ずしも市民の政府信頼向上に結びつかない逆説）**」の解明。

### 仮タイトル
* **日本語**：デジタル行政サービスは市民の政府信頼を高めるのか？――制度的ガバナンスとデジタル成熟度の調整効果に関するクロスレベル・メタ回帰分析および国際パネル検証
* **英語**：*When Does Digital Government Build Citizen Trust? A Cross-Level Meta-Regression and Panel Analysis of Institutional Governance and Digital Maturity*

---

## 2. 投稿候補ジャーナル（3誌）

| ジャーナル名（出版社） | 方法論・スコープ適合性 | 出版形態・APC目安（2026年時点） |
| :--- | :--- | :--- |
| **Government Information Quarterly (GIQ)**（Elsevier, SSCI Q1） | デジタルガバメントと市民の信頼・政策の交差領域におけるトップ専門誌。PRISMA準拠メタ分析や国際比較パネル分析の採択実績が豊富。 | **ハイブリッド**（購読型は **APC無料**／Gold OA選択時は約 USD 4,360〜5,770 ※投稿前に公式価格表を確認） |
| **Public Management Review (PMR)**（Taylor & Francis, SSCI Q1） | 公共管理・行政改革の国際比較と理論構築を重視。e-government paradox を制度文脈から解く設計と好相性。 | **ハイブリッド**（購読型は **APC無料**／Open Select Gold OA選択時は約 USD 2,950、機関契約による減免対象あり） |
| **Information Technology & People (ITP)**（Emerald, SSCI Q1） | 情報技術と社会・市民・組織の相互作用を扱う経営情報（MIS）系誌。デジタル行政サービスの社会心理的帰結を統合するメタ分析に適する。 | **ハイブリッド**（購読型・Green OAは **APC無料**／Gold OA選択時は約 GBP 2,510〔約 USD 3,200〕） |

---

## 3. 新規性・リサーチギャップ、RQ・仮説モデル

### リサーチギャップと新規性
1. **既存実証研究の矛盾（E-Government Paradox）**：正の相関（Welch et al., 2005; Tolbert & Mossberger, 2006）と無相関・負の相関（Morgeson et al., 2011; Porumbescu, 2016）が混在し、既存メタ分析でも極めて高い異質性（$I^2 > 85\%$）が残存している。
2. **マクロ制度変数の欠落**：従来のメタ分析は研究内特徴（標本属性・尺度・出版年等）のみを調整変数としており、調査対象国・地域の**客観的な行政能力・汚職統制・デジタルインフラ成熟度**との接続が不十分。
3. **2段階トライアンギュレーション**：一次研究の効果量（ミクロ）に国際オープンデータ（マクロ）を結合する**クロスレベル・メタ回帰**に加え、国別縦断パネルデータ（OECD Trust Survey × UN EGDI × WGI）でマクロ水準の整合性を同時検証する。

### リサーチクエスチョン（RQ）
* **RQ1**：デジタル行政サービス（利用頻度・サービス品質・オンライン透明性）と市民の政府信頼の統合効果量はどの程度であり、対象レベル（中央政府 vs. 地方自治体）およびチャネル（Webポータル vs. 行政SNS・双方向参加）によってどう異なるか？
* **RQ2**：一次研究間の効果量の異質性は、調査実施国・年の**制度的ガバナンス品質**（政府の有効性・汚職統制・説明責任）および**デジタル成熟度**（オンラインサービス・通信インフラ・人的資本）によってどの程度説明されるか？
* **RQ3**：ミクロ研究のメタ回帰で見出された制度的調整効果は、近年の国際公的サーベイ・パネルデータ（国レベル）においても再現されるか？

### 仮説モデル（理論基盤：Institutional Trust Theory × Expectancy-Disconfirmation Theory）
* **H1（主効果）**：デジタル行政サービスの利用・品質評価は市民の政府信頼と正の相関を持つが、「中央政府への一般的信頼」よりも「地方自治体・利用機関への信頼」で強い。
* **H2（制度的補完 vs. 代替仮説 — 競合仮説）**：
  * **H2a（補完仮説）**：国の制度的ガバナンス品質（WGI）が高い環境ほど、デジタル行政が市民信頼を高める効果量は大きい。
  * **H2b（代替・キャッチアップ仮説）**：既存の制度品質が低い環境ほど、デジタル化による透明性改善の限界効用が大きく効果量が大きい。
* **H3（期待不一致による非線形効果）**：デジタル成熟度（UN EGDI）と信頼効果量の関係は逆U字型または閾値効果を示し、インフラや人的資本（HCI）が一定水準に達しない段階では信頼向上に結びつかない。
* **H4（チャネル分化）**：一方向的な情報公開（Webポータル）よりも、双方向性・応答性を伴うデジタル参加（e-participation / 行政SNS）の方が政府信頼への効果量が大きい。

---

## 4. 実在確認済みのオープンデータ（すべて無料公開）

結合キーは原則として **ISO 3166-1 alpha-3 国コード × 調査実施年**。

| データセット名（提供機関） | 公式URL | 収録期間・カバレッジ | 主要変数 |
| :--- | :--- | :--- | :--- |
| **UN E-Government Survey / Knowledgebase**（国連経済社会局 UN DESA） | https://ekap.desa.un.org/ （旧：https://publicadministration.un.org/egovkb/） | 2003年〜2026年（約2年ごと、193カ国；2026年版は2026年11月公開） | EGDI（電子政府発展指数）、OSI（オンラインサービス指数）、TII（通信インフラ指数）、HCI（人的資本指数）、EPI（電子参加指数）、LOSI（地方オンラインサービス指数） |
| **Worldwide Governance Indicators (WGI)**（世界銀行 / Data360） | https://www.worldbank.org/en/publication/worldwide-governance-indicators / https://data360.worldbank.org/en/dataset/WB_WGI | 1996年〜2025年（200以上の国・地域；2025年改訂版で1996年まで再推計済み） | 6次元ガバナンス指標：Government Effectiveness, Control of Corruption, Voice and Accountability, Rule of Law, Regulatory Quality, Political Stability（標準化スコアおよび0–100尺度） |
| **OECD Survey on Drivers of Trust in Public Institutions**（OECD） | https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html | 2021年・2023年（2024年公表）・2025年（2026年6月公表）の3波（OECD約30カ国以上） | 中央政府・地方自治体・公務員への信頼度（0–10尺度）、行政サービス満足度、手続の公平性・応答性認知、政策決定への参画感（political voice） |

---

## 5. PRISMA 2020 準拠のメタ分析検索設計

* **対象データベース**：Web of Science Core Collection (SSCI/ESCI)、Scopus、ProQuest / EBSCOhost（Business Source Complete / Academic Search Complete）、グレー文献（SSRN、OSF Preprints、主要国際会議 dg.o / EGOV 予稿集）。
* **検索式（Title / Abstract / Keywords）**：
  ```text
  ("e-government" OR "electronic government" OR "digital government" OR "digital public service*" OR "municipal DX" OR "smart governance")
  AND
  ("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust")
  AND
  ("survey" OR "empirical" OR "structural equation" OR "regression" OR "correlation" OR "experiment")
  ```
* **採択基準（PICOS 準拠）**：
  * **P**：一般市民・地域住民（行政職員のみの標本は除外）。
  * **I/E**：デジタル行政サービスの利用、サービス品質、オンライン透明性、または電子参加の定量的測定値。
  * **O**：政府・自治体・行政機関に対する制度的信頼（「e-governmentへの技術的信頼」や「利用意図」のみの研究は除外または弁別比較用に別コード化）。
  * **S**：ゼロ次相関係数 $r$、標準化回帰係数 $\beta$、または $t$ 値・$F$ 値・$\chi^2$ とサンプルサイズ $N$ が報告されている実証研究（2003年〜2026年公表）。
* **事前登録・スクリーニング**：OSF（Open Science Framework）へ事前登録。独立ダブルコーディング（Cohen's $\kappa \ge 0.80$）を実施し、PRISMA 2020 フロー図を作成。

---

## 6. 再現可能な統計解析プロトコル（Rベース）

使用パッケージ：`metafor`, `clubSandwich`, `robumeta`, `fixest`

1. **効果量の算出と変換**
   * ゼロ次相関係数 $r$ を主効果量とし、Fisher の $z$ 変換（$z = 0.5 \ln\frac{1+r}{1-r}$, $v_z = \frac{1}{N-3}$）を適用。報告時に $r$ へ逆変換。
   * 偏回帰係数 $\beta$ のみ報告の研究は Peterson & Brown (2005) の近似式で感度分析用に別枠検証し、主解析はゼロ次 $r$ に限定。
2. **3レベル・ランダム効果メタ分析およびメタ回帰（`metafor::rma.mv`）**
   * Level 1（標本抽出誤差）、Level 2（研究内効果量）、Level 3（研究間／国間分散）をモデル化（REML推定）。
   * 推論にはクラスター頑健分散推定量（**RVE**, `clubSandwich::coef_test(..., vcov = "CR2")`）を併用。
   * 各一次研究の「調査実施国×調査実施年（未記載時は出版年 − 2年で感度分析）」をキーに UN EGDI と World Bank WGI を結合し、連続調整変数（非線形項・交互作用項含む）としてメタ回帰に投入。
3. **異質性・外れ値・出版バイアス検定**
   * **異質性**：Cochran の $Q$ 検定、レベル別 $I^2$（$I^2_{\text{Level 2}}$, $I^2_{\text{Level 3}}$）、95% 予測区間（PI）。
   * **出版バイアス**：Egger 回帰検定の多レベル拡張（RVEメタ回帰）、Contour-Enhanced Funnel Plot、PET-PEESE、選択モデル（3PSM）、査読誌 vs. グレー文献のサブグループ比較。
   * **影響度診断**：Cook's distance、Leave-one-study-out / Leave-one-country-out 感度分析。
4. **補完的マクロ・パネル回帰分析（トライアンギュレーション）**
   * OECD Trust Survey（2021・2023・2025年）の国別信頼指標を目的変数、UN EGDI（1期ラグ）・WGI・交互作用項（$\text{EGDI}_{i,t-1} \times \text{WGI}_{i,t-1}$）および1人当たりGDP（World Bank WDI）を説明変数とする二元固定効果モデル（TWFE：`fixest::feols`、国クラスター標準誤差）を推定。

---

## 7. 実在を裏取りした主要先行研究（5件・APA第7版）

1. Li, Y., & Shang, H. (2023). How does e-government use affect citizens' trust in government? Empirical evidence from China. *Information & Management*, *60*(7), 103844. https://doi.org/10.1016/j.im.2023.103844
2. Morgeson, F. V., III, VanAmburg, D., & Mithas, S. (2011). Misplaced trust? Exploring the structure of the e-government–citizen trust relationship. *Journal of Public Administration Research and Theory*, *21*(2), 257–283. https://doi.org/10.1093/jopart/muq006
3. Song, C., & Lee, J. (2016). Citizens' use of social media in government, perceived transparency, and trust in government. *Public Performance & Management Review*, *39*(2), 430–453. https://doi.org/10.1080/15309576.2015.1108798
4. Tolbert, C. J., & Mossberger, K. (2006). The effects of e-government on trust and confidence in government. *Public Administration Review*, *66*(3), 354–369. https://doi.org/10.1111/j.1540-6210.2006.00594.x
5. Welch, E. W., Hinnant, C. C., & Moon, M. J. (2005). Linking citizen satisfaction with e-government and trust in government. *Journal of Public Administration Research and Theory*, *15*(3), 371–391. https://doi.org/10.1093/jopart/mui021

---

## 8. 想定される査読者の指摘と事前対策

| 想定される指摘 | 事前対策 |
| :--- | :--- |
| **技術信頼と制度信頼の混同** | 目的変数を厳格にコード化し、「政府・自治体への制度的信頼」を主解析に限定。技術信頼研究は除外または比較サブグループとして分離。 |
| **生態学的誤謬（Ecological Fallacy）** | マクロ指標は「研究が行われた制度的文脈（contextual boundary condition）」と位置づけ、さらに国レベルパネル分析（OECD Trust Survey）で一貫性を検証。 |
| **横断調査中心による逆因果の懸念** | 研究デザイン（横断 vs. 縦断・実験・IV）を調整変数として検定。マクロパネルでは説明変数にラグ（$t-1$）を導入。 |
| **データ収集年と出版年のタイムラグ** | 本文から実際の「データ収集年」を抽出し、未記載のみ「出版年 − 2年」で補完。明記サンプルのみの感度分析と3年移動平均WGIでの頑健性チェックを実施。 |

---

## 9. ネクストアクション（今週着手できる3ステップ）

- [ ] **ステップ1：オープンデータ取得・結合マスター作成**（UN EGDI 2003–2026、World Bank WGI 1996–2025、OECD Trust Survey 2021/2023/2025 を ISO 3166-1 alpha-3 × 年次で結合）
- [ ] **ステップ2：Scopus / WoS でのパイロット検索とコーディングシート確定**（検索ヒット件数・国別分布を確認し、`study_id`, `country_iso3`, `data_year`, `n`, `r`, `channel_type`, `gov_level`, `design_type` の項目を確定）
- [ ] **ステップ3：OSF 事前登録ドラフト作成**（PRISMA-P 準拠プロトコルを1–2ページで作成し、HARKing批判を予防）

---

## 10. 次回セッションへの申し送り（再開時の指示テンプレート）

新しい会話や次の作業フェーズでこのドキュメントを引き継ぐ際は、以下のような指示から再開できます：
* 「`ideas/001_digital-government-citizen-trust/handoff.md` の設計に基づき、R（`metafor` / `clubSandwich` / `fixest`）の統計解析スクリプト雛形と、一次研究用コーディングシート（CSV/Excel構成）を作成してください。」
* 「`handoff.md` の検索式をベースに、Scopus / WoS 用の詳細な検索クエリ変換と PRISMA 2020 チェックリストを作成してください。」
* 「個別リポジトリ化（[`netch-git/paper-template`](https://github.com/netch-git/paper-template) ベース）へ移行してください。」
