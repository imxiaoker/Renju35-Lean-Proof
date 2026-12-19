# 15×15有禁手五子棋黑先35手内必胜的Lean 4形式化证明

Peixu Yan (School of Big Data, Jiangxi Institute of Fashion Technology, China)<br>
Haoyu Pan (Yuquan College, University of Chinese Academy of Sciences, China)

两位作者贡献相同，均为第一作者。

[中文预印本](https://github.com/imxiaoker/Renju35-Lean-Proof/releases/download/v1.0.0/Renju35-ZH.pdf)和[英文预印本](https://github.com/imxiaoker/Renju35-Lean-Proof/releases/download/v1.0.0/Renju35-EN.pdf)的日期均为2026年12月18日。

黑棋首手下在天元H8，此后不加开局限制。双方不换色、不停着，黑棋受禁手规则约束。我们用Lean 4证明，无论白棋如何应对，黑棋都有一套只看当前盘面的策略，能在第35手或之前以五连获胜。据我们所知，这项工作给出了35手上界的首个公开严格证明和首个公开形式化证明。

双方每落一子算一手，第35手是黑棋的第18子。黑棋能否保证更早获胜，仍是一个未解决的问题。

## 核验方式

[形式化定理](proof/Upper.lean)和[证明工程](proof/README.md#复现)收录在`proof`目录。构建需要Lean 4.36.0、Lake和Python 3.10或更高版本。35卷证书的原生计算依赖Lean编译器和运行环境。另有[独立的C++复验程序](proof/verification/README.md#离线重放)，可用来重放棋谱。

要复核论文中的数值，请先用根目录的[SHA256SUMS](SHA256SUMS)核对文件，再进入`paper`目录运行以下命令。

```sh
python examples.py
python check_roots.py
```

第一条命令检查论文中的禁手判定和实战变化。第二条核对全部224个白棋首应，逐一检查49,728种白2和白4的组合，并验证7,770条代表棋序。运行时请勿使用`-O`，否则Python会跳过断言检查。脚本与数据表的对应关系见[数值复核说明](paper/README.md)。

## 棋谱与证明

Haoyu Pan通过计算机搜索得到[H8证明谱v80](https://github.com/pphy96826-coder/Renju/tree/f19fe9375dfe5fbef5b61722b6fccf0f656913cc)。Peixu Yan将棋谱重新编码为35卷证书，完成Lean形式化和独立的C++复核。仓库收录了[形式化项目v1.1.0](https://github.com/imxiaoker/renju-15x15-proof/releases/tag/v1.1.0)的源码和验证记录。棋谱数据沿用CC BY 4.0许可，转换过程见[数据来源说明](proof/data/PROVENANCE.md)。

两位作者使用AI工具协助编写搜索程序和Lean形式化代码，包括优化算法效率和复用搜索子树，也用这些工具润色了论文。两位作者核对了全部内容并对其负责。

## A Lean 4 Proof That Black Wins 15 × 15 Renju Within 35 Plies

Peixu Yan and Haoyu Pan contributed equally. Both the [English preprint](https://github.com/imxiaoker/Renju35-Lean-Proof/releases/download/v1.0.0/Renju35-EN.pdf) and the [Chinese preprint](https://github.com/imxiaoker/Renju35-Lean-Proof/releases/download/v1.0.0/Renju35-ZH.pdf) are dated 18 December 2026.

Black opens at H8 and plays under the Renju forbidden-move rules. There are no further opening restrictions, swaps or passes. We prove in Lean 4 that a single strategy based only on the current board forces an exact five for Black by ply 35 against every legal White defence. To our knowledge, this work provides the first publicly available rigorous proof of the 35-ply bound and the first publicly available formal proof of that bound.

Each stone counts as one ply, so ply 35 is Black’s eighteenth move. Whether Black can force a win sooner remains open.

### Checking the proof

The [theorem statements](proof/Upper.lean) and [build instructions](proof/README.en.md#reproduction) are in `proof`. The build uses Lean 4.36.0, Lake and Python 3.10 or later. Native evaluation of the 35 certificate books relies on the Lean compiler and runtime. A separate [C++ checker](proof/verification/README.en.md#offline-replay) replays the strategy independently.

To reproduce the numerical results, verify the files against [SHA256SUMS](SHA256SUMS). In `paper`, run `python examples.py` and `python check_roots.py` with assertions enabled. The first script checks the examples. The second covers all 224 first replies by White, checks 49,728 ordered pairs of White moves and verifies 7,770 representative four-ply histories. See the [notes on the scripts and data](paper/README.md#numerical-checks).

### Strategy and certificates

Haoyu Pan found the H8 v80 strategy by computer search. Peixu Yan converted the data into 35 certificate books, formalized the proof in Lean and checked the strategy independently in C++. The [data provenance](proof/data/PROVENANCE.en.md) describes the conversion and the CC BY 4.0 license for the strategy data.

The authors used AI tools to help write the search and Lean code, optimize the algorithms, reuse search subtrees and edit the prose. Both authors checked the work and take responsibility for it.
