# UC Berkeley EECS 126：Probability and Random Processes

本目录整理了 Berkeley EECS 126 的公开课程资料。你记得的“有编程作业”的版本确实存在：**Fall 2020 官方课程页**公开了 14 份作业、11 个 labs、讨论课、考试和课程笔记；我将它作为主版本保存。另附 **Spring 2026** 的更新版材料，便于对照新版课程结构。

## 目录

- `01_Fall2020_notes/`：Fall 2020 课程专题笔记，包括收敛、Markov chains、可逆性、CTMC、随机图、信息论、假设检验、投影、Kalman filter 和 HMM。
- `02_Fall2020_homework/`：14 份作业题目。
- `03_Fall2020_labs/`：lab00–lab10 的公开 starter code/实验文件，已解压；原始压缩包已删除以节省空间。
- `04_Fall2020_discussions_and_exams/`：14 份讨论课材料和三份考试题。
- `05_Spring2026_updated_materials/`：Spring 2026 的专题笔记、12 份作业和 6 个新版编程实验，实验文件已解压。
- `06_solutions/`：Fall 2020 三份考试参考答案。课程页面列出了作业和 lab 解答链接，但历史文件目前返回 404；Spring 2026 解答链接返回 403，无法直接下载。

## 推荐学习路径

1. 先补齐 CS 70 / Stat 134 水平的基础：条件概率、独立性、随机变量、期望和常见分布。
2. 按顺序学习随机变量与变换、MGF/特征函数、Markov/Chebyshev/Chernoff 不等式、LLN/CLT。
3. 学习信息论、离散时间 Markov chain、平稳性和可逆性，再进入 Bernoulli/Poisson process 与 continuous-time Markov chain。
4. 最后学习随机图、MLE/MAP、假设检验、最小均方估计、联合高斯、Kalman filter 和 HMM。
5. 每周采用“笔记 → 作业 → lab → 讨论课”的顺序。编程实验建议使用 Python/Jupyter，并自行重写关键模拟，不要只运行 starter code。

## 版本选择

- 想复现你记忆中的课程：从 `Fall2020` 开始，尤其是 `03_Fall2020_labs/`。
- 想看更新后的组织方式：使用 `Spring2026`；新版公开页面仍包含专题笔记、作业和 labs，但作业命名、内容和课程安排可能已经变化。

## 官方来源

- [Berkeley EECS 126 Fall 2020 课程主页](https://www-inst.eecs.berkeley.edu/~ee126/fa20/)
- [Fall 2020 内容页](https://www-inst.eecs.berkeley.edu/~ee126/fa20/content.html)
- [Berkeley EECS 126 Spring 2026 课程主页](https://www-inst.eecs.berkeley.edu/~ee126/sp26/)
- [Spring 2026 内容页](https://www-inst.eecs.berkeley.edu/~ee126/sp26/content/)
- [Berkeley 课程目录说明](https://www2.eecs.berkeley.edu/Courses/EECS126/)
- [HKN EE 126 课程指南](https://hkn.eecs.berkeley.edu/courseguides/EE/126)

## 课程概览

课程核心是概率基础与随机过程，覆盖条件概率、随机变量、随机向量、LLN/CLT、估计与检测、Markov chains、Poisson process、continuous-time Markov chains，以及通信、控制、机器学习中的应用。先修通常是 CS 70/Stat 134 水平的概率和线性代数。

## 版权与学术诚信

文件均来自 Berkeley 公开课程页面，仅用于个人学习。`02` 和 `03` 中是题目与 starter code，不含本地保存的答案；请先独立完成作业和实验，再通过官方页面查看解答或自测材料。
