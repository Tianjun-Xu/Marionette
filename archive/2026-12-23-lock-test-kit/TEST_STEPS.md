# Lock and release test

This is the first bench test. It shows whether the lock holds and whether the emergency release lets go. Don't print the motor pack until it passes. Have someone qualified check the design and this setup before you load it.

`test_piece_labels.png` shows where everything is. Everything in `old-do-not-print` is replaced: don't use it. The same steps are in Build it, from "Print the three lock test files" on.

## Print (PETG, 0.4 mm nozzle, 0.12 mm layers, 6 walls, 100 % infill)

| File | Supports | Brim | Time, estimated |
|---|---|---|---|
| 1_test_piece.stl | Off | Not needed | 1 h 45 min |
| 2_spool.stl | On, from the bed only | 4 mm | 22 min |
| 3_release_lever.stl | Off | 4 mm | 5 min |

The files already lie the way they should print. Don't rotate them.

## You also need

- one soft stainless steel pin, 2.5 x 10 mm (it gets filed)
- two hardened steel pins: 2 x 18 mm and 2 x 14 mm (ordinary stainless ones bend)
- brass tube, 3.5 mm outside with a 0.2 mm wall, and M1.6 washers
- 10 cm of the 3 mm close-wound spring with 1.6 x 0.8 mm PTFE tube inside
- 90 cm of the 0.6 mm braided line, and 0.5 mm stretchy bead cord
- a hard wood block about 10 mm thick
- solder and iron, super glue, PTFE grease, craft knife, flat file, calipers
- a padded vise, a clamp, a luggage scale, weights up to 6 kg, eye protection

## Get the parts ready

1. **Free the claw.** Cut the two thin threads beside it with a craft knife. The tail must lift and spring back by itself, with about 0.5 mm of gap under it. If it is stuck down, print the piece again.
2. **Find your fits.** Push the spool's plain round end into the four bearings, and the 2.5 mm pin into the four holes. In each row, count the dots at the tightest one that turns freely. It must be one or two dots. If it isn't, tune the printer and print again. Send me both numbers.
3. **File the pin.** Slide it through the filing block until it stops. File both ends level with the block, without turning the pin in between. Calipers must read 1.4 mm at both ends. Never go under 1.3 mm.
4. **Make the ferrule.** Cut 6 mm of brass tube and file it flat. Pick **two** washers that are each 3.95 to 4.0 mm across, together 0.55 to 0.65 mm thick. Center them on one end and solder them. One washer alone bends. Pull hard with pliers: nothing may move.
5. **Make the load plate.** Drill a 2 mm hole through the wood block and glue an M1.6 washer over it. In every load test the housing's end presses on that washer, and the line runs through the hole to the weight. Without it the line drags on thin plastic stops, which can break.
6. **Make the housing.** Cut the spring's ends flat and push the PTFE tube through. Super-glue one end into the ferrule, against its washers, and trim the tube flush. Pull it to 5 kg against the load plate: it may get at most 2 mm shorter.

## Put it together

7. Push one end of the line through the hole in the spool's thick collar, from the narrow side to the wide recess. Tie one knot, melt the end to a small bead, and pull it into the recess with a drop of super glue. Nothing may stand above the collar.
8. Wind **two** turns on the collar, side by side, and mark the line with a pen where it leaves the second turn. These two turns must always stay on.
9. Press the spool in and press in the 18 mm front pin, then the 14 mm cross pin. Lead the line round the cross pin and out through the ferrule and housing. The ferrule slides forward until its washers meet the thin front plate.
10. Glue the lever on the longer flat of the filed pin and lower the pin in behind the ferrule. Tie bead cord from the lever to the side wall, just tight enough to hold the lever closed. Push the tab by hand: the ferrule must slide back freely.

## Load it

Wear eye protection. Keep the weight no more than 5 cm above the floor, and keep hands and feet out from under it. A poor print can snap below 4.8 kg, and the weight drops each time it lets go.

11. **Hold.** Clamp the filing block in the vise and the load plate to the table. Hang 2 kg, then 3.6 kg, then 4.8 kg, looking for cracks after each. Leave 4.8 kg on for ten minutes.
12. **Let go, 20 times.** With 4.8 kg on, pull the lever's tab toward the filing block with a loop of thread and the luggage scale. Note the highest reading. Before each new try, hold the lever open, push the ferrule forward past the pin, and let the lever close.
13. **Pull the tail.** With 4.8 kg on, pull the claw's tail away from the spool to 1.2 kg. It must not crack.
14. **Overload.** Hang 6 kg for ten seconds, three times. Let go once more, then look at the bare spool.

## Pass

- the lock never slips, and the lever never moves by itself
- 20 of 20 releases let go, each under 0.8 kg
- the ferrule slides back at least 12 mm each time
- no cracks and no white marks anywhere, also on the tail and the bare spool

If anything fails, stop and don't print the motor pack. If the release won't let go, file the pin to 1.35 mm and repeat from step 11.
