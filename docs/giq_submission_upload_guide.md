# *Government Information Quarterly* (GIQ) 投稿・アップロード完全手順書（2026年最新版）

本手順書は、**Elsevier *Government Information Quarterly* (ISSN: 0740-624X / eISSN: 1872-9517)** の二重匿名査読（Double-Anonymous Peer Review）・**購読モデル（Subscription / USD 0 APC）** での初回投稿を、画面ごとに迷わず完了できるように整理したチェックリスト付きガイドです。

> **重要（投稿直前のブラウザ確認）**
> 本リポジトリの最新規定監査は [`docs/1d_journal_guidelines_2026.md`](1d_journal_guidelines_2026.md) にまとめています。Elsevier の Guide for Authors は随時更新されるため、**投稿ボタンを開く前に必ず公式ページを目視確認**してください。
> - 公式 Guide for Authors: `https://www.sciencedirect.com/journal/government-information-quarterly/publish/guide-for-authors`
> - 公式ショップ（雑誌情報・IF確認用）: `https://shop.elsevier.com/journals/government-information-quarterly/0740-624X`
> - 料金ルール（2026年確認値）：**Subscription = USD 0（無料）** ／ Gold OA = USD 5,770（**誤って選ばないこと**）

---

## STEP 0：投稿前に手元へ揃えるファイル一式

Google Drive の `MyDrive/digital-government-citizen-trust/submission_bundle_giq.zip` をダウンロードして解凍し、デスクトップ等に **`GIQ_upload/`** フォルダを作って以下のファイルを並べておくと、アップロード時に迷いません。

| No. | 手元ファイル名（元パス） | 匿名性 | 用途 |
| :-: | :--- | :---: | :--- |
| 1 | `manuscript.docx`（ZIP内 `manuscript/manuscript.docx`） | **匿名必須** | 査読者に見せる**主原稿** |
| 2 | `cover_letter_giq.md` → Word/PDF化推奨（`title_page_and_cover_letter.docx`） | 非匿名OK | **Title Page / Cover Letter**（編集者専用） |
| 3 | `highlights_giq.md` → Word化推奨（`highlights_giq.docx`） | **匿名必須** | **Highlights**（5項目・各68〜79文字 ≤ 85文字） |
| 4 | `fig1_track1_marginal_effects.png` 〜 `fig4_track3_global_107_scatter.png` | **匿名必須** | 高解像度図（300 DPI PNG） |
| 5 | `declaration_of_competing_interests.docx` | 非匿名OK | STEP 2/5 で **Elsevier Declarations Tool** から自動生成 |
| 6 | 匿名化 OSF View-only link（2本：`b8twn` / `dp5m3`） | **匿名確認済み** | メモ帳に控え（**GitHub には絶対に保存しない**） |

### 投稿直前の 30 秒チェック（`manuscript.docx`）
1. Word で `manuscript.docx` を開く。
2. **「ファイル」→「情報」→「文書プロパティ」** を開き、**作成者（Author）・会社（Company）・最終更新者（Last Modified By）** に **`Koichi Yamane`** や PC ユーザー名が書かれていれば**削除して上書き保存**する。
   - Windows の場合は「問題のチェック → ドキュメント検査 → ドキュメントのプロパティと個人情報 → すべて削除」。
3. 本文・表・図・参考文献をざっとスクロールし、以下を確認する：
   - 著者名・所属・ORCID・`ky.netch@gmail.com`・`netch-git`・`osf.io/b8twn`・`osf.io/dp5m3` が本文に**残っていない**こと。
   - 図1〜4 と Table S1・Table 1〜5 がはみ出していないこと。
   - References の直前に `Declaration of Generative AI Use in Scientific Writing`（生成AI開示文）が入っていること。
4. `manuscript/cover_letter_giq.md` を Word 等に貼って `title_page_and_cover_letter.docx` として保存する（文字化け・Markdown記号 `#` や `**` を整える）。
5. `manuscript/highlights_giq.md` の 5 行（`- ` を除いた箇条書き）を `highlights_giq.docx` として保存する（**1行あたり85文字以内・スペース含む**）。

> **図のファイル形式に関する補足**
> `docs/1d_journal_guidelines_2026.md` の通り、GIQ の最終入稿・改訂時は TIFF/EPS/PDF（500〜1,000 dpi）が推奨されます。初回投稿では `manuscript.docx` 埋め込み＋300 DPI PNG 別添付で受け付けられることが多いですが、アップロード画面や改訂依頼で TIFF/EPS/PDF 指定が出た場合はその時点で変換します。

---

