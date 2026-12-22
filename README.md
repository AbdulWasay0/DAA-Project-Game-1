# Fibonacci Performance Lab

What happens to a game loop when the cost of a calculation grows with every bounce? These Python and browser demos explore that question by comparing direct Fibonacci recursion with fast doubling.

![Fibonacci performance comparison](DAA%20Game%201/fibonacci_performance.png)

## Run a demo

Install Python 3 and Pygame, then run either script from the repository root.

```bash
python -m pip install pygame
python "DAA Game 1/fibonacci_benchmark.py"
```

| Demo | How to interact |
| --- | --- |
| [Bounce benchmark](DAA%20Game%201/fibonacci_benchmark.py) | Each upward bounce advances the Fibonacci index. Press **↑** to boost the ball, **Space** to switch algorithms and **R** to reset. |
| [Grid game](DAA%20Game%201/game.py) | Run `python "DAA Game 1/game.py"`. Use the arrow keys to move among collectibles. **Space** switches algorithms and **R** resets the game. |
| [3D browser demo](DAA%20Game%201/newbounce.html) | Open `newbounce.html` in a WebGL-capable browser with internet access for its external scripts. |

## What to compare

- `fib_naive` computes both previous terms recursively. It revisits the same subproblems, so the call count grows exponentially.
- `fib_fast_doubling` computes a pair of neighbouring terms and halves the index at each recursive step. Its recursion depth grows logarithmically.

Start the bounce benchmark in the recursive mode and watch the timing panel. Switch modes as the index grows and compare the delay between frames. The calculation runs in the game loop, so expensive calls can temporarily make the window less responsive.

The chart captures a sample run. Exact timings depend on the machine and Python environment.
