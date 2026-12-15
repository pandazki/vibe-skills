# 一行从发现到验收

先[走](walk.md)一遍真实任务，记录能成功的路径、遇到困难的分支和原有恢复方式。用户只要看现状就停在这里。

以「搜索不到书后恢复书目」为例，看一行怎样走完一圈。完整可运行的数据、实拍媒体和网页在仓库的 examples/bookshop/。skill 单独安装时，可以照下面的顺序在自己的项目里建新数据。

1. **定。** 这次只改清除动作，用 init 加 `--scale component` 建主表。登记 index 清单项，新建一个 open 条目，填稳定 ID、case 和 revision。亲手操作对象的空搜索状态：清除搜索词以后，列表恢复，焦点回到输入框。在 takeNotes 里记素材、位置、观察和实拍，在条目的 takeNote 里引用它。
2. **量。** 在目标宿主截改前的图，记 captureOrigin、before 和 alignment.before。这一行要验键盘和时序，所以另存 videoBefore。
3. **改。** 写本地的取舍和一条能被实测推翻的预测，运行 brief。这时还不该有改后媒体或验收结论。然后动手改。
4. **评。** 实拍同一个场景，记 after、alignment.after 和 verdict，把条目标为 implemented，涉及时间的补 video。协调者复核以后填 acceptance，标为 accepted。原样保留的行写清对象如何支持保留，不需要改前回执。
5. **故事。** 从真实入口跑最终故事，记结果和证据。render 生成网页供查看，finish 检查当前修订的记录。

字段形状见[一行，走一圈](take-note.md)和[主表与走查网页](ledger.md)。书店示例是对一个已知补丁的复演；新修订的回执证明不了旧修订当时的执行顺序。
