# 一行从发现到验收

以“搜索不到书后恢复书目”演示一次真实的局部修改。完整可运行数据、实拍媒体和网页在仓库的 examples/bookshop/。若 skill 单独安装，可以按下面的顺序在自己的项目建立新数据。

1. 这次只改清除动作，用 init 加 `--scale component` 建主表。登记 index 清单项，并新建一个 open 条目，填写稳定 ID、case 和 revision。
2. 操作真实参考的空搜索状态：清除词后，列表恢复，焦点回输入框。在 takeNotes 中记录素材、位置、观察和实拍；在该条目的 takeNote 中引用它，写本地的转译与可被反驳的预期。
3. 从目标宿主采改前截图。记录 captureOrigin、before、alignment.before；验证键盘和时序时保存 videoBefore。运行 brief。此时不应有改后媒体或验收结论。
4. 执行修改，实拍相同场景，记下 after、alignment.after、verdict 等，将条目标为 implemented；若涉及时间也补 video。协调者复核后填 acceptance 并标记 accepted。原样保留行按参考协议解释取舍，可无需改前凭据。
5. 从真实入口跑最终故事，记录结果和证据。render 提供网页供查看；finish 检查当前修订的记录。

字段形状见[参考协议](take-note.md)和[台账说明](ledger.md)。本地书店例演示的是对已知补丁的一次复演；产生的新修订不能为旧修订追认当时的执行顺序。
