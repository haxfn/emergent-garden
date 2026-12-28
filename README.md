# Emergent Garden 🦠

### [Open it in the browser](https://haxfn.pages.dev/emergent-garden/)

[![Creatures made of colored particles, with long glowing trails](web/preview.png)](https://haxfn.pages.dev/emergent-garden/)

## Introduction

Emergent behavior is a fascinating phenomenon that can be observed in a variety of complex systems. By simulating these systems, we can gain a better understanding of how they work and how emergent behavior arises.

This project is a simulation of emergent behaviour, with particles that interact with each other. There are up to five colors, and one number for each pair of them: how strongly the first is pulled or pushed by the second. That is all. Even with such a small set of rules, what comes out is seemingly chaotic, but oddly organised.

## Some example images

![A winged entity is born!](./docs/images/main-1.jpg "Example Image 1")

![A fast bacteria is born!](./docs/images/main-2.jpg "Example Image 2")

![I have run out of descriptions!](./docs/images/main-4.jpg "Example Image 4")

![I have to open the image!](./docs/images/main-5.jpg "Example Image 5")

![Onto the next project!](./docs/images/main-6.jpg "Example Image 6")

![Yes, I have exams!](./docs/images/main-7.jpg "Example Image 7")

https://user-images.githubusercontent.com/95016059/222963837-e8ee8f93-9801-4724-95ba-d5fdd2b2f799.mov

https://user-images.githubusercontent.com/95016059/222963862-7694d343-2658-421c-ae9e-ea5b7686f50f.mov

https://user-images.githubusercontent.com/95016059/223040045-1a34ad97-63f3-4325-9cc7-e44061713d26.mov

https://user-images.githubusercontent.com/95016059/223040070-bec16136-0791-455a-84ab-9abf429b69cb.mov

[![cell-montage](https://github.com/haxfn/emergent-garden/assets/95016059/a2041390-437f-407e-a459-53a6a52451dc)](https://youtu.be/JlVDaj9zQ8g)

## Usage

```sh
git clone https://github.com/haxfn/emergent-garden.git
cd emergent-garden
python3 -m venv .venv --prompt="emergent-garden"
source .venv/bin/activate
pip install -r requirements.txt     # numpy and pygame-ce
python main.py
```

If you have `pygame` installed, uninstall it first. `pygame-ce` takes its place, and the two do not work next to each other.

Hold the left mouse button to pull the particles, and the right one to push them. On the web, all of the rules are in the menu, and can be changed one by one. The particles stay where they are, and follow the new rules from then on.

| Key | What it does |
|---|---|
| `1` / `2` / `3` | Rules: wanderers, cells or crystals |
| `N` | Random rules |
| `R` | From the start again, with the same rules |
| `SPACE` | Pause |
| `↑` / `↓` | Faster / slower |
| `→` / `←` | More / fewer particles |
| `T` | Trails |
| `L` | Light or dark |
| `M` | Menu (web) |

## The rules/physics of the simulation

In a round, every particle looks at every other one. For each one that it looks at:

- If it is closer than 100 pixels, the particle gets pulled or pushed. How strongly depends only on the two colors, and not on how close it is.
- It loses a small part of its velocity, 0.9 of 1000. Without this, nothing would ever come to rest.
- It moves by its velocity.

The colors take turns. While the red ones look at all of the others, everything else stands still. Then it is the turn of the yellow ones, and so on.

At the walls, a particle turns around, and can leave faster than it came. That is the `heat` of a set of rules. Everything starts in the middle, and stands still.

The push does not have to be mutual. Red can be pulled by yellow, while yellow is pushed away by red, and then red chases yellow. In the real world every push is answered by one that is just as strong, and this is why a real heap of dust does not start to walk.

### Your own rules

The sets of rules are in `src/constants.py`. Each row is one color, and how strongly it is pushed away by red, yellow, green, blue and white. If the number is negative, it is pulled. All three have been in this file at some time in 2023:

| Rules | From | |
|---|---|---|
| `wanderers` | 5th of March | Red chases yellow, yellow chases blue, and blue chases red |
| `cells` | 6th of March | With white. Yellow, blue and white hold together, and make balls |
| `crystals` | 14th of June | Red does not like itself any more, and spreads out |

What it starts with, and everything else that can be changed, is in the same file.

### Fast enough

The first version had a loop for everything: 250,000 pairs in a round, one after the other, which took 180 ms on my computer. Now a particle looks at ten others together, with numpy, and it takes 25 ms. If everything looked at everything together it would be faster still, but then the creatures get only about a third as far. `test/test_particle.py` checks that with one at a time, it is exactly the first version.

Most of a creature swings through its middle to the other side in one round, and back in the next. So what is on the screen goes from one round to the second next in a straight line. The first version showed the end of every round, which looks the same, but not as smooth.

## Tests

```sh
python -m unittest discover test
```

## Building for the web

```sh
./web/build.sh
python3 -m http.server --directory build-web/site
```

The page loads Python ([Pyodide](https://pyodide.org)) from its CDN, and runs the same files as the desktop. What is online is in the branch `gh-pages`.

## Future Work

- Machine learning: train agents to control the particles, or search for the rules that make the most interesting creatures.
- More complex particle behaviours, such as flocking or swarming.
- A force that depends on the distance.

## Contributing

Contributions are welcome! Feel free to open a pull request or submit an issue if you find any bugs or have any suggestions for new features.

## Further explorations

BrainXYZ (YouTube)

## License

This project is licensed under the MIT License. See the `LICENSE` file for more information.

@haxfn