## STEP 1：Editorial Manager にログインして投稿を開始する

1. ブラウザで公式ページ `https://www.sciencedirect.com/journal/government-information-quarterly/publish/guide-for-authors` を開く。
2. ページ上部の **`Submit your article`** ボタンをクリック（GIQ の **Editorial Manager** へ移動します）。
3. **Elsevier アカウント** でログイン（未作成なら `Register Now` で作成し、**ORCID `0009-0007-8227-5727`** を連携）。
4. **`Submit New Manuscript`** をクリック。
5. **Select Article Type**：**`Full Length Article`**（または `Research Article`）を選択 → **`Proceed`**。

---

## STEP 2：Attach Files（ファイルのアップロード）

**1つずつファイル種別（Item Type）を正確に選びながら**アップロードします。これが二重匿名査読の最重要ステップです。

| Editorial Manager の Item Type（例） | アップロードするファイル | 備考 |
| :--- | :--- | :--- |
| **Cover Letter** | `cover_letter_giq.docx`（または `.pdf`） | 編集長宛レター |
| **Title Page (with Author Details)** | `title_page_giq.docx`（`cover_letter_giq.md` 上部を分けても可） | **ここにだけ**著者名・所属・ORCID・Email・`b8twn`/`dp5m3` |
| **Highlights** | `highlights_giq.docx` | 3〜5項目・各85文字以内 |
| **Manuscript**（**without author details**） | **`manuscript.docx`**（プロパティ匿名化済み） | **査読者に渡る主原稿** |
| **Figure**（4回繰り返す） | `fig1_*.png`, `fig2_*.png`, `fig3_*.png`, `fig4_*.png` | 必要に応じてアップロード |
| **Declaration of Interest Statement** | Declarations Tool で生成した `.docx` | STEP 2 画面上のリンク or STEP 5 で作成 |

> **Declarations Tool（利益相反宣言書）の作成方法**
> 画面内の **`Declarations Tool`（または `Declaration of Competing Interest`）** リンクを開く → 著者名 **`Koichi Yamane`** を確認 → **`I have nothing to declare`**（申告事項なし）を選択 → Word ファイルが自動生成されるのでダウンロードし、`Declaration of Interest Statement` としてアップロードします。

すべて `File Inventory` 一覧に並んだことを確認 → **`Proceed`**。

---

## STEP 3：General Information / Classifications（基本情報・分野分類）

1. **Region of Origin / Country**：`Japan`
2. **Classifications（分野タグ）**：該当するものを 2〜4 個選択（例：`E-government`, `Digital Government`, `Trust`, `Public Administration`, `Quantitative Methods` など近い項目）
3. **`Proceed`**。

---

## STEP 4：Review Preferences（査読者候補・任意）

- 必須でない場合は**空欄のままでも問題ありません**。
- 必須の場合や推薦したい場合は、利害関係のない研究者（たとえば `references.bib` で引用した国内外のデジタル政府・行政信頼研究者で、共著・同一所属・直近の交流がない方）を 2〜3 名記入します。

---

## STEP 5：Additional Information（質問票・倫理・AI・データ開示）

表示される質問に、以下の方針で回答します。

| 質問テーマ | 回答例・選択 |
| :--- | :--- |
| **Funding（研究資金）** | `No` ／ `This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.` |
| **Competing Interests（利益相反）** | `No`（申告なし） |
| **Simultaneous Submission（二重投稿）** | `No`（他誌に投稿中ではない） |
| **Prior Publication / Preprint** | プレプリント未公開なら `No`（もし公開済みなら正直に `Yes` とし URL を記入） |
| **Double-Anonymous Confirmation** | `Yes`（主原稿から著者情報を削除済み） |
| **Generative AI Disclosure** | 該当あり → `Yes` を選び、下記コピー文を貼付 |
| **Research Data / Data Statement** | `Data are derived from public domain resources.` または下記コピー文を貼付 |
| **Publication Model（Open Access の選択がここで出た場合）** | **Subscription（無料 / USD 0）** を選択（採択後に最終選択が来る場合も多い） |

### 生成AI開示文（コピペ用・Elsevier 標準形式）
```text
During the preparation of this work, the author used generative AI tools strictly for pipeline code scaffolding, automated style/compliance auditing, and English language editing. After using these tools, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.
```

