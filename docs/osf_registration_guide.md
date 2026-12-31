# OSF 登録更新・匿名化リンク・プレプリント手順ガイド

本プロジェクトでは以下の2件の OSF 登録（CC0 1.0 Universal）を凍結済みです。

- **親の事前登録**：`https://osf.io/b8twn`（エンバーゴ期限：**2028年12月30日**）
- **Plan B 設計変更スナップショット（Amendment）**：`https://osf.io/dp5m3`（登録日時：2026年12月31日 10:35 JST、`osf_amendment_snapshot.md` 添付済み、承認メール確認後 Embargo 確定）

ここでは、GIQ 盲査読提出用の匿名化ビューオンリーリンク発行と、任意でのプレプリント投稿手順をまとめます。

---

## 1. 親登録 (`https://osf.io/b8twn`) の承認・確認事項

1. 登録時のメールに届いている **Pending approval（承認リンク）** をクリックし、`https://osf.io/dp5m3` を **Embargoed（非公開）** として確定してください。
2. 査読完了前は **Embargoed（非公開）** のまま維持してください（公開すると盲査読中に著者名が検索される恐れがあります）。

---

## 2. GIQ 盲査読提出用の「匿名化 View-only Link」を発行する

GIQ の本文（`manuscript/manuscript.qmd`）では個人情報保護のため `osf.io/b8twn` を直接書かず、`anonymized view-only repository link` としています。以下の手順で発行したリンクを **Editorial Manager のコメント欄／Data Availability 欄（または編集者への補足欄）** に入力してください。

1. [https://osf.io/b8twn](https://osf.io/b8twn) を開き、左メニュー **Contributors** をクリックします。
2. 画面下部の **View-only links** で **+ Add** をクリックします。
3. 以下のように設定します：
   - **Link Name**：`GIQ Double-Anonymous Review Link`
   - **Anonymize**（匿名化チェックボックス）：**必ず ON にする**（Contributor の氏名が `A Contributor` に置換されます）
   - **Components**：必要に応じて全コンポーネントを選択
4. **Create** をクリックし、生成された `https://osf.io/b8twn/?view_only=...` を控えます。
5. ログアウト状態またはシークレットウィンドウでその URL を開き、**「Koichi Yamane」が表示されないこと** を必ず目視確認してください。

> ⚠️ **注意**: 提出予定の GitHub URL (`netch-git/...`) は `osf_amendment_snapshot.md` 内にも書かない構成にしていますが、もしアップロード前に確認する際は個人名・ユーザー名が含まれていないことを確認してください。

---

## 3. （任意）OSF Preprints / SocArXiv へのプレプリント公開用メタデータ

> **ダブルブラインド査読の注意**: *Government Information Quarterly* は二重匿名査読（Double-Anonymous Peer Review）です。査読前に実名プレプリントを公開する場合、GIQ の投稿規定（arXiv/SSRN/SocArXiv 等のプレプリント許容ポリシー）を投稿画面で再確認し、必要であれば **Accept 後** または **エンバーゴ付き登録のまま** にしてください。

もしプレプリントを投稿する場合は、以下のメタデータをそのままコピー＆ペーストできます（Colab で `manuscript/manuscript.qmd` をカメラレディ版 PDF へレンダリングしてからアップロード）。

- **Title**:
  `Institutional Governance and Digital Maturity as Joint Determinants of Citizen Trust in Government`
- **License**: `CC-By Attribution 4.0 International` (または `CC0 1.0 Universal`)
- **Disciplines**: `Social and Behavioral Sciences > Public Affairs, Public Policy and Public Administration > Public Administration` / `Science and Technology Policy` / `Public Policy`
- **Tags**:
  `digital government`, `citizen trust`, `institutional governance`, `UN EGDI`, `Worldwide Governance Indicators`, `panel regression`, `OECD`, `Eurostat`
- **Abstract**: `manuscript/manuscript.qmd` の `abstract:` をそのまま転記（250語以内・数値検証済み）。
- **Linked Registration**: `https://osf.io/b8twn`
- **Supplementary Archive**: `https://github.com/netch-git/digital-government-citizen-trust`
