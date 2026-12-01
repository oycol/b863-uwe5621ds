# B863AV3.1-M2 · UWE5621DS

Armbian `6.18.64-ophub`，设备树型号 `SKYWORTH E900V22C`。Wi-Fi 和蓝牙共用 Port B SDIO。其他板型或内核版本未经验证。

## 启动与 Wi-Fi

- `dts/portb.dtb`：现机 `/boot/b863-portb/portb.dtb` 原件。`portb.dts` 是该文件的反编译结果，不是手写源码。DTC 1.7.2 回编后再次反编译，树内容一致；二进制布局不保证一致。
- `upstream/`：可编辑的[上游板级 DTS 与 TDMA overlay](https://github.com/unifreq/linux-6.18.y/commit/75badf62cc0461d92170dfb06e3618a5e371ba3e)，保留原文件头；构建依赖上游内核树。该提交用于定位板级实现，不是现机内核完整构建提交的证明。
- `boot/uEnv.fragment`：实际使用的 Image、initrd、DTB 路径，不是完整启动配置。`boot/wireless.config` 是运行内核的配置摘录。对应版本的[内核发布包](https://github.com/ophub/kernel/releases/download/kernel_stable/6.18.64.tar.gz)；现机文件指纹见 `boot/SHA256SUMS`。
- `systemd/b863-portb-wifi.service`：现机单元。等待 `ffe05000.mmc:slot@1` 出现，加载 `uwe5621_bsp_sdio sdio_host=ffe05000.mmc:slot@1 irq_type=1`，再加载 `sprdwl_ng`。slot 0 为 SD 卡，slot 1 为 Wi-Fi；中断使用 DAT1。

## 蓝牙

内核传输驱动：[sprdbt_tty](https://github.com/unifreq/linux-6.18.y/tree/75badf62cc0461d92170dfb06e3618a5e371ba3e/drivers/net/wireless/uwe5622/tty-sdio)。用户态工具：[Armbian arm64 hciattach_opi](https://raw.githubusercontent.com/armbian/build/3ef176fceffe8d28fbe9b002992bfe457db4a977/packages/blobs/bt/hciattach/hciattach_opi_arm64)。原工具硬编码 `/sys/class/addr_mgt/addr_bt`，本板没有该节点，读取时会崩溃。脚本仅替换文件路径，校验输入 SHA-256，拒绝覆盖已有文件。

```sh
python3 bluetooth/patch-attach.py hciattach_opi_arm64 hciattach-board --address-file /run/uwe-bt/mac
```

地址文件应由 root 管理，内容为 `XX:XX:XX:XX:XX:XX` 格式的有效本机蓝牙地址。保持地址稳定；仓库不附设备地址或配对密钥。使用与本板匹配的 `bt_configure_pskey.ini` 和 `bt_configure_rf.ini`，不替换 Wi-Fi 固件或射频校准数据。

1. 加载 `sprdbt_tty`、`hci_uart`，确认 `/dev/ttyBT0`。用 `rfkill list` 定位并单独解除 mtty 的蓝牙阻止，不操作 WLAN。
2. 运行 `./hciattach-board -n -s 1500000 /dev/ttyBT0 sprd`，保持进程运行。出现 `hci0` 后单独检查并解除它自身的 soft block。
3. `btmgmt -i 0 le on`、`btmgmt -i 0 power on`、`btmgmt -i 0 find -l` 验证广播。BlueZ 数字确认配对使用 `DisplayYesNo` agent。

现机验证：BLE 收包；BR/EDR 数字确认配对，BlueZ 回读 `Paired: yes`、`Bonded: yes`。未验证冷启动自动恢复、Home Assistant 接入或网络代理。不要用循环卸载/加载 `sprdbt_tty` 恢复控制器：本内核曾出现重复 notifier 注册及残留 rfkill 节点。
