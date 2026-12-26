# 上游来源

上游为 [hungphamwp/bo-anh-dien-anh-ai](https://github.com/hungphamwp/bo-anh-dien-anh-ai/tree/27e33d45b984cadb219c4f3f788f2cf903fe5441)，固定提交 27e33d45b984cadb219c4f3f788f2cf903fe5441。版权归 HPB Media，保留 [上游 MIT 许可原文](vendor/bo-anh-dien-anh-ai/LICENSE)。该许可说明仅适用于相应上游材料。

vendor/bo-anh-dien-anh-ai 内的 LICENSE、config/*.json、scripts/ve.mjs、scripts/chuan-bi-mat.sh 和 scripts/soi.sh 原样保留。direct.py 读取原始场景配置，在临时目录内生成 nhan-vat.json 与 bo-canh.json，逐镜运行原版 ve.mjs portrait 镜头代号 --chi-in。随后修正末图职责、画幅及特定镜头的写实限制。传 --trace 对照 trace.upstream 与 prompt。

白域的导出入口不接触浏览器。上游 ve.mjs 不带 --chi-in 会走独立的 Muse 联网流程，涉及外部服务和人像上传。本版没有调用或验证该流程。上游裁图和拼版脚本依赖 Bash、FFmpeg，使用固定输出文件名，非导出所需，未由白域入口自动执行。
