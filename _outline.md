### [第 1 部]{.part-number} 先看清它在做什么 {.unnumbered .outline-part}

::: {.outline}
1. [一个会接话的函数](chapters/01.md)  
   <small>模型是一个输入文字、输出“下一个字的概率”的函数；代码与参数两样东西；反复调用就写出一段话；在自己电脑上运行全书使用的小模型</small>
2. [数出来的语言模型](chapters/02.md)  
   <small>用哈希表统计“什么后面常跟什么”；概率与条件概率；按概率抽取；只看前一个字为什么不够，看得更远为什么存不下</small>
3. [文字怎样变成编号](chapters/03.md)  
   <small>token、词表与编号；按字、按词、按字节的得失；BPE 怎样从文字里找出常用组合；模型为什么数不清字母</small>
:::

### [第 2 部]{.part-number} 让程序自己找参数 {.unnumbered .outline-part}

::: {.outline}
4. [从写规则到调参数](chapters/04.md)  
   <small>把规则写成带参数的公式；用一个数衡量错得多离谱；挪动参数让这个数变小，这就是训练</small>
5. [沿着坡往下走](chapters/05.md)  
   <small>坡度就是“挪一点点，结果变多少”；梯度下降；步子太大会怎样；参数很多时逐个试探为什么行不通</small>
6. [一次算清所有坡度](chapters/06.md)  
   <small>把计算记成一张图；每一步只管自己的坡度，再逐段相乘；一百行以内的自动求导</small>
7. [把简单的函数叠起来](chapters/07.md)  
   <small>一层神经元就是一次矩阵乘法；只有乘加，叠多少层都是一条直线；加一个 if，折线就能逼近任意形状</small>
:::

### [第 3 部]{.part-number} 用数字表示意思 {.unnumbered .outline-part}

::: {.outline}
8. [一个字是一排数字](chapters/08.md)  
   <small>编号的大小没有意义；给每个字一行可以调整的数字；点积怎样衡量方向是否一致；训练之后哪些字靠在了一起</small>
9. [从分数到概率](chapters/09.md)  
   <small>softmax 把任意分数变成概率；对数与交叉熵；把第 2 章的统计表重新“训练”出来</small>
:::

### [第 4 部]{.part-number} 搭出 Transformer {.unnumbered .outline-part}

::: {.outline}
10. [注意力：回头看前面的字](chapters/10.md)  
   <small>从精确匹配的字典到按相似程度取值；查询、键、值；用手算完一次注意力；不能偷看后面的字</small>
11. [位置：让模型知道先后](chapters/11.md)  
   <small>打乱顺序，注意力的结果不变；给每个位置一行数字；旋转位置编码只看相对距离</small>
12. [一层里的其他零件](chapters/12.md)  
   <small>多个头各看各的；前馈网络逐字加工；残差连接保留原文；归一化控制数值大小</small>
13. [从编号到概率：走完整条路](chapters/13.md)  
   <small>把零件拼成完整的模型；跟着一句话记下每一步的形状；逐项数清 110976 个参数</small>
:::

### [第 5 部]{.part-number} 训练它，使用它 {.unnumbered .outline-part}

::: {.outline}
14. [把随机数训练成模型](chapters/14.md)  
   <small>一批文字怎样变成几百道题；训练循环的四行代码；Adam 与学习率；考试损失和死记硬背</small>
15. [打开训练好的模型](chapters/15.md)  
   <small>看注意力头在看哪里；关掉一个头，看哪种能力消失；没见过的组合为什么会答错</small>
16. [一个字一个字地写](chapters/16.md)  
   <small>贪心与抽取；温度、top-k 与 top-p；为什么同一个问题每次回答不同；什么时候停</small>
:::

### [第 6 部]{.part-number} 从小模型到今天的大模型 {.unnumbered .outline-part}

::: {.outline}
17. [放大一百万倍](chapters/17.md)  
   <small>同一套结构换上更大的数字；参数、显存与计算量怎样估算；训练文字从哪里来；为什么越大越好用</small>
18. [从接话到回答问题](chapters/18.md)  
   <small>只会续写的模型怎样学会问答；聊天模板；用奖励代替标准答案；先想后答的模型</small>
19. [算得更快，放得更下](chapters/19.md)  
   <small>KV Cache 省掉重复计算；用更少的位数存参数；混合专家只启用一部分参数；几处改动在今天的模型里怎样组合</small>
20. [围着模型写程序](chapters/20.md)  
   <small>上下文是它唯一的工作内存；把资料放进上下文；让模型提出调用、由程序执行；智能体的循环；哪些事不该交给它</small>
:::

### [附]{.part-number} 查阅 {.unnumbered .outline-part}

::: {.outline .outline-extra}
1. [术语与符号速查](chapters/terms.md)  
   <small>正文里出现过的术语、数学符号和 Python 写法，以及各自在哪一章讲到</small>
:::
