<div style="text-align: right" align="right"><i>Peter Norvig<br>some help by Claude Code<br>December 2026</i></div>

# Advent of Code, 2016–2026: Summary

These notebooks have **my solutions** to ten years of [Advent of Code](https://adventofcode.com/) (AoC) puzzles, 2016 to 2026. (I got busy with work and life and missed  all of 2019, and stopped after 12 days in 2018, an idea that Eric Wastl adopted for 2025–26.) Overall I solved 405 of the 438 puzzles.  

All my notebooks share one set of utilities, [AdventUtils](AdventUtils.ipynb). (For the first three years I had utilities inline in the notebook;  I subsequently pulled them out into their own notebook.) I have from time to time gone back and updated some of the older notebooks to use more modern Python idioms (such as type annotations) and tools (such as `numba.jit`). In 2026 I re-ran all the notebooks on an Apple M3 Ultra Mac Studio to generate new timing data that is comparable across years. 

The cartoons are by [Gary Grady](https://garygrady.com/aoc/aoc.html).

[<img src="https://garygrady.com/aoc/2024/aoc2024_00.jpg" width=500 title="© Gary Grady, garygrady.com">](https://garygrady.com/aoc/aoc.html)

## AI versus Human Programming

Besides the notebooks I wrote, I prompted AI Large Language Models (LLMs) to have a go at it. They were mediocre in 2024, decent in 2025, and excellent in 2026. As Eric Schmidt (my once fellow grad student at Berkeley, CTO at Sun, and CEO at Google) wistfully remarked in 2026: *"I've been doing programming for 55 years. So to see something start and then end in front of your own life and you're still alive is really profound."*

Here are the details of the AI models:
- 2024: GPT-4o solved 27 of the 49 puzzles. At the time, that was impressive, but it was well below the level of a good programmer.
- 2025: Three models (Gemini 3 Pro, Claude Opus 4.5, ChatGPT 5.1 and 5.2) solved every problem. The code was more verbose, the run time was longer, and some of the code had style issues, but it was clear that the models were approaching a high level.
- 2026: Gemini Neon had no trouble solving every problem with code that was faster than the human's and roughly equal in subjective code quality.

 
## Results by year

All days but the last have two parts, so a 25-day year has 49 puzzles and a 12-day year (2025-26) has 23. All **runtimes are in milliseconds**.


| Solver | Solved | Mean time | Median time | Lines of code | Lines/puzzle | Lines/function |
|:---|---:|---:|---:|---:|---:|---:|
|**HUMAN SOLUTIONS**||||||| 
| [2016](Advent-2016.ipynb) | 49 of 49 | 1,089.9 | 2.3 | 584 | 11.9 | 5.5 |
| [2017](Advent%202017.ipynb) | 49 of 49 | 152.8 | 3.2 | 634 | 12.9 | 6.2 |
| [2018](Advent-2018.ipynb) | 24 of 49 | 369.1 | 5.2 | 281 | 11.7 | 4.8 |
| [2020](Advent-2020.ipynb) | 47 of 49 | 120.8 | 0.3 | 681 | 14.5 | 4.2 |
| [2021](Advent-2021.ipynb) | 47 of 49 | 286.2 | 4.8 | 653 | 13.9 | 5.0 |
| [2022](Advent-2022.ipynb) | 49 of 49 | 245.8 | 6.8 | 723 | 14.8 | 6.0 |
| [2023](Advent-2023.ipynb) | 45 of 49 | 196.1 | 1.8 | 771 | 17.1 | 5.8 |
| [2024](Advent-2024.ipynb) | 49 of 49 | 148.6 | 5.8 | 663 | 13.5 | 5.0 |
| [2025](Advent-2025.ipynb) | 23 of 23 | 18.5 | 0.9 | 286 | 12.4 | 5.0 |
| [2026](Advent-2026.ipynb) | 23 of 23 | 96.7 | 1.8 | 407 | 17.7 | 7.0 |
| **Total (2016—26)** | 405 of 438 | 295.5 | 2.6 | 5,683 | 14.0 | 5.4 |
| **Total (2024—26)** | 95 of 95 | 104.5 | 3.9 | 1,356 | 14.3 | 5.5 |
||||||||
|**AI SOLUTIONS**|||||||
| [2024 AI](Advent-2024-AI.ipynb) (GPT-4o) | 27 of 49 | 1,481.1 | 22.5 | 858 | 31.8 | 9.4 |
| [2025 AI](Advent-2025-AI.ipynb) (3 Models) | 23 of 23 | 66.3 | 2.8 | 1,044 | 45.4 | 15.9 |
| [2026 AI](AOC/2026/Advent-2026-AI.ipynb) (Gemini 4) | 23 of 23 | 42.8 | 1.8 | 583 | 25.3 | 19.1 |
| **Total (2024—26)** | 73 of 95 | 589.3 | 5.9 | 2,485 | 34.0 | 13.8 |

**How to read the numbers**

- **Solved** means that the notebook computes the right answer (not always on the first try).
- **Mean and Median Times** The median of three runs (in milliseconds). Times leave out reading of input files.
- **Lines of code** leave out blank lines, comments, docstrings, and the shared utilities in AdventUtils or in a notebook's Day 0. Only code that the final answers use is counted, not tests or explorations. (AdventUtils has 372 lines of code, so, amortized over 405 problems, that's an additional  0.9 lines/puzzle.)
- **Lines/function** is the average length of a function, including its `def` line. Code outside functions is not counted, and nested functions count as part of the function they are in.

**Notes**

- **2024**: GPT-4o had two tries at each puzzle, with no hints, and saw Part 2 only if it solved Part 1 with one of its two tries. 
- **2025**: The AI solution to 12.1 is correct, but it solves a harder, more general problem than the human solved, and takes about two minutes to run, so it is not counted in the mean or median time.
- **2026**: I accidentally gave Gemini access to both parts of the problem at once, so in five cases it wrote one function to solve both parts, and thus had only 1 line of code for Part 2.

## All the problems

Click a year to see its problems. Times are in milliseconds. Times and lines of code are measured as described [above](#results-by-year). A dash (—) means not solved. A blank means there is no such puzzle. The AI models were GPT-4o for 2024; Gemini 3 Pro (Days 1, 4, 7, 10), Claude Opus 4.5 (Days 2, 5, 8, 11), and ChatGPT 5.1 (Days 3, 6, 9) and 5.2 (Day 12) for 2025; and Gemini 4 Neon for 2026.

<details>
<summary><b>2016</b>: 49 of 49 solved, 584 lines of code</summary>

| Day | Title | Part 1 time | Part 2 time | Part 1 lines | Part 2 lines |
|---:|:---|---:|---:|---:|---:|
| 1 | [No Time for a Taxicab](https://adventofcode.com/2016/day/1) | 0.1 | 0.1 | 16 | 16 |
| 2 | [Bathroom Security](https://adventofcode.com/2016/day/2) | 0.2 | 0.2 | 23 | 11 |
| 3 | [Squares With Three Sides](https://adventofcode.com/2016/day/3) | 0.2 | 0.4 | 6 | 5 |
| 4 | [Security Through Obscurity](https://adventofcode.com/2016/day/4) | 3.4 | 1.1 | 12 | 9 |
| 5 | [How About a Nice Game of Chess?](https://adventofcode.com/2016/day/5) | 7,454.9 | 11,704.1 | 13 | 13 |
| 6 | [Signals and Noise](https://adventofcode.com/2016/day/6) | 0.1 | 0.1 | 6 | 5 |
| 7 | [Internet Protocol Version 7](https://adventofcode.com/2016/day/7) | 10.2 | 118.0 | 9 | 7 |
| 8 | [Two-Factor Authentication](https://adventofcode.com/2016/day/8) | 0.4 | 0.5 | 19 | 5 |
| 9 | [Explosives in Cyberspace](https://adventofcode.com/2016/day/9) | 0.1 | 1.2 | 19 | 17 |
| 10 | [Balance Bots](https://adventofcode.com/2016/day/10) | 0.3 | 0.2 | 20 | 6 |
| 11 | [Radioisotope Thermoelectric Generators](https://adventofcode.com/2016/day/11) | 109.4 | 358.5 | 32 | 3 |
| 12 | [Leonardo's Monorail](https://adventofcode.com/2016/day/12) | 99.3 | 2,789.6 | 18 | 2 |
| 13 | [A Maze of Twisty Little Cubicles](https://adventofcode.com/2016/day/13) | 0.4 | 0.2 | 9 | 13 |
| 14 | [One-Time Pad](https://adventofcode.com/2016/day/14) | 125.5 | 17,259.4 | 12 | 8 |
| 15 | [Timing is Everything](https://adventofcode.com/2016/day/15) | 35.7 | 422.7 | 11 | 2 |
| 16 | [Dragon Checksum](https://adventofcode.com/2016/day/16) | <0.1 | 1,649.9 | 14 | 2 |
| 17 | [Two Steps Forward](https://adventofcode.com/2016/day/17) | 0.1 | 42.0 | 17 | 12 |
| 18 | [Like a Rogue](https://adventofcode.com/2016/day/18) | 0.2 | 2,024.6 | 11 | 2 |
| 19 | [An Elephant Named Joseph](https://adventofcode.com/2016/day/19) | <0.1 | 343.9 | 8 | 12 |
| 20 | [Firewall Rules](https://adventofcode.com/2016/day/20) | 0.2 | 0.2 | 8 | 2 |
| 21 | [Scrambled Letters and Hash](https://adventofcode.com/2016/day/21) | 0.2 | 2,761.3 | 23 | 3 |
| 22 | [Grid Computing](https://adventofcode.com/2016/day/22) | 75.4 | 2,376.0 | 5 | 15 |
| 23 | [Safe Cracking](https://adventofcode.com/2016/day/23) | 6.4 | 2.3 | 29 | 28 |
| 24 | [Air Duct Spelunking](https://adventofcode.com/2016/day/24) | 723.0 | 2,071.7 | 14 | 5 |
| 25 | [Clock Signal](https://adventofcode.com/2016/day/25) | 832.7 |  | 27 |  |

</details>

<details>
<summary><b>2017</b>: 49 of 49 solved, 634 lines of code</summary>

| Day | Title | Part 1 time | Part 2 time | Part 1 lines | Part 2 lines |
|---:|:---|---:|---:|---:|---:|
| 1 | [Inverse Captcha](https://adventofcode.com/2017/day/1) | 0.1 | 0.1 | 6 | 4 |
| 2 | [Corruption Checksum](https://adventofcode.com/2017/day/2) | <0.1 | 0.1 | 18 | 4 |
| 3 | [Spiral Memory](https://adventofcode.com/2017/day/3) | 8.8 | 0.1 | 12 | 7 |
| 4 | [High-Entropy Passphrases](https://adventofcode.com/2017/day/4) | 0.2 | 1.5 | 5 | 3 |
| 5 | [A Maze of Twisty Trampolines, All Alike](https://adventofcode.com/2017/day/5) | 24.4 | 86.3 | 13 | 16 |
| 6 | [Memory Reallocation](https://adventofcode.com/2017/day/6) | 17.6 | 15.9 | 18 | 9 |
| 7 | [Recursive Circus](https://adventofcode.com/2017/day/7) | 0.1 | 1.5 | 12 | 18 |
| 8 | [I Heard You Like Registers](https://adventofcode.com/2017/day/8) | 0.2 | 0.2 | 11 | 10 |
| 9 | [Stream Processing](https://adventofcode.com/2017/day/9) | 0.1 | <0.1 | 14 | 3 |
| 10 | [Knot Hash](https://adventofcode.com/2017/day/10) | <0.1 | 6.2 | 17 | 24 |
| 11 | [Hex Ed](https://adventofcode.com/2017/day/11) | 0.5 | 1.1 | 12 | 9 |
| 12 | [Digital Plumber](https://adventofcode.com/2017/day/12) | <0.1 | 1.6 | 14 | 2 |
| 13 | [Packet Scanners](https://adventofcode.com/2017/day/13) | <0.1 | 987.4 | 8 | 7 |
| 14 | [Disk Defragmentation](https://adventofcode.com/2017/day/14) | 253.1 | 258.9 | 6 | 22 |
| 15 | [Dueling Generators](https://adventofcode.com/2017/day/15) | 157.2 | 273.3 | 10 | 14 |
| 16 | [Permutation Promenade](https://adventofcode.com/2017/day/16) | 3.7 | 177.0 | 13 | 6 |
| 17 | [Spinlock](https://adventofcode.com/2017/day/17) | <0.1 | 255.8 | 11 | 11 |
| 18 | [Duet](https://adventofcode.com/2017/day/18) | 0.2 | 89.8 | 19 | 31 |
| 19 | [A Series of Tubes](https://adventofcode.com/2017/day/19) | 1.5 | 1.5 | 17 | 2 |
| 20 | [Particle Swarm](https://adventofcode.com/2017/day/20) | 244.3 | 256.6 | 13 | 5 |
| 21 | [Fractal Art](https://adventofcode.com/2017/day/21) | 0.1 | 1,107.4 | 38 | 2 |
| 22 | [Sporifica Virus](https://adventofcode.com/2017/day/22) | 3.2 | 1,631.2 | 21 | 21 |
| 23 | [Coprocessor Conflagration](https://adventofcode.com/2017/day/23) | 10.1 | 88.1 | 14 | 29 |
| 24 | [Electromagnetic Moat](https://adventofcode.com/2017/day/24) | 168.6 | 736.6 | 26 | 9 |
| 25 | [The Halting Problem](https://adventofcode.com/2017/day/25) | 614.6 |  | 18 |  |

</details>

<details>
<summary><b>2018</b>: 24 of 49 solved, 281 lines of code</summary>

| Day | Title | Part 1 time | Part 2 time | Part 1 lines | Part 2 lines |
|---:|:---|---:|---:|---:|---:|
| 1 | [Chronal Calibration](https://adventofcode.com/2018/day/1) | <0.1 | 5.3 | 3 | 8 |
| 2 | [Inventory Management System](https://adventofcode.com/2018/day/2) | 0.6 | 16.0 | 5 | 7 |
| 3 | [No Matter How You Slice It](https://adventofcode.com/2018/day/3) | 2,728.7 | 2,725.1 | 10 | 7 |
| 4 | [Repose Record](https://adventofcode.com/2018/day/4) | 0.2 | 0.7 | 31 | 8 |
| 5 | [Alchemical Reduction](https://adventofcode.com/2018/day/5) | 2.6 | 76.3 | 11 | 7 |
| 6 | [Chronal Coordinates](https://adventofcode.com/2018/day/6) | 1,551.6 | 432.7 | 23 | 9 |
| 7 | [The Sum of Its Parts](https://adventofcode.com/2018/day/7) | 0.1 | 2.2 | 12 | 16 |
| 8 | [Memory Maneuver](https://adventofcode.com/2018/day/8) | 0.3 | 0.3 | 11 | 9 |
| 9 | [Marble Mania](https://adventofcode.com/2018/day/9) | 5.1 | 554.1 | 17 | 2 |
| 10 | [The Stars Align](https://adventofcode.com/2018/day/10) | 0.2 | 342.1 | 24 | 2 |
| 11 | [Chronal Charge](https://adventofcode.com/2018/day/11) | 105.1 | 302.2 | 15 | 24 |
| 12 | [Subterranean Sustainability](https://adventofcode.com/2018/day/12) | 1.1 | 6.7 | 15 | 5 |
| 13 | [Mine Cart Madness](https://adventofcode.com/2018/day/13) | — | — | — | — |
| 14–25 | *(not attempted)* | — | — | — | — |

</details>

<details>
<summary><b>2020</b>: 47 of 49 solved, 681 lines of code</summary>

| Day | Title | Part 1 time | Part 2 time | Part 1 lines | Part 2 lines |
|---:|:---|---:|---:|---:|---:|
| 1 | [Report Repair](https://adventofcode.com/2020/day/1) | <0.1 | 0.1 | 8 | 7 |
| 2 | [Password Philosophy](https://adventofcode.com/2020/day/2) | 0.1 | 0.1 | 11 | 6 |
| 3 | [Toboggan Trajectory](https://adventofcode.com/2020/day/3) | <0.1 | 0.1 | 7 | 5 |
| 4 | [Passport Processing](https://adventofcode.com/2020/day/4) | 0.1 | 0.4 | 8 | 15 |
| 5 | [Binary Boarding](https://adventofcode.com/2020/day/5) | <0.1 | <0.1 | 7 | 5 |
| 6 | [Custom Customs](https://adventofcode.com/2020/day/6) | 0.3 | 0.6 | 7 | 5 |
| 7 | [Handy Haversacks](https://adventofcode.com/2020/day/7) | 0.3 | <0.1 | 19 | 6 |
| 8 | [Handheld Halting](https://adventofcode.com/2020/day/8) | <0.1 | 3.3 | 18 | 24 |
| 9 | [Encoding Error](https://adventofcode.com/2020/day/9) | 1.3 | <0.1 | 7 | 17 |
| 10 | [Adapter Array](https://adventofcode.com/2020/day/10) | <0.1 | 0.1 | 9 | 13 |
| 11 | [Seating System](https://adventofcode.com/2020/day/11) | 914.8 | 1,498.3 | 35 | 14 |
| 12 | [Rain Risk](https://adventofcode.com/2020/day/12) | 0.2 | 0.1 | 17 | 10 |
| 13 | [Shuttle Search](https://adventofcode.com/2020/day/13) | <0.1 | <0.1 | 12 | 11 |
| 14 | [Docking Data](https://adventofcode.com/2020/day/14) | 1.0 | 27.5 | 22 | 15 |
| 15 | [Rambunctious Recitation](https://adventofcode.com/2020/day/15) | 0.1 | 888.4 | 11 | 16 |
| 16 | [Ticket Translation](https://adventofcode.com/2020/day/16) | 1.7 | 63.0 | 19 | 26 |
| 17 | [Conway Cubes](https://adventofcode.com/2020/day/17) | 6.3 | 96.3 | 34 | 3 |
| 18 | [Operation Order](https://adventofcode.com/2020/day/18) | 0.8 | 1.1 | 14 | 11 |
| 19 | [Monster Messages](https://adventofcode.com/2020/day/19) | 38.3 | 95.9 | 33 | 7 |
| 20 | [Jurassic Jigsaw](https://adventofcode.com/2020/day/20) | 0.5 | — | 18 | — |
| 21 | [Allergen Assessment](https://adventofcode.com/2020/day/21) | 0.2 | 0.2 | 24 | 5 |
| 22 | [Crab Combat](https://adventofcode.com/2020/day/22) | 0.6 | 1,007.1 | 18 | 25 |
| 23 | [Crab Cups](https://adventofcode.com/2020/day/23) | 0.1 | — | 36 | — |
| 24 | [Lobby Layout](https://adventofcode.com/2020/day/24) | 1.0 | 313.3 | 15 | 15 |
| 25 | [Combo Breaker](https://adventofcode.com/2020/day/25) | 712.2 |  | 11 |  |

</details>

<details>
<summary><b>2021</b>: 47 of 49 solved, 653 lines of code</summary>

| Day | Title | Part 1 time | Part 2 time | Part 1 lines | Part 2 lines |
|---:|:---|---:|---:|---:|---:|
| 1 | [Sonar Sweep](https://adventofcode.com/2021/day/1) | 0.1 | 0.4 | 5 | 4 |
| 2 | [Dive!](https://adventofcode.com/2021/day/2) | <0.1 | <0.1 | 9 | 8 |
| 3 | [Binary Diagnostic](https://adventofcode.com/2021/day/3) | 0.5 | 0.2 | 13 | 10 |
| 4 | [Giant Squid](https://adventofcode.com/2021/day/4) | 1.0 | 2.1 | 25 | 10 |
| 5 | [Hydrothermal Venture](https://adventofcode.com/2021/day/5) | 18.4 | 35.1 | 13 | 1 |
| 6 | [Lanternfish](https://adventofcode.com/2021/day/6) | 0.1 | 0.3 | 11 | 1 |
| 7 | [The Treachery of Whales](https://adventofcode.com/2021/day/7) | 0.1 | 128.8 | 5 | 7 |
| 8 | [Seven Segment Search](https://adventofcode.com/2021/day/8) | <0.1 | 343.3 | 6 | 12 |
| 9 | [Smoke Basin](https://adventofcode.com/2021/day/9) | 4.8 | 10.0 | 7 | 13 |
| 10 | [Syntax Scoring](https://adventofcode.com/2021/day/10) | 0.3 | 0.4 | 14 | 9 |
| 11 | [Dumbo Octopus](https://adventofcode.com/2021/day/11) | 2.9 | 9.2 | 21 | 13 |
| 12 | [Passage Pathing](https://adventofcode.com/2021/day/12) | 5.0 | 120.2 | 11 | 10 |
| 13 | [Transparent Origami](https://adventofcode.com/2021/day/13) | 0.1 | 3.0 | 10 | 5 |
| 14 | [Extended Polymerization](https://adventofcode.com/2021/day/14) | 0.2 | 0.8 | 28 | 1 |
| 15 | [Chiton](https://adventofcode.com/2021/day/15) | 29.6 | 1,203.0 | 6 | 8 |
| 16 | [Packet Decoder](https://adventofcode.com/2021/day/16) | <0.1 | <0.1 | 41 | 11 |
| 17 | [Trick Shot](https://adventofcode.com/2021/day/17) | 10.8 | 138.6 | 23 | 6 |
| 18 | [Snailfish](https://adventofcode.com/2021/day/18) | 14.3 | 274.3 | 55 | 4 |
| 19 | [Beacon Scanner](https://adventofcode.com/2021/day/19) | 47.4 | 47.9 | 44 | 7 |
| 20 | [Trench Map](https://adventofcode.com/2021/day/20) | 29.0 | 1,777.7 | 27 | 1 |
| 21 | [Dirac Dice](https://adventofcode.com/2021/day/21) | <0.1 | 52.3 | 12 | 14 |
| 22 | [Reactor Reboot](https://adventofcode.com/2021/day/22) | 4.8 | 1,998.2 | 35 | 1 |
| 23 | [Amphipod](https://adventofcode.com/2021/day/23) | 1,737.1 | 4,722.1 | 57 | 3 |
| 24 | [Arithmetic Logic Unit](https://adventofcode.com/2021/day/24) | — | — | — | — |
| 25 | [Sea Cucumber](https://adventofcode.com/2021/day/25) | 675.4 |  | 16 |  |

</details>

<details>
<summary><b>2022</b>: 49 of 49 solved, 723 lines of code</summary>

| Day | Title | Part 1 time | Part 2 time | Part 1 lines | Part 2 lines |
|---:|:---|---:|---:|---:|---:|
| 1 | [Calorie Counting](https://adventofcode.com/2022/day/1) | <0.1 | <0.1 | 3 | 2 |
| 2 | [Rock Paper Scissors](https://adventofcode.com/2022/day/2) | 0.2 | 0.3 | 7 | 7 |
| 3 | [Rucksack Reorganization](https://adventofcode.com/2022/day/3) | 0.3 | 0.2 | 7 | 2 |
| 4 | [Camp Cleanup](https://adventofcode.com/2022/day/4) | 0.1 | 0.1 | 5 | 4 |
| 5 | [Supply Stacks](https://adventofcode.com/2022/day/5) | 0.2 | 0.1 | 16 | 2 |
| 6 | [Tuning Trouble](https://adventofcode.com/2022/day/6) | 0.3 | 0.9 | 6 | 2 |
| 7 | [No Space Left On Device](https://adventofcode.com/2022/day/7) | 0.3 | 0.3 | 19 | 6 |
| 8 | [Treetop Tree House](https://adventofcode.com/2022/day/8) | 19.1 | 19.8 | 14 | 10 |
| 9 | [Rope Bridge](https://adventofcode.com/2022/day/9) | 4.0 | 15.8 | 18 | 2 |
| 10 | [Cathode-Ray Tube](https://adventofcode.com/2022/day/10) | <0.1 | 3.0 | 11 | 9 |
| 11 | [Monkey in the Middle](https://adventofcode.com/2022/day/11) | 0.2 | 93.7 | 31 | 2 |
| 12 | [Hill Climbing Algorithm](https://adventofcode.com/2022/day/12) | 8.9 | 10.3 | 13 | 14 |
| 13 | [Distress Signal](https://adventofcode.com/2022/day/13) | 0.2 | 2.2 | 11 | 5 |
| 14 | [Regolith Reservoir](https://adventofcode.com/2022/day/14) | 27.9 | 1,369.2 | 31 | 2 |
| 15 | [Beacon Exclusion Zone](https://adventofcode.com/2022/day/15) | 156.8 | 300.7 | 15 | 23 |
| 16 | [Proboscidea Volcanium](https://adventofcode.com/2022/day/16) | 636.8 | 190.7 | 30 | 16 |
| 17 | [Pyroclastic Flow](https://adventofcode.com/2022/day/17) | 338.8 | 55.5 | 43 | 31 |
| 18 | [Boiling Boulders](https://adventofcode.com/2022/day/18) | 2.4 | 824.0 | 10 | 15 |
| 19 | [Not Enough Minerals](https://adventofcode.com/2022/day/19) | 751.7 | 1,299.0 | 49 | 2 |
| 20 | [Grove Positioning System](https://adventofcode.com/2022/day/20) | 40.7 | 620.4 | 18 | 2 |
| 21 | [Monkey Math](https://adventofcode.com/2022/day/21) | 0.4 | 7.5 | 14 | 7 |
| 22 | [Monkey Map](https://adventofcode.com/2022/day/22) | 5.3 | 6.8 | 37 | 52 |
| 23 | [Unstable Diffusion](https://adventofcode.com/2022/day/23) | 50.6 | 3,723.5 | 38 | 2 |
| 24 | [Blizzard Basin](https://adventofcode.com/2022/day/24) | 515.1 | 939.8 | 31 | 13 |
| 25 | [Full of Hot Air](https://adventofcode.com/2022/day/25) | 0.1 |  | 14 |  |

</details>

<details>
<summary><b>2023</b>: 45 of 49 solved, 771 lines of code</summary>

| Day | Title | Part 1 time | Part 2 time | Part 1 lines | Part 2 lines |
|---:|:---|---:|---:|---:|---:|
| 1 | [Trebuchet?!](https://adventofcode.com/2023/day/1) | 0.4 | 1.1 | 6 | 11 |
| 2 | [Cube Conundrum](https://adventofcode.com/2023/day/2) | 0.1 | 0.2 | 17 | 6 |
| 3 | [Gear Ratios](https://adventofcode.com/2023/day/3) | 1.6 | 1.3 | 17 | 11 |
| 4 | [Scratchcards](https://adventofcode.com/2023/day/4) | 0.2 | 0.5 | 12 | 9 |
| 5 | [If You Give A Seed A Fertilizer](https://adventofcode.com/2023/day/5) | 0.1 | 0.7 | 21 | 32 |
| 6 | [Wait For It](https://adventofcode.com/2023/day/6) | <0.1 | <0.1 | 8 | 11 |
| 7 | [Camel Cards](https://adventofcode.com/2023/day/7) | 1.3 | 2.1 | 10 | 9 |
| 8 | [Haunted Wasteland](https://adventofcode.com/2023/day/8) | 1.0 | 7.8 | 14 | 12 |
| 9 | [Mirage Maintenance](https://adventofcode.com/2023/day/9) | 0.9 | 0.9 | 7 | 4 |
| 10 | [Pipe Maze](https://adventofcode.com/2023/day/10) | 45.6 | — | 23 | — |
| 11 | [Cosmic Expansion](https://adventofcode.com/2023/day/11) | 140.6 | 143.6 | 10 | 9 |
| 12 | [Hot Springs](https://adventofcode.com/2023/day/12) | 5.4 | 122.8 | 20 | 3 |
| 13 | [Point of Incidence](https://adventofcode.com/2023/day/13) | 0.4 | 1.8 | 11 | 17 |
| 14 | [Parabolic Reflector Dish](https://adventofcode.com/2023/day/14) | 2.7 | 1,201.0 | 21 | 19 |
| 15 | [Lens Library](https://adventofcode.com/2023/day/15) | 0.9 | 1.3 | 10 | 23 |
| 16 | [The Floor Will Be Lava](https://adventofcode.com/2023/day/16) | 6.2 | 2,191.3 | 23 | 9 |
| 17 | [Clumsy Crucible](https://adventofcode.com/2023/day/17) | 121.5 | 266.3 | 19 | 2 |
| 18 | [Lavaduct Lagoon](https://adventofcode.com/2023/day/18) | 45.1 | — | 22 | — |
| 19 | [Aplenty](https://adventofcode.com/2023/day/19) | 0.3 | 1.6 | 31 | 27 |
| 20 | [Pulse Propagation](https://adventofcode.com/2023/day/20) | 24.4 | — | 55 | — |
| 21 | [Step Counter](https://adventofcode.com/2023/day/21) | 51.9 | — | 9 | — |
| 22 | [Sand Slabs](https://adventofcode.com/2023/day/22) | 27.1 | 1,706.3 | 26 | 14 |
| 23 | [A Long Walk](https://adventofcode.com/2023/day/23) | 209.9 | 1,858.3 | 23 | 57 |
| 24 | [Never Tell Me The Odds](https://adventofcode.com/2023/day/24) | 123.2 | 0.2 | 17 | 26 |
| 25 | [Snowverload](https://adventofcode.com/2023/day/25) | 503.5 |  | 28 |  |

</details>

<details>
<summary><b>2024</b>: 49 of 49 solved, 663 lines of code (AI: 27 of 49 solved, 858 lines)</summary>

| Day | Title | Human<br>Part 1 time | Human<br>Part 2 time | Human<br>Part 1 lines | Human<br>Part 2 lines | AI<br>Part 1 time | AI<br>Part 2 time | AI<br>Part 1 lines | AI<br>Part 2 lines |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [Historian Hysteria](https://adventofcode.com/2024/day/1) | 0.1 | 0.1 | 5 | 5 | 0.6 | 1.7 | 12 | 12 |
| 2 | [Red-Nosed Reports](https://adventofcode.com/2024/day/2) | 0.4 | 2.0 | 8 | 6 | — | — | — | — |
| 3 | [Mull It Over](https://adventofcode.com/2024/day/3) | 0.5 | 0.5 | 6 | 4 | 3.4 | 3.4 | 10 | 22 |
| 4 | [Ceres Search](https://adventofcode.com/2024/day/4) | 15.6 | 11.3 | 11 | 7 | 22.5 | — | 35 | — |
| 5 | [Print Queue](https://adventofcode.com/2024/day/5) | 0.6 | 0.8 | 10 | 7 | 4.3 | 10.7 | 26 | 46 |
| 6 | [Guard Gallivant](https://adventofcode.com/2024/day/6) | 41.7 | 2,131.5 | 11 | 20 | 2.3 | 18,880.1 | 25 | 43 |
| 7 | [Bridge Repair](https://adventofcode.com/2024/day/7) | 14.3 | 623.1 | 10 | 12 | 4,539.6 | 6,814.7 | 27 | 29 |
| 8 | [Resonant Collinearity](https://adventofcode.com/2024/day/8) | 2.9 | 3.2 | 11 | 5 | — | — | — | — |
| 9 | [Disk Fragmenter](https://adventofcode.com/2024/day/9) | 14.3 | 22.1 | 20 | 32 | — | — | — | — |
| 10 | [Hoof It](https://adventofcode.com/2024/day/10) | 3.9 | 4.8 | 9 | 10 | — | — | — | — |
| 11 | [Plutonian Pebbles](https://adventofcode.com/2024/day/11) | 1.6 | 58.8 | 18 | 2 | 81.1 | 60.7 | 19 | 21 |
| 12 | [Garden Groups](https://adventofcode.com/2024/day/12) | 25.9 | 38.9 | 23 | 10 | 10.1 | — | 42 | — |
| 13 | [Claw Contraption](https://adventofcode.com/2024/day/13) | 0.1 | 0.3 | 17 | 4 | 87.2 | — | 47 | — |
| 14 | [Restroom Redoubt](https://adventofcode.com/2024/day/14) | 0.1 | 1,770.6 | 11 | 7 | 0.7 | — | 32 | — |
| 15 | [Warehouse Woes](https://adventofcode.com/2024/day/15) | 27.8 | 42.9 | 36 | 5 | — | — | — | — |
| 16 | [Reindeer Maze](https://adventofcode.com/2024/day/16) | 161.8 | 800.3 | 18 | 22 | 23.4 | — | 45 | — |
| 17 | [Chronospatial Computer](https://adventofcode.com/2024/day/17) | <0.1 | 5.8 | 24 | 11 | 0.1 | — | 54 | — |
| 18 | [RAM Run](https://adventofcode.com/2024/day/18) | 11.8 | 16.6 | 12 | 11 | 5.5 | 6,548.7 | 41 | 45 |
| 19 | [Linen Layout](https://adventofcode.com/2024/day/19) | 4.1 | 107.4 | 6 | 7 | 78.6 | 82.6 | 24 | 21 |
| 20 | [Race Condition](https://adventofcode.com/2024/day/20) | 22.2 | 830.1 | 24 | 2 | — | — | — | — |
| 21 | [Keypad Conundrum](https://adventofcode.com/2024/day/21) | 0.3 | 4.0 | 34 | 2 | — | — | — | — |
| 22 | [Monkey Market](https://adventofcode.com/2024/day/22) | 181.4 | 255.9 | 11 | 35 | 358.5 | 2,241.8 | 16 | 45 |
| 23 | [LAN Party](https://adventofcode.com/2024/day/23) | 1.0 | 4.1 | 15 | 11 | 10.7 | 114.8 | 38 | 42 |
| 24 | [Crossed Wires](https://adventofcode.com/2024/day/24) | 1.0 | 0.2 | 21 | 44 | 0.8 | — | 39 | — |
| 25 | [Code Chronicle](https://adventofcode.com/2024/day/25) | 13.2 |  | 11 |  | — |  | — |  |

</details>

<details>
<summary><b>2025</b>: 23 of 23 solved, 286 lines of code (AI: 23 of 23 solved, 1,044 lines)</summary>

| Day | Title | Human<br>Part 1 time | Human<br>Part 2 time | Human<br>Part 1 lines | Human<br>Part 2 lines | AI<br>Part 1 time | AI<br>Part 2 time | AI<br>Part 1 lines | AI<br>Part 2 lines |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [Secret Entrance](https://adventofcode.com/2025/day/1) (Gemini)| 0.2 | 0.4 | 5 | 10 | 0.6 | 0.8 | 23 | 30 |
| 2 | [Gift Shop](https://adventofcode.com/2025/day/2) (Claude)| 0.1 | 0.2 | 14 | 14 | 36.6 | 39.2 | 27 | 29 |
| 3 | [Lobby](https://adventofcode.com/2025/day/3) (ChatGPT)| 0.3 | 0.9 | 12 | 2 | 1.8 | 2.7 | 24 | 26 |
| 4 | [Printing Department](https://adventofcode.com/2025/day/4) (Gemini) | 12.7 | 35.3 | 7 | 11 | 8.4 | 33.4 | 27 | 42 |
| 5 | [Cafeteria](https://adventofcode.com/2025/day/5) (Claude)| 3.9 | <0.1 | 10 | 10 | 3.2 | 0.1 | 27 | 30 |
| 6 | [Trash Compactor](https://adventofcode.com/2025/day/6) (ChatGPT)| 0.7 | 1.3 | 8 | 18 | 2.8 | 2.0 | 51 | 65 |
| 7 | [Laboratories](https://adventofcode.com/2025/day/7) (Gemini) | 0.3 | 0.7 | 14 | 12 | 0.4 | 0.9 | 36 | 35 |
| 8 | [Playground](https://adventofcode.com/2025/day/8) (Claude)| 90.7 | 166.8 | 19 | 12 | 383.2 | 385.5 | 60 | 53 |
| 9 | [Movie Theater](https://adventofcode.com/2025/day/9) (ChatGPT)| 11.1 | 1.7 | 8 | 32 | 9.3 | 465.4 | 25 | 95 |
| 10 | [Factory](https://adventofcode.com/2025/day/10)  (Gemini)| 20.2 | 77.3 | 14 | 12 | 1.7 | 79.4 | 61 | 37 |
| 11 | [Reactor](https://adventofcode.com/2025/day/11) (Claude)| 0.1 | 1.0 | 12 | 12 | 0.3 | 0.7 | 33 | 42 |
| 12 | [Christmas Tree Farm](https://adventofcode.com/2025/day/12) (ChatGPT)| 0.2 |  | 18 |  | 116,190.9 |  | 166 |  |

</details>

<details>
<summary><b>2026</b>: 23 of 23 solved, 407 lines of code (AI: 23 of 23 solved, 583 lines)</summary>

| Day | Title | Human<br>Part 1 time | Human<br>Part 2 time | Human<br>Part 1 lines | Human<br>Part 2 lines | AI<br>Part 1 time | AI<br>Part 2 time | AI<br>Part 1 lines | AI<br>Part 2 lines |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [Dusty Shed](https://adventofcode.com/2026/day/1) | 0.1 | 0.1 | 3 | 2 | 0.1 | 0.2 | 6 | 1 |
| 2 | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | 0.1 | 0.1 | 7 | 2 | 0.1 | <0.1 | 11 | 9 |
| 3 | [Foggy Forest](https://adventofcode.com/2026/day/3) | 7.3 | 109.1 | 11 | 10 | 0.6 | 84.7 | 18 | 11 |
| 4 | [Perilous Pier](https://adventofcode.com/2026/day/4) | 4.4 | 1.7 | 13 | 2 | 1.8 | 6.3 | 18 | 19 |
| 5 | [Rhythmic Factory](https://adventofcode.com/2026/day/5) | 0.1 | 7.6 | 17 | 12 | <0.1 | 8.1 | 26 | 1 |
| 6 | [Obscured Airfield](https://adventofcode.com/2026/day/6) | 1.5 | 1.8 | 11 | 30 | 0.9 | 0.1 | 33 | 21 |
| 7 | [Lava Flows](https://adventofcode.com/2026/day/7) | 0.2 | 38.1 | 15 | 26 | 26.3 | 28.1 | 47 | 1 |
| 8 | [Word Pass](https://adventofcode.com/2026/day/8) | <0.1 | <0.1 | 9 | 12 | <0.1 | <0.1 | 15 | 1 |
| 9 | [Peaceful Parlor](https://adventofcode.com/2026/day/9) | 55.5 | 106.2 | 32 | 53 | 66.9 | 84.3 | 106 | 1 |
| 10 | [Icy Expanse](https://adventofcode.com/2026/day/10) | 2.6 | 1,053.9 | 18 | 37 | 5.2 | 202.2 | 44 | 78 |
| 11 | [Sprawling Warehouse](https://adventofcode.com/2026/day/11) | 0.8 | 315.4 | 7 | 35 | <0.1 | 247.2 | 12 | 32 |
| 12 | [Unfathomable Workshop](https://adventofcode.com/2026/day/12) | 517.2 |  | 43 |  | 222.0 |  | 72 |  |

</details>
