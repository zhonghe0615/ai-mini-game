# 高街雪夜

原创的第三人称 3D 开放街区小游戏，圣诞夜场景，中文界面。灵感来自深圳万象天地的街区格局。这是非官方的原创作品，布局是示意，并非实测 1:1；店名和人物均为虚构。

![合影](docs/group.jpg)

## 运行

纯静态网页，无需构建。直接用浏览器打开 `game/index.html`，或者：

```bash
cd sz-mixc-xmas/game && python3 -m http.server 8000
```

再打开 http://localhost:8000 。部署为静态网站时，根目录填 `sz-mixc-xmas`，发布目录填 `game`，构建命令留空。

## 玩法

在街上找四个人聊聊，帮他们完成任务：给老周找回八枚灯芯、替阿梨送热橙茶、和阿驰环街赛车、帮小满找小狗。可以步行，也可以开车或骑小电驴。

## 文件

- `game/index.html`：整个游戏，自写 WebGL2 引擎，无外部库（字体来自 Google Fonts）。
- `game/chars.js`：角色网格数据，由下面的脚本生成。
- `tools/sculpt.py`：用距离场雕刻其他角色和小狗，会重写整个 `chars.js`。
- `tools/hero.py`、`tools/export_hero.py`：用 Blender 5.3 制作主角，再减面、绑骨，写进 `chars.js`。
- `tools/play.py`、`tools/shot.py`：自动跑任务和截图。

重新生成角色（在 `tools/` 目录里，`sculpt.py` 需要 numpy 和 scikit-image，测试需要 playwright）：

```bash
python sculpt.py
mkdir -p ../renders
blender -b --factory-startup -P hero.py -- ../renders
blender -b ../renders/hero.blend -P export_hero.py
python play.py
```
