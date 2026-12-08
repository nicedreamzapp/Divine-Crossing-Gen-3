# Divine Crossing Gen 3 — concept

A pocket dry herb and concentrate rig that **pushes** the air instead of you pulling it.

**[Open the 3D viewer →](https://nicedreamzapp.github.io/Divine-Crossing-Gen-3/)**
Spin it, cut it away, follow the airflow, explode the stack.

This is a concept. It is not a product, not for sale, and nothing here is a production
drawing. It started from a customer suggestion about what a Gen 3 should be, and it is
public so people can tear it apart and tell us what is wrong with it.

---

## The idea

Every other ball vape is draw-through: you pull, and air crosses the hot balls on its way to
your lungs. We already build a device that **blows** — the Nice Dreamz Fogger pushes vapor out
with a fan instead of you inhaling it. This asks what happens if you point a fan at a flower
bowl, and uses a far better one to do it: the kind of small, very high rpm **ducted turbo fan**
in those handheld jet blowers. Tiny rotor, enormous airflow, and crucially real *pressure*,
which is the thing you need to push through a packed bed.

## How the air moves

```
air in at the base slots
      ↓
ducted turbo fan, on the axis
      (small rotor, very high rpm, stator vanes behind it)
      ↓
straight 15 mm duct, no bends
      ↓
RUBY BED in a ceramic cup  ← the 20 mm coil heats THIS
      ↓   (air leaves here already hot)
screen
      ↓
ground herb, in its own unheated bowl
      ↓
14 mm male joint → your own glass
```

**Heater first, herb last.** This is the whole point. The coil never touches the flower. The
rubies are the thermal mass, the air picks the heat up crossing them, and the herb only ever
sees air that is already hot. If the air hit the herb first it would just be conduction off a
hot floor and the rubies downstream would do nothing.

## It is a dry device

There is no water in it or on it. It ends in a **14 mm male joint** and your own glass drops on
top, the same as every other Divine Tribe setup with a 14 mm top.

## Built from parts that already exist

| Part | Status |
|---|---|
| Ducted turbo fan | to design — the type in the little handheld jet blowers |
| 20 mm round coil | our existing eNail coil, wound straight onto the cup |
| Ceramic cup | holds the rubies, air holes through its floor |
| 2 × 18650 | Sony VTC6, the same cells we run everywhere else |
| 14 mm male top | standard, so existing glass fits |
| Body, duct, screen, herb bowl | to design |

## Key dimensions

| | |
|---|---|
| Body | 62 mm × 112 mm |
| Duct bore | 15 mm, dead straight |
| Ceramic cup | 19.5 mm OD — slips inside the coil's 20 mm bore |
| Stack width | nothing is wider than the cup |
| Ruby bed | 9.5 mm deep, 2 mm balls |
| Herb bowl | 14.5 mm bore, 6.5 mm bed |
| Joint | 14 mm male, 14.5 → 13.6 taper |

The body is 62 mm because two 18650s will not fit beside a 15 mm duct in anything smaller.
That one constraint sets the size of the whole device.

## The fan

Not a normal fan. This is modelled as an **EDF-style ducted turbo fan**: a spinner, an 11-blade
rotor with real twist (steeper pitch at the root, flatter at the tip), and **7 stator vanes**
behind it to straighten the swirl out of the flow. Blade and vane counts are deliberately
unequal — matching counts resonate. The motor can sits inside the stator, held in the airstream
by the vanes, which is how these are actually built.

## The two things a drawing cannot settle

1. **Back pressure.** Even with a straight fat duct, the fan has to cross the ruby bed, then
   packed flower, then whatever glass is on top. An ordinary axial fan stalls against that, which
   is exactly why this uses a high-rpm ducted fan and a shallow bed rather than a deep 300-ball
   pack. The honest answer is you measure it on a bench: pack a bowl, put the glass on, see if it
   still moves air.
2. **Heat budget.** A ball bed of this type wants roughly 500–550 °F with a soak of several
   minutes. That is a lot of thermal mass. It may want to run off a Pico Plus rather than
   internal cells.

## Building it yourself

```bash
pip install cadquery
python build_gen3.py     # writes the STLs next to the script
```

Then serve the folder and open `index.html`. The viewer loads the STLs from the same
directory and needs no network.

## Feedback

Open an issue, or email matt@ineedhemp.com. Tell us what is wrong with it.