### データ利用可能性声明（コピペ用・盲査読セーフ）
```text
All empirical data originate from free official public APIs: UN DESA E-Government Knowledgebase (https://ekap.desa.un.org/), World Bank WGI/WDI API v2, OECD How's Life? SDMX (DF_HSL_FWB), OECD Trust Survey SDMX (OECD.GOV.GIP), Eurostat (isoc_ciegi_ac), and Wellcome Global Monitor via Our World in Data. Replication code, configuration files, audited tables, and 300 DPI figures are archived via anonymized OSF view-only links provided in the Comments to the Editor for double-anonymous peer review.
```

---

## STEP 6：Comments（編集者へのコメント欄・**OSF匿名リンク貼付場所**）

以下の英文の **`<...>`** を手元の **匿名化 `?view_only=...` URL** に差し替えて貼り付けます（編集者・査読者だけが確認できる安全ルート）。

```text
This manuscript is an original submission for consideration as a Full Length Article in Government Information Quarterly under the Subscription (no APC) publication model.

To preserve double-anonymous peer review, identifying repository URLs and author details are excluded from the main manuscript file and provided separately in the Title Page / Cover Letter.

Anonymized OSF view-only links (Contributors anonymized; embargoed during review):
- Parent preregistration: <ここに b8twn の ?view_only=... URL を貼付>
- Post-registration amendment snapshot (Plan B open-data panel): <ここに dp5m3 の ?view_only=... URL を貼付>

Thank you for your time and editorial consideration.
```

---

## STEP 7：Manuscript Data（書誌メタデータ入力）

1. **Title**（そのままコピペ）：
   `Institutional Governance and Digital Maturity as Joint Determinants of Citizen Trust in Government`
2. **Abstract**（そのままコピペ・226語・GIQ上限250語以内）：
   [`manuscript/manuscript.qmd`](../manuscript/manuscript.qmd) の `abstract:` 欄の段落をそのまま貼り付け。
3. **Keywords**（1語ずつまたはセミコロン区切りで 6 個）：
   `Digital government`; `Citizen trust`; `Institutional governance`; `UN EGDI`; `Worldwide Governance Indicators`; `Panel regression`
4. **Authors**：
   - First Name: `Koichi` ／ Last Name: `Yamane`
   - Email: `ky.netch@gmail.com`
   - Institution: `Independent Researcher` ／ Country: `Japan`
   - ORCID: `0009-0007-8227-5727`
   - **Corresponding Author** にチェック
   - ※Editorial Manager のこの画面に入れた著者情報は**システム側で査読者には自動非表示**になります。
5. **Funding Information**：該当なし（`No funding` / スキップ）。

---

## STEP 8：Build PDF for Approval（最終 PDF の目視承認・投稿完了！）

1. **`Build PDF for Approval`** ボタンをクリック。
2. 画面が `Submissions Waiting for Author's Approval` に変わるので、数分待ってリロードし、**`View Submission`** から生成された **結合 PDF をダウンロードして全ページ目視確認**します。
   - **チェック1**：`Manuscript` 部分（査読者閲覧範囲）に **`Koichi Yamane`・`ORCID`・`ky.netch@gmail.com`・`netch-git`・`b8twn`・`dp5m3`** が出ていないか？
   - **チェック2**：**図1〜4** が鮮明に表示され、タイトル切れ・文字潰れがないか？
   - **チェック3**：**Table S1・Table 1〜5** の列幅が切れていないか？
   - **チェック4**：References が文字化けせず揃っているか？
   - **チェック5**：Highlights が 5 行とも 85 文字以内に収まっているか？
3. 問題がなければ Action 列の **`Approve Submission`** → **`OK`** をクリック。
4. 確認メール（`GIQ-D-26-...` 等の原稿番号付き）が届けば**投稿完了**です！

---

## STEP 9：投稿後に気をつけること（ステータス管理・採択後）

1. **ステータスの目安**：
   - `Submitted to Journal` → `With Editor`（通常 1〜3 週間でデスクリジェクト判定） → `Under Review`（査読中）
2. **OSF のエンバーゴ維持**：
   - `https://osf.io/b8twn` と `https://osf.io/dp5m3` は、**査読が完了して採択されるまで Embargoed（非公開）のまま維持**してください。
3. **採択時の選択（最重要）**：
   - 採択後に届く Publishing Agreement（著作権・公開形態）メールでは、**Open Access（USD 5,770）ではなく `Subscription`（USD 0）** を慎重に選択してください。
4. **万一デスクリジェクト・他誌転用になった場合**：
   - [`docs/1d_journal_guidelines_2026.md`](1d_journal_guidelines_2026.md) の切替手順に従い、`PMR`（抄録150語・著者ロック）または `ITP`（構造化抄録250語・表別ファイル・AI執筆制限）へ変換して再投稿します。
