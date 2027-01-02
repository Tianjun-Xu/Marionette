# Bill of Materials

| File | Contents |
|---|---|
| [`bom.csv`](bom.csv) | Every part to buy, with quantities and notes. Generated from the CAD source, so do not edit it by hand |
| [`printed-parts.csv`](printed-parts.csv) | Every part to print, with quantity, material, print file, source file and weight |

## Cost

The project budget is 350 CAD before tax, shipping included.

| Source | Cost (CAD) | Parts |
|---|---|---|
| RobotShop | 37.50 | N20 gearmotors (4x). Price not confirmed |
| DigiKey | 43 | Pico 2, motor drivers, reed switch, small electronics |
| AliExpress | 159 | Sensors, battery, charger, braided line, springs, hardware |
| Local stores | 33 | Foam, wire, washers, grease |
| Board maker | 10 to 25 | Circuit board. Estimated, so get a quote first |
| Shipping | 40 | |
| **Total before tax** | **About 324 to 339** | |

> [!NOTE]
> Prices are indicative, not a quote. Most are estimates or were read from search pages in December 2026. Printed parts, filament and tools are not included. A few extras, about 9 CAD in total, are listed in [step 6](../docs/assembly.md#step-6-plan-the-cost).

## Where to Buy

The order lists, with item numbers, options to choose and what to check, are in the assembly guide:

| Order | Step |
|---|---|
| RobotShop and DigiKey | [7](../docs/assembly.md#step-7-order-from-robotshop-and-digikey) |
| Circuit board | [8](../docs/assembly.md#step-8-order-the-circuit-boards) |
| Electronics from AliExpress | [9](../docs/assembly.md#step-9-order-the-electronics-from-aliexpress) |
| Mechanical parts from AliExpress | [10](../docs/assembly.md#step-10-order-the-mechanical-parts-from-aliexpress) |
| Local stores | [11](../docs/assembly.md#step-11-buy-the-rest-nearby) |

> [!IMPORTANT]
> Order the motors as **380:1, LP (low power), 6 V, with a 3 mm D shaft 10 mm long**. The faster HP and MP versions draw too much current for this board.

## Regenerating the List

Run this from the repository root after changing `cad/source/`:

```bash
python tools/export_build_docs.py
```
