<div align="center">
  <img src="docs/screenshots/logo.png" alt="ExamDrill Logo" width="84" />

  <h1>ExamDrill（刷题匠增强版）</h1>

  <p>
    <strong>开箱即用的 Windows 期末刷题与模拟考试桌面工具</strong><br />
    支持 <b>单选 · 多选 · 判断 · 填空</b> 四大题型 ｜ 全覆盖抽卷 ｜ 智能容错判题 ｜ 双主题现代 UI
  </p>

  <p>
    <a href="https://github.com/A1rLn/exam-drill/releases/latest">
      <img src="https://img.shields.io/github/v/release/A1rLn/exam-drill?style=flat-square&color=4F46E5&label=Latest%20Release" alt="Latest Release" />
    </a>
    <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11%20x64-2563EB?style=flat-square" alt="Windows 10/11" />
    <img src="https://img.shields.io/badge/Python-3.12%20%7C%20PySide6-6366F1?style=flat-square" alt="Python 3.12 & PySide6" />
    <img src="https://img.shields.io/badge/License-MIT-10B981?style=flat-square" alt="MIT License" />
  </p>

  <p>
    <a href="#-核心特性">核心特性</a> ·
    <a href="#-界面预览">界面预览</a> ·
    <a href="#-30-秒快速上手">快速上手</a> ·
    <a href="#-快捷键一览">快捷键</a> ·
    <a href="#-支持的题库格式">题库格式</a> ·
    <a href="#-本地运行测试与打包">本地构建</a>
  </p>

  <br />

  <img src="docs/screenshots/readme-practice-light.png" alt="ExamDrill 浅色练习界面预览" width="92%" />
</div>

---

## ✨ 核心特性

- **四类题型全覆盖** — 原生支持 **单选题 / 多选题 / 判断题 / 填空题**，可单独切换「只练单选 / 只练多选 / 只练判断 / 只练填空」，也可整库混练。
- **填空题智能容错判题** — 支持单空/多空顺序作答、同一空多个等效答案（` / ` 分隔），自动忽略大小写、全半角与多余空格，同时保留 `TCP/IP`、`C/S`、`10Mb/s` 等原义斜杠不被误拆。
- **一轮 100% 全覆盖模拟考试** — 自定义各题型每卷题量与分值，系统自动计算覆盖全库所需最少张数并抽成一轮试卷（A/B/C… 卷）；考试期间不透露对错，交卷后自动评分、分题型统计并同步错题本。
- **双击即刷 · 同目录自动导入** — 打包为免安装单文件 `PaperDrill.exe`（约 37 MB，内含 Qt 运行库）。将题库文件放到 `.exe` 同目录下，首次打开自动识别导入，并自动按题库实际题型适配模拟卷配额（没有的题型归零、有填空题自动开启）。
- **「答完自动下一题」双模式开关** — 练习页与模拟考试作答页均提供独立开关：练习页答对约 `0.7s` / 答错约 `1.4s` 自动翻题；考试页单选/判断选完自动跳题，关闭则完全手动控制。
- **完整键盘流（主键盘 + 小键盘）** — 支持 `↑ / ↓` 高亮切换选项或空位、`Enter / 小键盘 Enter` 顺次跳空/提交/翻题、`← / →` 翻题（填空框内仅在光标到达首尾时翻题）。
- **晨雾靛蓝 / 静夜星靛双主题** — 高对比度现代卡片式 UI，支持浅色 / 深色 / 跟随系统三档实时切换，高 DPI 缩放清晰不裁切。
- **进度自动保留与错题本** — 每答一题即时原子落盘；按题目内容指纹记忆进度、位置与题库删减，改名、换目录、增删题目不丢进度；答错自动进入错题本，答对自动移出。

---

## 📸 界面预览

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/readme-practice-light.png" alt="浅色练习页（晨雾靛蓝）" /><br />
      <sub><b>浅色练习页（晨雾靛蓝）</b> — 实时判题、解析、进度环与题目导览</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/readme-practice-dark.png" alt="深色练习页（静夜星靛）" /><br />
      <sub><b>深色练习页（静夜星靛）</b> — 护眼配色与清晰的键盘焦点高亮</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/readme-blank-light.png" alt="多空填空题逐空判题" /><br />
      <sub><b>多空填空题</b> — 回车顺次跳空、提交后逐空标绿/标红并给出参考答案</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/readme-exam-setup.png" alt="模拟考试配置页" /><br />
      <sub><b>模拟考试配置</b> — 四列题型蓝图、一轮 100% 覆盖校验与试卷明细表</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/readme-exam-run.png" alt="模拟考试作答页" /><br />
      <sub><b>模拟考试作答</b> — 左侧 5 列题号导航 + 顶栏「答完自动下一题」开关</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/readme-library.png" alt="题库资料与历史题库管理" /><br />
      <sub><b>题库资料管理</b> — 题型构成统计、导入、扫描文件夹与快速切换</sub>
    </td>
  </tr>
</table>

---

## 🚀 30 秒快速上手

