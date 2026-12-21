# kanata_space_fn

Windows 向けの、スペースキーを Fn キー化するキーボード設定集です。
[kanata](https://github.com/jtroo/kanata) 用と [Keyhac 2](https://github.com/crftwr/keyhac) 用の設定があります。

## 機能

### Shift
| 操作 | 動作 |
|---|---|
| 左 Shift を単体で押して離す | IME オフ |
| 右 Shift を単体で押して離す | IME オン |
| 他のキーと一緒に押す | 通常の Shift |

### Space Fn（Space を押しながら）
| キー | 動作 |
|---|---|
| `I` `J` `K` `L` | ↑ ← ↓ → |
| `U` `O` | Home / End |
| `,` `.` | Ctrl+← / Ctrl+→（単語単位で移動） |
| `D` `H` | Delete / Backspace |
| `A` `X` `C` `V` `Z` | Ctrl+A / X / C / V / Z |
| `F` | mark set モードのオン/オフ切り替え |
| `G` | Esc |
| `B` | スペース（押しっぱなしで連続入力） |
| `Enter` | Space → Enter（Keyhac のみ。変換と確定を速く打っても、変換が飛ばされない） |

Space を単体で押して離したときだけスペースを出力します。

### mark set モード
`Space+F` でオンになり、もう一度 `Space+F` を押すとオフになります。オンの間は、移動キー（`I` `J` `K` `L` `U` `O` `,` `.`）が
Shift を押しながらの移動、つまり選択しながらの移動になります。
`Space` と一緒に `X` `C` `V` `D` `H` `G` を押すと、それぞれの動作をしたあとにモードが解除されます。
`Esc` を単体で押したときも解除されます。

`Shift` も押しながら移動キーを押すと、mark set モードに関係なく選択しながら移動します。

### tap / hold の判定
- Space や Shift を押している間に他のキーが押されたら、すぐに hold（修飾キー）と判定します。
- 他のキーが押されずに離されたら、押していた時間に関係なく、離した瞬間に tap の動作をします。

## ファイル

| ファイル | 用途 |
|---|---|
| [`space_fn.kbd`](space_fn.kbd) | kanata 用。Windows のキーボード設定と物理キーボードが同じ配列の場合。IME の切り替えに [zenhan](https://github.com/iuchim/zenhan) を使う |
| [`space_fn_jis.kbd`](space_fn_jis.kbd) | kanata 用。物理キーボードは US 配列で、Windows は JIS 配列設定の場合（ule4jis 相当の US 配列エミュレートつき） |
| [`keyhac/config.py`](keyhac/config.py) | Keyhac 2 用。US 配列でも IME のオン/オフが確実に効く |

### どれを使うか
- **Windows を US 配列の設定で使う** → `space_fn.kbd` または `keyhac/config.py`
  - kanata の Windows 版はキーをスキャンコードで送るため、US 配列設定では無変換・変換が IME に届きません。
    IME オン/オフ専用のキーコード（VK_IME_ON/OFF）も kanata では出力できません。
  - そこで `space_fn.kbd` では、Shift の単体タップで zenhan.exe を起動し、IME の状態を直接切り替えています。
  - Keyhac は自分で IME の状態を直接切り替えるので、外部プログラムは要りません。
- **Windows を JIS 配列の設定で使う**
  - JIS 配列の物理キーボードなら `space_fn.kbd`
  - US 配列の物理キーボードなら `space_fn_jis.kbd`（IME の切り替えは無変換・変換キーで行う）

## セットアップ

### kanata
1. kanata **v1.10.0 以降**を用意します。マウスボタンを `defsrc` で扱うために必要です。
   Windows 版は [Releases](https://github.com/jtroo/kanata/releases) の `windows-binaries-x64.zip` に入っています。
2. IME の切り替え方法に合わせて準備します。
   - **`space_fn.kbd`（zenhan で切り替え）**
     - プログラムを起動できる **cmd_allowed 版**（`kanata_windows_tty_winIOv2_cmd_allowed_x64.exe` など）を使います。
     - [zenhan](https://github.com/iuchim/zenhan) の `zenhan.exe` を、kanata の exe と同じフォルダに置きます。
       見つからない場合は、設定ファイルの `zenhan` の値をフルパスに書き換えてください。
   - **`space_fn_jis.kbd`（無変換・変換で切り替え）**
     - MS-IME の設定で、無変換と変換に IME のオン/オフを割り当てます。
     - 設定 → 時刻と言語 → 言語と地域 → 日本語 → Microsoft IME → キーとタッチのカスタマイズ
     - 「キーの割り当て」をオンにする
     - 無変換キー：**IME-オフ**、変換キー：**IME-オン**
3. 設定ファイルをチェックしてから起動します。
   ```
   kanata_windows_tty_winIOv2_cmd_allowed_x64.exe --check -c space_fn.kbd
   kanata_windows_tty_winIOv2_cmd_allowed_x64.exe -c space_fn.kbd
   ```

### Keyhac 2
1. [Keyhac 2](https://github.com/crftwr/keyhac) をインストールします（v2.10 で作成）。
2. `keyhac/config.py` を `%USERPROFILE%\.keyhac\config.py` に置きます。
   すでに自分の設定がある場合は、`configure()` の中身を追加してください。
3. タスクトレイのメニューから「Reload Config」を選びます。

## 注意点

- **速く打ったときの誤爆**：スペースのあとに続けて文字を打ち、指が重なると、Fn 側の動作になります
  （例：`Space` を押したまま `J` を押すと ← になる）。
- **マウスの扱い（kanata）**：Shift+クリックや Shift+スクロールが効くように、マウスのボタンとホイールを `defsrc` に入れています。
  `defsrc` のマウスを追加・削除したときは、kanata の再起動が必要です。
  ホイールは 1 回のイベントを 1 ノッチとして送り直すため、タッチパッドなどの滑らかなスクロールが段階的になることがあります。
- **キーのリピート（`space_fn_jis.kbd`）**：記号を置き換えたキーは、押しっぱなしにしても連続入力されません
  （`override-release-on-activation`）。
- **Caps Lock（`space_fn_jis.kbd`）**：JIS 配列の設定では、Caps Lock 単体で「英数」、
  Shift+Caps Lock で Caps Lock になります。
- **会社の PC で使う場合**：どちらのツールもキーボードフックを使います。
  社内規程やセキュリティソフトで問題がないか、事前に確認してください。
  `keyhac/config.py` では、クリップボード履歴をディスクに保存せず、履歴も持たない設定にしています
  （`clipboard_history.persist = False`、`max_items = 0`）。
  以前の設定で保存された履歴は `%USERPROFILE%\.keyhac\clipboard.json` に残っているので、必要なら削除してください。
