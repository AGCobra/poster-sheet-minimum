# Minimum poster sheet calculator

Find a lower bound on the number of sheets, try mixed portrait and landscape strips, and export top-left crop coordinates. When the counts match the plan is optimal for the stated overlap rule. A gap means another layout might do better.

Python 3, no packages. Use one unit throughout. By default the page is 8.5 × 11 in, the poster is 24 × 36 in, each margin is 0.25 in and adjacent sheets share 0.5 in.

```sh
python3 bounds.py > crops.csv
python3 bounds.py --margin 0 > borderless.csv
python3 bounds.py --poster 420 594 --paper 210 297 --margin 5 --overlap 10
```

The first two plans use exactly 13 and 12 sheets. The A2 example has a gap. [A staggered layout](https://poster-tile-planner.vercel.app/a2-on-a4) attains six where straight strips need seven.

To print a PDF using these layouts, download [tile_pdf.py](https://gist.github.com/AGCobra/e6794eab67c095238e45306ca4dd3cd5). Choose `letter` for 13 sheets, `borderless` for 12, or `a2` for six A4 sheets.

The lower bound counts test points, allowing only right-angle rotations. For half an inch of overlap, each usable crop shrinks a quarter inch on all four sides and the remaining rectangles must cover the similarly inset poster. See [the proof and print plans](https://agcobra.github.io/poster-sheet-minimum/).