1. 前往 [**Releases 页面**](https://github.com/A1rLn/exam-drill/releases/latest) 下载最新的 `PaperDrill.exe`（或完整分享压缩包）。
2. 把你的题库文件（`.xlsx` / `.docx` / `.pdf` / `.csv` / `.txt` / `.json`）**放到和 `PaperDrill.exe` 同一个文件夹里**。
3. **双击 `PaperDrill.exe`** — 无需安装 Python 或任何依赖，程序会自动扫描、导入同目录题库并配好模拟卷蓝图，直接开始刷题！

> **分享给同学/朋友**：只需把 `PaperDrill.exe` 和题库文件（如 `.xlsx`）一起打包成 zip 发给对方，对方解压双击即可直接使用，个人进度独立保存在各自电脑的 `%APPDATA%\PaperDrill\progress\` 中，互不干扰。

---

## ⌨️ 快捷键一览

| 按键 | 功能说明 |
| --- | --- |
| `1~8` / `A~H` | 直接选择对应选项（单选/判断点选即判，多选切换勾选） |
| `↑` / `↓`（含小键盘） | 在选项或判断题正误间高亮切换；在填空题各空位间循环切换 |
| `Space` | 在多选题中勾选/取消当前高亮选项 |
| `Enter`（含小键盘） | 填空题：跳下一空 → 提交 / 下一题；选择/判断：确认选项 / 提交多选 / 进入下一题 |
| `←` / `→`（含小键盘） | 切换上一题 / 下一题（填空框内光标在首尾或只读时翻题） |
| `Ctrl + O` | 导入新题库（也支持直接把题库文件拖入窗口） |
| `Ctrl + B` | 打开「选择题库」，切换最近使用或同目录收录的多个题库 |
| `Ctrl + W` | 打开错题本 |
| `Ctrl + P` | 打开进度管理 |
| `F5` | 按当前蓝图生成一轮全覆盖试卷 |
| `F9` | 模拟考试交卷并评分 |
| `F1` | 打开使用说明 |

---

## 📄 支持的题库格式

| 格式 | 说明 |
| --- | --- |
| `.xlsx` / `.xlsm` | **推荐**。支持多工作表自动合并；标准列头：`题型 \| 题目标题 \| 选项A…选项H \| 解析 \| 答案` |
| `.docx` / `.docm` | 支持段落型与表格型；自动跳过「简答 / 计算 / 案例」等主观题章节 |
| `.pdf` | 读取文字层解析（扫描图片版 PDF 需先 OCR） |
| `.csv` / `.txt` / `.json` | 自动识别 UTF-8 / UTF-16 / GBK 与常见分隔符 |

<details>
<summary><b>展开查看 Word 段落型题库写法示例（含填空题与等效答案）</b></summary>

```text
第一部分：单选题
1. HTTP 协议默认使用的端口号是（ ）。
A. UDP 25
B. TCP 25
C. UDP 80
D. TCP 80
【答案】 D. TCP 80

第二部分：判断题
1. TCP 三次握手用于可靠地建立全双工连接。
【答案】 ✓ 正确

第三部分：填空题
1. Internet 采用的核心协议簇是（ ），其前身是（ ）。
【答案】 TCP/IP；ARPANET

2. 在 TCP/IP 协议簇中，UDP 协议工作在（ ）。
【答案】 传输层 / 运输层 / 传输层协议

第四部分：简答题   ← 自动跳过，不导入主观题
...
```

- 多空之间用中英文分号 `；` / `;` 分隔（若题干空位数一致，也兼容顿号 `、`）。
- 同一空的多个等效答案用**带空格的斜杠** ` / ` 分隔，无空格的 `TCP/IP`、`C/S`、`10Mb/s` 会原样保留。

</details>

---

## 🛠️ 本地运行、测试与打包

> 环境要求：**Windows 10/11 x64**、**Python 3.10–3.12**

```powershell
# 1. 创建虚拟环境并安装依赖
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt -r requirements-dev.txt

# 2. 从源码快速启动
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m paperdrill

# 3. 运行单元测试（无头 offscreen 模式）
$env:QT_QPA_PLATFORM = "offscreen"
$env:QT_QPA_FONTDIR = "C:\Windows\Fonts"
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"

# 4. 打包单文件 exe（产物位于 dist\PaperDrill.exe）
powershell -ExecutionPolicy Bypass -File build_exe.ps1
```

也可以加 `-SkipTests` 加快重打包，或加 `-Portable` 生成启动更快的便携文件夹版。

---

## 🙏 致谢与开源协议

本项目基于开源项目 **[Bare-foot-Immortal/paper-drill](https://github.com/Bare-foot-Immortal/paper-drill)**（刷题匠，MIT License）二次开发与持续维护，遵循相同的 **[MIT License](LICENSE)** 开源协议。

相对上游原版的主要增强：
- 新增 **填空题（`QType.BLANK`）** 全链路支持（解析、智能容错判题、独立练习、错题本、4 列组卷与考试评分）；
- 视觉重设计为 **晨雾靛蓝 / 静夜星靛** 高对比度双主题 UI；
- 修复 Word 单选答案附带正文且含“对/是/错/否”等字样时的误判/漏题问题；
- 新增 **启动自动扫描导入同目录题库** 与 **模拟卷配额自动适配**；
- 新增练习与模拟考试 **「答完自动下一题」** 开关，并全面修复填空回车与小键盘方向键导航。

<div align="center">
  <br />
  <sub>如果这个小工具帮到了你的期末复习，欢迎点个 ⭐ Star 或分享给需要的同学！</sub>
</div>
