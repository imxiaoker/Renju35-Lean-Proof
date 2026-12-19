# 数值复核

在本目录中使用Python 3.10或更高版本运行下列命令。两个脚本只使用标准库，无需联网。请勿加`-O`，否则Python会跳过断言检查。

```sh
python examples.py
python check_roots.py
```

`examples.py`复核图2和图3中的禁手判定、第3.4节的H12变化以及图7至图11的实战变化，并检查17条最长前缀。脚本读取F11、G15和H12的二进制棋谱。

`check_roots.py`核对35份棋谱的摘要，展开224个白棋首应对应的49,728种组合，并与[原始路线表](data/All-v80.csv)逐条比对。[首应表](data/root-witnesses.csv)每行对应一个白2代表，[四手棋序表](data/branch-witnesses.csv)每行对应一条代表棋序，共7,770条。给脚本加上`--csv`会重写相应的表格，建议在副本中运行。

论文第12节还介绍了排版和重绘棋图的步骤。表6列出的`boards.py`和`speccode.py`用于生成排版文件，与论文的排版源码一同保留在作者本地。复核上述数值无需这两个脚本。

棋谱来自Haoyu Pan的[H8证明谱v80](https://github.com/pphy96826-coder/Renju/tree/f19fe9375dfe5fbef5b61722b6fccf0f656913cc)，沿用[CC BY 4.0许可](data/CC-BY-4.0.txt)。Peixu Yan按开局重新分组、改写地址并去除原手数标注，详见[数据来源说明](../proof/data/PROVENANCE.md)。

## Numerical checks

Run the two commands above from this directory with Python 3.10 or later. Both scripts use only the standard library. Leave assertions enabled.

`examples.py` checks the foul rulings in Figures 2 and 3, the H12 line in Section 3.4, the examples in Figures 7 through 11 and the 17 longest prefixes.

`check_roots.py` checks the digests of the 35 books and compares 49,728 ordered pairs of White moves against the [original table](data/All-v80.csv). The [first-reply table](data/root-witnesses.csv) gives one row per representative White reply. The [four-ply table](data/branch-witnesses.csv) covers 7,770 representative histories. The `--csv` option overwrites the corresponding tables, so use it in a working copy.

Section 12 also describes the typesetting and figure generation steps. The authors keep the two typesetting scripts listed in Table 6, `boards.py` and `speccode.py`, with the private paper sources. The numerical checks run without them.

The strategy data come from Haoyu Pan’s H8 v80 book under [CC BY 4.0](data/CC-BY-4.0.txt). The [provenance record](../proof/data/PROVENANCE.en.md) describes how Peixu Yan regrouped the records, rewrote the addresses and removed the original ply counts.
