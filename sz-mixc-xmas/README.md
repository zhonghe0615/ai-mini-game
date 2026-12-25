# 高街雪夜

第三人称 3D 开放街区小游戏，圣诞夜场景，中文界面。灵感来自深圳万象天地的街区格局。这是非官方、非盈利的个人作品，布局是示意，并非实测 1:1；除华为、优衣库外，店名和人物均为虚构。华为、优衣库的名称和标志归各自公司所有，与本项目没有合作关系。

![合影](docs/group.jpg)

## 运行

纯静态网页，无需构建。直接用浏览器打开 `game/index.html`，或者：

```bash
cd sz-mixc-xmas/game && python3 -m http.server 8000
```

再打开 http://localhost:8000 。部署为静态网站时，根目录填 `sz-mixc-xmas`，构建命令填 `sh build.sh`，发布目录填 `dist`：首页是新街区，原版在 `/quest.html`。

## 新街区（`game/street.html`）

![点亮的圣诞树](docs/tree.jpg)

按真实建筑轮廓重做的街区：华为、优衣库、六层商场、两条过街桥和三层餐饮楼都能走进去，共 109 间店。

- 走到圣诞树旁按 E 点灯或关灯，点灯时放约 10 秒《Jingle Bells》（1857 年，公有领域，自编）。
- 走到华为店前的亮圈里按 F 敬礼，配约 5 秒原创号角曲。
- 建筑轮廓和高度 © OpenStreetMap 贡献者，按 ODbL 许可使用（`reference/site.json`）。

`game/street.js`（约 14 MB）由脚本生成，不在仓库里。本地第一次运行前先执行 `python3 tools/highstreet.py`。改了 `index.html` 后再执行 `python3 tools/make_street_page.py`。测试：`python tools/play_street.py`。加 `--public` 会生成不带品牌标志的版本。

## 玩法（原版 `game/index.html`）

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
