# Rooftop 3v3

原创3D街头篮球小游戏，纯静态网页，无需构建。Render 静态网站的Root Directory 填 `rooftop_3v3`，Publish Directory 填 `public`，构建命令留空。

本地运行：`cd rooftop_3v3/public && python3 -m http.server 8000`，再打开 http://localhost:8000 。

球员名字是改了一个字的搞笑版，数据来自 Basketball-Reference（2026-12-24）。球衣号码来自维基百科各队名单（2026-12-29）。速度和敏捷由 NBA 官方的场上跑动追踪（2023-24 至 2026-27 赛季）和选秀体测换算，数据取自 [sportsdataverse/hoopR-nba-stats-data](https://github.com/sportsdataverse/hoopR-nba-stats-data)（CC BY 4.0，2026-12-30）；没参加体测的球员按身高、体重和突破次数回归估算，游戏里的差距比现实放大。跳投、拍球和站姿使用 CMU Graphics Lab Motion Capture Database（mocap.cs.cmu.edu）的数据。与任何联盟、球队或其他游戏无关。

球员身体和头部以 Blender 官方的 Human Base Meshes 1.4.1（写实男性身体，作者 Dan Ulrich，CC0 公共领域）为底模改制，球衣、短裤、球鞋和头发是自己做的，脚本在 `tools/player/`。
