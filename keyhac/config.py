"""Keyhac 2 configuration: Space-Fn + Shift IME on/off + mark set.

~/.keyhac/config.py (Windows: %USERPROFILE%\\.keyhac\\config.py) に置いて使う。
Keyhac 2.10 の API で書いている。

[Shift]
  LShift 単体タップ -> IME OFF
  RShift 単体タップ -> IME ON
  他のキーと一緒に押したときは普通の Shift(押した瞬間から Shift として効く)。
  IME はキーを送らずに直接オン/オフするので、アプリにキー入力は届かない。

[Space Fn]  (Space 押下中)
  I J K L   -> Up Left Down Right     (mark set 中は Shift 付き = 選択移動)
  U O       -> Home End               (mark set 中は Shift 付き)
  , .       -> Ctrl-Left Ctrl-Right   (mark set 中は Ctrl-Shift 付き)
  D H       -> Delete Backspace       (mark set 解除)
  A         -> Ctrl-A
  X C V     -> Ctrl-X / C / V         (mark set 解除)
  Z         -> Ctrl-Z
  F         -> mark set ON / OFF (トグル)
  G         -> Escape                 (mark set 解除)
  B         -> Space (押しっぱなしでリピート)
  Enter     -> Space, Enter           (変換して確定。高速で打って Space を離す前に Enter を押しても変換される)

[Shift + Space Fn]
  移動キー (I J K L U O , .) は Shift 付きで送る (mark set に関係なく選択移動)

[Esc]
  Esc 単体でも mark set を解除する

[判定]
  Space は User1 修飾キーにしている。押下中に他のキーが押されれば Fn として働き、
  他のキーが押されずに離されたときだけ(押していた時間に関係なく)離した瞬間に Space を出す。
  Shift は one-shot (O-) で、単体で押して離したときだけ IME 切り替えが動く。
"""

from keyhac import *

logger = getLogger("Config")


def configure(keymap):

    # ---- クリップボード履歴を残さない ---------------------------------
    # 既定ではコピーした内容が ~/.keyhac/clipboard.json に平文で保存される。
    # パスワードや業務データが残らないよう、保存も履歴の保持もしない。
    # (--no-ui などで履歴機能自体が無いときは None なので何もしない)
    history = keymap.clipboard_history
    if history is not None:
        history.persist = False
        history.max_items = 0

    # ---- Space を Fn 用の修飾キーにする -------------------------------
    # User1 はアプリからは見えない修飾キー。Space 自体は送られなくなるので、
    # 単体タップ時のスペースは下の O-Space で出す。
    FN = "User1"
    keymap.define_modifier("Space", FN)

    kt = keymap.define_keytable(focus_path_pattern="*")

    # ---- Space 単体タップ -> Space ------------------------------------
    # one-shot は修飾キーの状態まで一致を見るので、Shift などを押しながらの
    # スペースタップも個別に定義しておく。
    kt["O-Space"] = "Space"
    kt["O-Shift-Space"] = "Shift-Space"
    kt["O-Ctrl-Space"] = "Ctrl-Space"
    kt["O-Alt-Space"] = "Alt-Space"
    kt["O-Ctrl-Shift-Space"] = "Ctrl-Shift-Space"

    # ---- Shift 単体タップ -> IME OFF / ON -----------------------------
    # set_ime_status() は IME の状態を直接変更する(キーを送らない)。
    # IME が応答しない場合だけ、IME 専用キー (VK_IME_OFF / VK_IME_ON) を送る。
    def set_ime(on):
        def _set_ime():
            if keymap.set_ime_status(on):
                return
            with keymap.get_input_context() as ctx:
                ctx.send_key("Kana" if on else "Eisu")
        return _set_ime

    kt["O-LShift"] = set_ime(False)
    kt["O-RShift"] = set_ime(True)

    # ---- mark set -------------------------------------------------------
    mark = {"on": False}

    def toggle_mark():
        if mark["on"]:
            clear_mark()
            return
        mark["on"] = True
        pop = getattr(keymap, "pop_balloon", None)
        if pop:
            pop("mark", "Mark set", 1.0)

    def clear_mark():
        if mark["on"]:
            mark["on"] = False
            close = getattr(keymap, "close_balloon", None)
            if close:
                close("mark")

    def move(key):
        """mark set 中なら Shift 付きで key を送る。"""
        def _move():
            with keymap.get_input_context() as ctx:
                ctx.send_key(f"Shift-{key}" if mark["on"] else key)
        return _move

    def act_and_clear(key):
        """key を送って mark set を解除する。"""
        def _act():
            with keymap.get_input_context() as ctx:
                ctx.send_key(key)
            clear_mark()
        return _act

    # ---- Space Fn のキー割り当て --------------------------------------
    # 移動 (Shift も押していれば、mark set に関係なく Shift 付きで送る)
    moves = {
        "I": "Up", "J": "Left", "K": "Down", "L": "Right",
        "U": "Home", "O": "End",
        "Comma": "Ctrl-Left", "Period": "Ctrl-Right",
    }
    for key, target in moves.items():
        kt[f"{FN}-{key}"] = move(target)
        kt[f"{FN}-Shift-{key}"] = f"Shift-{target}"

    # 編集 (mark set 解除)
    kt[f"{FN}-D"] = act_and_clear("Delete")
    kt[f"{FN}-H"] = act_and_clear("Back")
    kt[f"{FN}-X"] = act_and_clear("Ctrl-X")
    kt[f"{FN}-C"] = act_and_clear("Ctrl-C")
    kt[f"{FN}-V"] = act_and_clear("Ctrl-V")
    kt[f"{FN}-G"] = act_and_clear("Escape")

    # その他
    kt[f"{FN}-A"] = "Ctrl-A"
    kt[f"{FN}-Z"] = "Ctrl-Z"
    kt[f"{FN}-F"] = toggle_mark
    kt[f"{FN}-B"] = "Space"
    kt[f"{FN}-Return"] = "Space", "Return"   # 高速変換対応

    # ---- Esc 単体でも mark set を解除 ---------------------------------
    kt["Escape"] = act_and_clear("Escape")
