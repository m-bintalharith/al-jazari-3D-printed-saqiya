# Al-Jazari's Saqiya - 3D-Printable Model

![Al-Jazari's saqiya, from the Book of Knowledge of Ingenious Mechanical Devices](images/al-jazari-saqiya-manuscript.png)

A working 3D-printable model of the water-driven saqiya (water-raising wheel) described by Ismail al-Jazari in his Book of Knowledge of Ingenious Mechanical Devices (1206). It is the third of his five water-raising machines, the one with the model cow on top.

> 🚧 **Work in progress.** The Fusion 360 model is complete and animated, but has not yet been test-printed.

### The model in motion

![The Fusion 360 model turning: paddle wheel (red), shaft with the cow (blue) and pot drum (green)](images/saqiya-animation.gif)

Turning the paddle wheel (red) drives the vertical shaft with the cow (blue), which drives the pot drum (green).

## A teaching piece for children

This model is designed as a hands-on teaching piece for children. Watching real water turn the wheels and fill the pots makes these ideas easy to see:

- **Gears:** how the pegs on one wheel push another wheel round, and how gears can turn motion through a right angle.
- **Gear ratios:** a big gear turned by a small one goes slower but with more force. The model slows down 3 : 1, then 4 : 3.
- **Energy conversion:** the energy of falling water becomes turning motion, which then lifts water up high.
- **Islamic engineering history:** al-Jazari was chief engineer at the Artuqid palace in Diyarbakır and recorded his machines in 1206. The hidden water wheel and the model cow show how he combined engineering with a bit of showmanship.

![How the saqiya model works](images/how-it-works.png)

## How it works

Power travels from the bottom of the drawing to the top:

1. **Paddle wheel**: water runs out of the pool and falls into the scoops of the paddle wheel, turning it.
2. **Lower gears**: a peg gear on the paddle-wheel axle turns a flat peg gear at the foot of the vertical shaft.
3. **Cow**: the shaft turns the platform with the cow on it, so it looks as if the cow is driving the machine.
4. **Upper gears**: a flat peg gear at the top of the shaft turns an upright peg gear on the top axle.
5. **Chain of pots**: the top axle turns a drum carrying a loop of pots. The pots dip into the pool, rise full, and tip out as they pass over the top.
6. **Trough**: the lifted water pours into a gently sloping trough and runs out of the spout into the **garden cup**, which hangs on the pool's left wall. The cup ends up higher than the water supply, so you can see the water has really been lifted.

## In real life

Al-Jazari describes a copper pool, with the water wheel hidden in a chamber underneath and the visible machinery (and the model cow) above. He doesn't record exactly where the pool's water came from, so the drawing below shows one simple, possible setting:

- A small ditch takes water from a stream on gently sloping ground and leads it into the pool.
- The water falls into the hidden chamber, turns the scoop wheel, and flows back to the stream further down the slope.
- The chain of pots lifts water from the pool into a raised channel that carries it to a garden and fountain.

![A possible real-life setting for the saqiya](images/real-life-setting.png)

## Running water

The model is driven by hand-poured water, with no electronics:

- A supply tank or bottle with a small tap stands **beside the pool**, like a river next to the machine. It only needs to be a little higher than the pool's rim.
- A tube from the tap pours into the **inlet chute** on the pool's front wall. The tap sets the speed.
- The water that turns the wheel falls into the **basin** at the bottom. The lifted water collects in the **garden cup**. Pour both back into the tank to run it again.
- A **hand crank** on the paddle-wheel axle lets you turn the machine without water for testing.
- Expect to need roughly 1 L per minute of flow to drive the paddle wheel (at 75% scale).

## Generating the parts in Fusion 360

1. Download the `fusion/saqiya_generator` folder.
2. In Fusion: **Utilities → Add-Ins → Scripts and Add-Ins**, click the **+** next to *My Scripts* and choose that folder.
3. Open a **new, empty Hybrid design** (units: mm), select `saqiya_generator` and click **Run**.

It creates every printable part as its own component in the assembled position. All sizes are settings at the top of the script (in mm).

To animate it, ground the *Basin*, then add revolute joints and motion links:

| Rotating group | Parts | Joint axis |
|---|---|---|
| Paddle axle | paddle axle, paddle wheel, lower upright gear, hand crank | X |
| Vertical shaft | shaft, lower crown gear, cow platform, cow, upper crown gear | Z |
| Top axle | top axle, upper upright gear, pot drum | X |

- **Motion link 1:** paddle axle 360° → shaft 120° (3 : 1)
- **Motion link 2:** shaft 360° → top axle 270° (4 : 3)

## Printing and assembly notes

- **Size:** the model is built at **75% scale** (`SCALE = 0.75` at the top of the script), which takes roughly 22–25 hours to print. Every part fits a 220 × 220 × 250 mm build volume, and the basin prints in one piece. At `SCALE = 1.0` it takes about 50 hours and the basin is automatically split in two.
- **What doesn't scale:** clearances (0.3 mm), the rod sizes, the cord holes, and minimum thicknesses (1.2 mm pot walls, 2 mm trough/cup walls, 2.5 mm cow legs) stay at real size, so nothing gets too tight or too thin.
- **Fitting the frame together:** the static parts locate themselves, so the axles line up without measuring:
  - The pool's four legs and the two paddle-axle posts drop into raised sockets on the basin floor.
  - The two top-axle posts drop into sockets on the pool floor.
  - The trough's leg slots into a notch in the top of the pool's left wall, and the garden cup hooks over the same wall.
  - The shaft support hooks over the basin's right wall with two clips.
  - A dab of waterproof glue (e.g. epoxy) in the sockets makes it permanent; leave it out if you want to take the model apart.
- **Axles (at 75%):** use **5 mm** steel or brass rod for the two horizontal axles (cut to 148 mm and 111 mm) and **6 mm** rod for the vertical shaft (cut to 123 mm). The script's message box gives the lengths for whatever scale you choose. Printed axles also work but flex more.
- **Clearance:** holes that must turn freely have 0.3 mm clearance per side (`CLR` in the script). Gears, wheels and the drum fit tightly and should be glued to their axles.
- **Pots (at 75%):** print **12**. Tie them onto two cords (for example 1 mm braided line) through the holes in their side tabs, exactly **17.7 mm** apart, and tie each cord into a **212 mm** loop, so the bottom of the chain dips into the pool without touching its floor. The pot drum works like a bicycle sprocket: each pot's tab rests on the drum's 8 rungs, and a small lug drops between two rungs, so the rungs push the chain round and it can't slip.
- **Basin in two halves (full size only):** at `SCALE = 1.0` the basin is too long for a 220 mm printer, so the script splits it. The right half has a thin U-shaped lip that slides 10 mm inside the left half. Glue the joint with epoxy, then run a bead of aquarium-safe silicone along the inside seam, and leave it full of water for an hour to check for leaks.
- **Watertight parts:** print the basin and pool with 3+ walls, or seal them, so they hold water.
- **Proportions:** the layout follows al-Jazari's drawing, but the sizes were chosen to fit a home 3D printer. They are not his original measurements.

## Sources

- Original manuscript (British Library Or 116), digitised on the [Qatar Digital Library](https://www.qdl.qa/en/archive/81055/vdc_100024003196.0x000069).
- Donald R. Hill (trans.), *The Book of Knowledge of Ingenious Mechanical Devices*, Reidel, 1974.
